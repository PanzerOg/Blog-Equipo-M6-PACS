#!/usr/bin/env python3
"""Publica metricas de CI/CD, ejecuciones por suite, fallas granulares y JaCoCo en Supabase.

Lee el JSON consolidado generado por `collect_ci_metrics.py` y ejecuta UPSERT
transaccional por tabla usando la llave `service_role` (solo CI/CD).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any

from supabase_client import delete_eq, load_supabase_config, upsert_rows


def resolve_run_id(metrics: dict[str, Any]) -> str:
    """Garantiza un identificador unico no vacio para la corrida."""
    raw = str(metrics.get("run_id") or "").strip()
    if raw:
        return raw
    commit = str(metrics.get("commit_short") or "local").strip()
    ts = str(metrics.get("timestamp_utc") or "").replace(":", "").replace("-", "")[:15]
    return f"local-{commit}-{ts or 'manual'}"


def build_ci_run_row(metrics: dict[str, Any], run_id: str) -> dict[str, Any]:
    """Construye la fila para `public.ci_runs`."""
    by_cat = metrics.get("by_category") or {}
    uni = by_cat.get("unitaria") or {}
    integ = by_cat.get("integracion") or {}
    cat = by_cat.get("categoria") or {}
    iso = metrics.get("iso_25010_adecuacion_funcional") or {}
    comp = iso.get("completitud") or {}
    corr = iso.get("correccion") or {}
    pert = iso.get("pertinencia") or {}

    return {
        "run_id": run_id,
        "run_number": metrics.get("run_number"),
        "timestamp_utc": metrics.get("timestamp_utc"),
        "started_at_utc": metrics.get("started_at_utc"),
        "lead_time_sec": metrics.get("lead_time_sec"),
        "repository": metrics.get("repository") or "PanzerOg/Blog-Equipo-M6-PACS",
        "branch": metrics.get("branch") or "main",
        "commit_sha": metrics.get("commit_sha") or "",
        "commit_short": metrics.get("commit_short") or "local",
        "commit_message": metrics.get("commit_message") or "",
        "actor": metrics.get("actor") or "",
        "run_url": metrics.get("run_url") or "",
        "backend_status": metrics.get("backend_status") or "unknown",
        "frontend_status": metrics.get("frontend_status") or "unknown",
        "tests_total": int(metrics.get("tests_total") or 0),
        "tests_passed": int(metrics.get("tests_passed") or 0),
        "tests_failures": int(metrics.get("tests_failures") or 0),
        "tests_errors": int(metrics.get("tests_errors") or 0),
        "tests_skipped": int(metrics.get("tests_skipped") or 0),
        "pass_rate_pct": float(metrics.get("pass_rate_pct") or 0.0),
        "unitaria_total": int(uni.get("total") or 0),
        "unitaria_passed": int(uni.get("passed") or 0),
        "integracion_total": int(integ.get("total") or 0),
        "integracion_passed": int(integ.get("passed") or 0),
        "categoria_total": int(cat.get("total") or 0),
        "categoria_passed": int(cat.get("passed") or 0),
        "completitud_total": int(comp.get("total") or 0),
        "completitud_passed": int(comp.get("passed") or 0),
        "correccion_total": int(corr.get("total") or 0),
        "correccion_passed": int(corr.get("passed") or 0),
        "pertinencia_total": int(pert.get("total") or 0),
        "pertinencia_passed": int(pert.get("passed") or 0),
        "quality_gate": metrics.get("quality_gate") or "AMARILLO",
    }


def build_jacoco_row(metrics: dict[str, Any], run_id: str) -> dict[str, Any]:
    """Construye la fila para `public.jacoco_coverage`."""
    jacoco = metrics.get("jacoco") or {}

    def counter(name: str, fallback_pct: Any = None) -> tuple[int, int, float | None]:
        node = jacoco.get(name) or {}
        covered = int(node.get("covered") or 0)
        missed = int(node.get("missed") or 0)
        pct = node.get("pct") if node.get("pct") is not None else fallback_pct
        return covered, missed, float(pct) if pct is not None else None

    lc, lm, lp = counter("LINE", metrics.get("line_coverage_pct"))
    bc, bm, bp = counter("BRANCH", metrics.get("branch_coverage_pct"))
    ic, im, ip = counter("INSTRUCTION", metrics.get("instruction_coverage_pct"))
    mc, mm, mp = counter("METHOD", metrics.get("method_coverage_pct"))
    cc, cm, cp = counter("CLASS", metrics.get("class_coverage_pct"))

    return {
        "run_id": run_id,
        "line_covered": lc,
        "line_missed": lm,
        "line_pct": lp,
        "branch_covered": bc,
        "branch_missed": bm,
        "branch_pct": bp,
        "instruction_covered": ic,
        "instruction_missed": im,
        "instruction_pct": ip,
        "method_covered": mc,
        "method_missed": mm,
        "method_pct": mp,
        "class_covered": cc,
        "class_missed": cm,
        "class_pct": cp,
        "measured_at": metrics.get("timestamp_utc"),
    }


def build_execution_rows(metrics: dict[str, Any], run_id: str) -> list[dict[str, Any]]:
    """Construye las filas de `public.test_executions` a partir de las suites."""
    rows: list[dict[str, Any]] = []
    ts = metrics.get("timestamp_utc")
    for suite in metrics.get("suites") or []:
        rows.append({
            "run_id": run_id,
            "suite_name": suite.get("suite") or "unknown",
            "category": suite.get("category") or "unitaria",
            "tests_total": int(suite.get("tests") or 0),
            "tests_passed": int(suite.get("passed") or 0),
            "tests_failures": int(suite.get("failures") or 0),
            "tests_errors": int(suite.get("errors") or 0),
            "tests_skipped": int(suite.get("skipped") or 0),
            "duration_sec": float(suite.get("time_sec") or 0.0),
            "executed_at": ts,
        })
    return rows


def build_failure_rows(metrics: dict[str, Any], run_id: str) -> list[dict[str, Any]]:
    """Construye las filas granulares de `public.test_failures` (Dato Estrella)."""
    rows: list[dict[str, Any]] = []
    ts = metrics.get("timestamp_utc")
    seen: set[tuple[str, str]] = set()
    for tc in metrics.get("failures_detail") or []:
        suite_name = str(tc.get("suite") or tc.get("classname") or "unknown")
        testcase_name = str(tc.get("name") or "unknown")
        key = (suite_name, testcase_name)
        if key in seen:
            continue
        seen.add(key)
        kind = tc.get("failure_kind")
        if kind not in ("failure", "error"):
            kind = "error" if tc.get("status") == "error" else "failure"
        rows.append({
            "run_id": run_id,
            "suite_name": suite_name,
            "classname": tc.get("classname"),
            "testcase_name": testcase_name,
            "category": tc.get("category"),
            "iso_subcharacteristic": tc.get("iso_subcharacteristic"),
            "failure_kind": kind,
            "failure_type": tc.get("failure_type"),
            "failure_message": tc.get("failure_message"),
            "stack_trace": tc.get("stack_trace"),
            "duration_sec": float(tc.get("time_sec") or 0.0),
            "jira_issue_key": tc.get("jira_issue_key"),
            "detected_at": ts,
        })
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Envia metricas SQA CI a PostgreSQL (Supabase)")
    parser.add_argument("--input", required=True, help="Ruta a final-sqa-metrics.json o sqa-ci-metrics.json")
    parser.add_argument("--dry-run", action="store_true", help="Previsualiza el payload sin escribir en la BD")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not os.path.exists(args.input):
        print(f"Error: no existe el archivo de metricas {args.input}", file=sys.stderr)
        return 1

    with open(args.input, "r", encoding="utf-8") as fh:
        metrics = json.load(fh)

    run_id = resolve_run_id(metrics)
    ci_run_row = build_ci_run_row(metrics, run_id)
    jacoco_row = build_jacoco_row(metrics, run_id)
    exec_rows = build_execution_rows(metrics, run_id)
    fail_rows = build_failure_rows(metrics, run_id)

    if args.dry_run:
        preview = {
            "run_id": run_id,
            "ci_runs": ci_run_row,
            "jacoco_coverage": jacoco_row,
            "test_executions_count": len(exec_rows),
            "test_failures_count": len(fail_rows),
            "test_failures_sample": fail_rows[:3],
        }
        print(json.dumps(preview, indent=2, ensure_ascii=False))
        return 0

    config = load_supabase_config()
    if config is None:
        print("SUPABASE_URL / SUPABASE_SERVICE_KEY no configurados; omitiendo escritura en BD.")
        return 0

    upsert_rows(config, "ci_runs", [ci_run_row], on_conflict="run_id")
    upsert_rows(config, "jacoco_coverage", [jacoco_row], on_conflict="run_id")
    upsert_rows(config, "test_executions", exec_rows, on_conflict="run_id,suite_name")
    delete_eq(config, "test_failures", "run_id", run_id)
    if fail_rows:
        upsert_rows(config, "test_failures", fail_rows, on_conflict="run_id,suite_name,testcase_name")

    print(
        f"BD Supabase actualizada para run_id={run_id}: "
        f"gate={ci_run_row['quality_gate']}, suites={len(exec_rows)}, "
        f"fallas_granulares={len(fail_rows)}, line_cov={jacoco_row.get('line_pct')}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
