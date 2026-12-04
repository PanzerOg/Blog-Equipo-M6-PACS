#!/usr/bin/env python3
"""Sincroniza incidencias y defectos de Jira (proyecto KAN) hacia Supabase PostgreSQL.

Consulta la API REST v3 de Jira (`/rest/api/3/search/jql`), calcula metricas de gestion
(PCR y Slippage) y actualiza `jira_issues` y `quality_governance_snapshots`.
"""

from __future__ import annotations

import argparse
import base64
from datetime import date, datetime, timezone
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from supabase_client import load_supabase_config, upsert_rows


DEFAULT_JIRA_URL = "https://sqa-team-m6.atlassian.net"
DEFAULT_PROJECT_KEY = "KAN"
JIRA_FIELDS = "summary,issuetype,status,priority,assignee,labels,created,updated,duedate,resolutiondate"
STATIC_RANGE_RE = re.compile(r"^KAN-(\d+)$", re.IGNORECASE)


def parse_date_prefix(raw_val: str | None) -> date | None:
    """Extrae una fecha YYYY-MM-DD desde un campo date o timestamp de Jira."""
    if not raw_val or len(raw_val.strip()) < 10:
        return None
    try:
        return date.fromisoformat(raw_val.strip()[:10])
    except ValueError:
        return None


def classify_defect_phase(issue_key: str, labels: list[str], is_defect: bool) -> str | None:
    """Clasifica el defecto/incidencia por fase estatica vs dinamica."""
    lowered = [lbl.lower() for lbl in labels]
    if "fase:dinamica" in lowered:
        return "fase:dinamica"
    if "fase:codigo" in lowered:
        return "fase:codigo"
    if "fase:estatica" in lowered:
        return "fase:estatica"
    if is_defect:
        match = STATIC_RANGE_RE.match(issue_key)
        if match and 24 <= int(match.group(1)) <= 67:
            return "fase:estatica"
    return None


def normalize_jira_issue(raw: dict[str, Any], synced_at_iso: str) -> dict[str, Any]:
    """Convierte un objeto issue de Jira REST v3 al esquema `public.jira_issues`."""
    key = str(raw.get("key") or "").upper()
    fields = raw.get("fields") or {}
    issue_type_obj = fields.get("issuetype") or {}
    status_obj = fields.get("status") or {}
    status_cat_obj = status_obj.get("statusCategory") or {}
    priority_obj = fields.get("priority") or {}
    assignee_obj = fields.get("assignee") or {}
    labels = [str(lbl) for lbl in (fields.get("labels") or [])]

    issue_type = str(issue_type_obj.get("name") or "Tarea")
    status_name = str(status_obj.get("name") or "Desconocido")
    status_cat_key = str(status_cat_obj.get("key") or "")
    status_cat_name = str(status_cat_obj.get("name") or status_cat_key or "En curso")

    is_defect = issue_type.strip().lower() in ("error", "bug", "defecto")
    is_done = (
        status_cat_key.lower() == "done"
        or status_name.strip().lower() in ("finalizado", "listo", "done", "cerrado")
    )

    planned_dt = parse_date_prefix(fields.get("duedate"))
    resolved_dt = parse_date_prefix(fields.get("resolutiondate"))
    if resolved_dt is None and is_done:
        resolved_dt = parse_date_prefix(fields.get("updated"))

    slippage_days: float | None = None
    if planned_dt is not None and resolved_dt is not None:
        slippage_days = float((resolved_dt - planned_dt).days)

    return {
        "issue_key": key,
        "summary": str(fields.get("summary") or "")[:500],
        "issue_type": issue_type,
        "status_name": status_name,
        "status_category": status_cat_name,
        "priority_name": priority_obj.get("name"),
        "assignee_name": assignee_obj.get("displayName"),
        "labels": labels,
        "created_at_jira": fields.get("created"),
        "updated_at_jira": fields.get("updated"),
        "planned_due_date": planned_dt.isoformat() if planned_dt else None,
        "actual_resolved_date": resolved_dt.isoformat() if resolved_dt else None,
        "slippage_days": slippage_days,
        "is_defect": is_defect,
        "is_done": is_done,
        "phase_label": classify_defect_phase(key, labels, is_defect),
        "synced_at": synced_at_iso,
    }


