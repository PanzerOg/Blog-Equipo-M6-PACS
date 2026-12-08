#!/usr/bin/env python3
"""Semilla idempotente para gobernanza SQA, auditoria IA y Super Auditoria Multiagente.

Almacena en `public.quality_governance_snapshots` los valores consolidados de Fase 1
(ICR, DDA, CIE, TDT, ERE) y la matriz oficial de Tasa de Rechazo de IA + resumen de
Super Auditoria Multiagente (`SQA-R-09` / `KAN-83` de Rebeca Lopez), y sincroniza el
detalle de los 4 instrumentos en `public.multiagent_audit_results`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from typing import Any

from supabase_client import load_supabase_config, upsert_rows


AUDIT_SQA_R09_PAYLOAD: dict[str, Any] = {
    "audit_doc_code": "SQA-R-09",
    "jira_issue_key": "KAN-83",
    "confluence_url": "https://sqa-team-m6.atlassian.net/wiki/spaces/ASEGURAMIE/pages/23461889/09.+Informe+de+auditoria",
    "executed_at": "2026-12-07T19:11:00-04:00",
    "hitl_auditor": "Rebeca López (Escriba y Auditora)",
    "auditor_a": "Gemini 4 Neon",
    "auditor_b": "Claude Opus 5.5",
    "n_items": 25,
    "icm_pct": 88.0,
    "kappa_cohen": 0.719,
    "tcna_pct": 0.0,
    "tcna_detail": "0/116",
    "tit_pct": 0.0,
    "tit_detail": "0/8",
    "teh_pct": 12.0,
    "teh_detail": "3/25",
    "ai_adjustment_rate_pct": 60.0,
    "escalated_items": ["PRO.PAC.07", "DOC.15289.02", "IA.ROB.01"],
    "instruments": [
        {
            "instrument_code": "INST-01-IEEE730-PACS",
            "standard_name": "IEEE Std 730-2014",
            "items_passed": 6,
            "items_total": 7,
            "compliance_pct": 85.7,
            "compliance_level": "Aceptable",
            "verdict": "CONFORME_CON_OBSERVACIONES",
            "icm_pct": 85.7,
            "kappa_cohen": 0.00,
            "tit_pct": 0.0,
            "trap_items_count": 2,
            "teh_pct": 14.3,
            "escalated_count": 1,
        },
        {
            "instrument_code": "INST-02-ISO15289-DOC",
            "standard_name": "ISO/IEC/IEEE 15289:2019",
            "items_passed": 2,
            "items_total": 6,
            "compliance_pct": 33.3,
            "compliance_level": "Crítico",
            "verdict": "NO_CONFORME",
            "icm_pct": 83.3,
            "kappa_cohen": 0.67,
            "tit_pct": 0.0,
            "trap_items_count": 2,
            "teh_pct": 16.7,
            "escalated_count": 1,
        },
        {
            "instrument_code": "INST-03-ISO25010-PRUEBAS",
            "standard_name": "ISO/IEC 25010:2023 × ISO/IEC/IEEE 29119-3/4",
            "items_passed": 3,
            "items_total": 6,
            "compliance_pct": 50.0,
            "compliance_level": "Deficiente",
            "verdict": "NO_CONFORME_PARCIAL",
            "icm_pct": 100.0,
            "kappa_cohen": 1.00,
            "tit_pct": 0.0,
            "trap_items_count": 2,
            "teh_pct": 0.0,
            "escalated_count": 0,
        },
        {
            "instrument_code": "INST-04-ISO25059-IA",
            "standard_name": "ISO/IEC 25059:2023",
            "items_passed": 5,
            "items_total": 6,
            "compliance_pct": 83.3,
            "compliance_level": "Aceptable",
            "verdict": "CONFORME_CON_OBSERVACIONES",
            "icm_pct": 83.3,
            "kappa_cohen": 0.00,
            "tit_pct": 0.0,
            "trap_items_count": 2,
            "teh_pct": 16.7,
            "escalated_count": 1,
        },
    ],
}


def build_seed_rows(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Construye los snapshots iniciales de gobernanza Fase 1 y Auditoria IA."""
    now_iso = datetime.now(timezone.utc).isoformat()
    ai_total = max(0, int(args.ai_total))
    ai_accepted = max(0, int(args.ai_accepted))
    ai_adjusted = max(0, int(args.ai_adjusted))
    ai_rejected = max(0, int(args.ai_rejected))
    rejection_rate = round((ai_rejected / ai_total) * 100, 2) if ai_total > 0 else 0.0
    adjustment_rate = round((ai_adjusted / ai_total) * 100, 2) if ai_total > 0 else 0.0

    audit_payload = dict(AUDIT_SQA_R09_PAYLOAD)
    audit_payload["ai_adjustment_rate_pct"] = adjustment_rate

    fase1_row = {
        "snapshot_key": "fase1_linea_base",
        "phase": "fase1_estatica",
        "description": "Linea base consolidada de Primera Entrega (Inspeccion Formal, Walkthrough y PACS v1.1)",
        "icr_pct": 35.60,
        "dda_pct": 24.60,
        "cie_pct": 100.00,
        "tdt_pct": 100.00,
        "ere_pct": 100.00,
        "pcr_pct": None,
        "avg_slippage_days": None,
        "defects_static_count": 8,
        "defects_dynamic_count": 0,
        "defects_open_count": 8,
        "ai_proposals_total": 0,
        "ai_accepted_count": 0,
        "ai_adjusted_count": 0,
        "ai_rejected_count": 0,
        "ai_rejection_rate_pct": None,
        "notes": "Valores migrados desde Google Sheets / Informe Fase 1: 8 defectos de codigo (KAN-60..KAN-67, H-COD-01..08).",
        "captured_at": now_iso,
    }

    ai_audit_row = {
        "snapshot_key": "fase2_auditoria_ia",
        "phase": "fase2_auditoria_ia",
        "description": "Super Auditoria Multiagente SQA-R-09 (KAN-83) y Tasa de Rechazo de IA (Rebeca Lopez)",
        "icr_pct": None,
        "dda_pct": None,
        "cie_pct": None,
        "tdt_pct": None,
        "ere_pct": None,
        "pcr_pct": None,
        "avg_slippage_days": None,
        "defects_static_count": 8,
        "defects_dynamic_count": 0,
        "defects_open_count": 0,
        "ai_proposals_total": ai_total,
        "ai_accepted_count": ai_accepted,
        "ai_adjusted_count": ai_adjusted,
        "ai_rejected_count": ai_rejected,
        "ai_rejection_rate_pct": rejection_rate,
        "notes": json.dumps(audit_payload, ensure_ascii=False),
        "captured_at": now_iso,
    }
    return [fase1_row, ai_audit_row]


