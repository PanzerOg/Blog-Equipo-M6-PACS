#!/usr/bin/env python3
"""Semilla unica idempotente para cargar la linea base de Fase 1 y auditoria IA en Supabase.

Almacena en `public.quality_governance_snapshots` los valores consolidados del primer
avance (ICR, DDA, CIE, TDT, ERE) y la matriz de Tasa de Rechazo de IA de Rebeca Lopez,
eliminando la dependencia operativa de las pestañas manuales de Google Sheets.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json

from supabase_client import load_supabase_config, upsert_rows


def build_seed_rows(args: argparse.Namespace) -> list[dict]:
    """Construye los snapshots iniciales de gobernanza Fase 1 y Auditoria IA."""
    now_iso = datetime.now(timezone.utc).isoformat()
    ai_total = max(0, int(args.ai_total))
    ai_accepted = max(0, int(args.ai_accepted))
    ai_adjusted = max(0, int(args.ai_adjusted))
    ai_rejected = max(0, int(args.ai_rejected))
    rejection_rate = round((ai_rejected / ai_total) * 100, 2) if ai_total > 0 else 0.0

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
        "description": "Matriz de Auditoria Human-in-the-Loop y Tasa de Rechazo de IA (Rebeca Lopez - Escriba/Auditora)",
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
        "notes": "Actualizar con --ai-total / --ai-accepted / --ai-adjusted / --ai-rejected conforme el Tester y Escriba auditen propuestas.",
        "captured_at": now_iso,
    }
    return [fase1_row, ai_audit_row]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Carga linea base Fase 1 y matriz de auditoria IA en Supabase")
    parser.add_argument("--ai-total", type=int, default=0, help="Total de propuestas IA evaluadas (N)")
    parser.add_argument("--ai-accepted", type=int, default=0, help="Propuestas aceptadas sin cambios (A)")
    parser.add_argument("--ai-adjusted", type=int, default=0, help="Propuestas aceptadas con ajustes (AJ)")
    parser.add_argument("--ai-rejected", type=int, default=0, help="Propuestas rechazadas (R)")
    parser.add_argument("--dry-run", action="store_true", help="Previsualiza filas sin conectar a Supabase")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = build_seed_rows(args)

    if args.dry_run:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return 0

    config = load_supabase_config()
    if config is None:
        print("Error: configura SUPABASE_URL y SUPABASE_SERVICE_KEY antes de ejecutar seed_fase1_governance.py.")
        return 1

    upsert_rows(config, "quality_governance_snapshots", rows, on_conflict="snapshot_key")
    print("Instantaneas de gobernanza cargadas en Supabase: fase1_linea_base y fase2_auditoria_ia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