def fetch_jira_issues(base_url: str, email: str, token: str, project_key: str) -> list[dict[str, Any]]:
    """Consulta paginada a `/rest/api/3/search/jql` con Basic Auth."""
    auth_raw = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    headers = {
        "Authorization": f"Basic {auth_raw}",
        "Accept": "application/json",
    }
    all_issues: list[dict[str, Any]] = []
    next_token: str | None = None

    while True:
        params: dict[str, Any] = {
            "jql": f"project = {project_key} ORDER BY key ASC",
            "fields": JIRA_FIELDS,
            "maxResults": 100,
        }
        if next_token:
            params["nextPageToken"] = next_token

        url = f"{base_url.rstrip('/')}/rest/api/3/search/jql?{urllib.parse.urlencode(params)}"
        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Error Jira REST API HTTP {exc.code}: {detail}") from exc

        batch = data.get("issues") or []
        all_issues.extend(batch)
        next_token = data.get("nextPageToken")
        if data.get("isLast", True) or not next_token:
            break

    return all_issues


def build_live_snapshot(normalized_issues: list[dict[str, Any]], synced_at_iso: str) -> dict[str, Any]:
    """Calcula PCR, Slippage promedio y conteos de defectos para `quality_governance_snapshots`."""
    planned_tasks = [i for i in normalized_issues if not i["is_defect"]]
    if not planned_tasks:
        planned_tasks = normalized_issues

    total_tasks = len(planned_tasks)
    done_tasks = sum(1 for i in planned_tasks if i["is_done"])
    pcr_pct = round((done_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0.0

    slippages = [i["slippage_days"] for i in normalized_issues if i["slippage_days"] is not None]
    avg_slippage = round(sum(slippages) / len(slippages), 2) if slippages else 0.0

    defects = [i for i in normalized_issues if i["is_defect"]]
    static_defects = sum(1 for d in defects if d["phase_label"] in ("fase:codigo", "fase:estatica"))
    dynamic_defects = sum(1 for d in defects if d["phase_label"] == "fase:dinamica")
    open_defects = sum(1 for d in defects if not d["is_done"])

    return {
        "snapshot_key": "jira_live_snapshot",
        "phase": "fase2_continuo",
        "description": "Sincronizacion automatica Jira KAN -> PostgreSQL (PCR, Slippage y Defectos)",
        "pcr_pct": pcr_pct,
        "avg_slippage_days": avg_slippage,
        "defects_static_count": static_defects,
        "defects_dynamic_count": dynamic_defects,
        "defects_open_count": open_defects,
        "notes": f"Total issues sincronizados: {len(normalized_issues)} (tareas planificadas finalizadas: {done_tasks}/{total_tasks})",
        "captured_at": synced_at_iso,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sincroniza Jira KAN hacia Supabase PostgreSQL")
    parser.add_argument("--dry-run", action="store_true", help="Muestra estructura esperada sin escribir en BD")
    parser.add_argument("--output-json", help="Ruta opcional para guardar respaldo JSON de issues normalizados")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    base_url = os.environ.get("JIRA_BASE_URL", DEFAULT_JIRA_URL).strip() or DEFAULT_JIRA_URL
    project_key = os.environ.get("JIRA_PROJECT_KEY", DEFAULT_PROJECT_KEY).strip() or DEFAULT_PROJECT_KEY
    email = os.environ.get("JIRA_EMAIL", "").strip()
    api_token = os.environ.get("JIRA_API_TOKEN", "").strip()
    synced_at_iso = datetime.now(timezone.utc).isoformat()

    if not email or not api_token:
        if args.dry_run:
            sample = build_live_snapshot([], synced_at_iso)
            print(json.dumps({
                "status": "dry_run_no_jira_creds",
                "endpoint": f"{base_url}/rest/api/3/search/jql",
                "sample_snapshot": sample,
            }, indent=2, ensure_ascii=False))
            return 0
        print("JIRA_EMAIL / JIRA_API_TOKEN no configurados; omitiendo sincronizacion de Jira.")
        return 0

    raw_issues = fetch_jira_issues(base_url, email, api_token, project_key)
    normalized = [normalize_jira_issue(issue, synced_at_iso) for issue in raw_issues]
    snapshot = build_live_snapshot(normalized, synced_at_iso)

    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            json.dump({"snapshot": snapshot, "issues": normalized}, fh, indent=2, ensure_ascii=False)

    if args.dry_run:
        print(json.dumps({"snapshot": snapshot, "issues_count": len(normalized), "sample": normalized[:3]}, indent=2, ensure_ascii=False))
        return 0

    config = load_supabase_config()
    if config is None:
        print("SUPABASE_URL / SUPABASE_SERVICE_KEY no configurados; omitiendo escritura Jira en BD.")
        return 0

    upsert_rows(config, "jira_issues", normalized, on_conflict="issue_key")
    upsert_rows(config, "quality_governance_snapshots", [snapshot], on_conflict="snapshot_key")
    print(
        f"Jira {project_key} sincronizado en Supabase: {len(normalized)} issues, "
        f"PCR={snapshot['pcr_pct']}%, defectos_abiertos={snapshot['defects_open_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