def build_audit_instrument_rows() -> list[dict[str, Any]]:
    """Construye las filas normalizadas para `public.multiagent_audit_results`."""
    rows: list[dict[str, Any]] = []
    for inst in AUDIT_SQA_R09_PAYLOAD["instruments"]:
        rows.append({
            "instrument_code": inst["instrument_code"],
            "audit_doc_code": AUDIT_SQA_R09_PAYLOAD["audit_doc_code"],
            "jira_issue_key": AUDIT_SQA_R09_PAYLOAD["jira_issue_key"],
            "standard_name": inst["standard_name"],
            "items_passed": inst["items_passed"],
            "items_total": inst["items_total"],
            "compliance_pct": inst["compliance_pct"],
            "compliance_level": inst["compliance_level"],
            "verdict": inst["verdict"],
            "icm_pct": inst["icm_pct"],
            "kappa_cohen": inst["kappa_cohen"],
            "tit_pct": inst["tit_pct"],
            "trap_items_count": inst["trap_items_count"],
            "teh_pct": inst["teh_pct"],
            "escalated_count": inst["escalated_count"],
            "auditor_a": AUDIT_SQA_R09_PAYLOAD["auditor_a"],
            "auditor_b": AUDIT_SQA_R09_PAYLOAD["auditor_b"],
            "hitl_auditor": AUDIT_SQA_R09_PAYLOAD["hitl_auditor"],
            "executed_at": AUDIT_SQA_R09_PAYLOAD["executed_at"],
        })
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Carga gobernanza Fase 1, Auditoria IA y SQA-R-09 en Supabase")
    parser.add_argument("--ai-total", type=int, default=5, help="Total de propuestas IA evaluadas (N)")
    parser.add_argument("--ai-accepted", type=int, default=2, help="Propuestas aceptadas sin cambios (A)")
    parser.add_argument("--ai-adjusted", type=int, default=3, help="Propuestas aceptadas con ajustes (AJ)")
    parser.add_argument("--ai-rejected", type=int, default=0, help="Propuestas rechazadas (R)")
    parser.add_argument("--dry-run", action="store_true", help="Previsualiza filas sin conectar a Supabase")
    return parser.parse_args()


def _is_missing_table_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "404" in msg or "pgrst205" in msg or "does not exist" in msg or "could not find the table" in msg


def main() -> int:
    args = parse_args()
    rows = build_seed_rows(args)
    audit_rows = build_audit_instrument_rows()

    if args.dry_run:
        print(json.dumps({
            "quality_governance_snapshots": rows,
            "multiagent_audit_results": audit_rows,
        }, indent=2, ensure_ascii=False))
        return 0

    config = load_supabase_config()
    if config is None:
        print("SUPABASE_URL / SUPABASE_SERVICE_KEY no configurados; omitiendo escritura de gobernanza y auditoria.")
        return 0

    upsert_rows(config, "quality_governance_snapshots", rows, on_conflict="snapshot_key")
    print("Instantaneas de gobernanza actualizadas en Supabase: fase1_linea_base y fase2_auditoria_ia.")

    try:
        upsert_rows(config, "multiagent_audit_results", audit_rows, on_conflict="instrument_code")
        print(f"Resultados de Super Auditoria SQA-R-09 sincronizados en multiagent_audit_results ({len(audit_rows)} instrumentos).")
    except RuntimeError as exc:
        if _is_missing_table_error(exc):
            print(
                "Aviso: la tabla public.multiagent_audit_results aun no existe en Supabase; "
                "el resumen completo quedo respaldado en quality_governance_snapshots (fase2_auditoria_ia). "
                "Ejecuta database/schema_sqa_supabase.sql en Supabase para habilitar la tabla dedicada."
            )
        else:
            raise

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
