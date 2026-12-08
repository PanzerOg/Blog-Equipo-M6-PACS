#!/usr/bin/env python3
"""
Orquestador y Registrador Determinista — Super Auditoría SQA Multiagente
Proyecto: THE BLOG (Equipo M6 — Fase 2)
Basado en el marco SQA agéntico (Capítulos 4, 5 y 13):
- Generación automática de Instrumentos (Tablas de Especificación + Escala) para Apéndices del PACS
- Validación de contrato JSON Schema (SQAItemVerdict)
- Verificación de anclaje literal de citas (TCNA)
- Verificación de ítems trampa de polaridad invertida (TIT)
- Comparación Auditor A vs. Auditor B: Concordancia observada (ICM) y Kappa de Cohen (K_mesa)
- Reglas de consenso (Unanimidad, Regla Precautoria, Sin Mayoría) y Escala de Interpretación
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VALID_VERDICTS = {"CONFORME", "NO_CONFORME", "EVIDENCIA_INSUFICIENTE"}


def normalize_text(text: str) -> str:
    """Normaliza espacios, saltos de línea y comillas tipográficas (Cap. 5.4)."""
    if not text:
        return ""
    replacements = {
        "“": '"', "”": '"', "«": '"', "»": '"',
        "‘": "'", "’": "'", "—": "-", "–": "-",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return re.sub(r"\s+", " ", text).strip()


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def generar_apendices_markdown(matriz: Dict[str, Any], out_path: Path) -> None:
    """Genera los 4 instrumentos en Markdown listos para los Apéndices del PACS."""
    lines: List[str] = [
        f"# Apéndice — Instrumentos de Auditoría Formal y Tablas de Especificaciones",
        "",
        f"- **Proyecto:** {matriz.get('proyecto', 'THE BLOG')}",
        f"- **Auditora responsable:** {matriz.get('auditora_responsable', 'Rebeca López')}",
        f"- **Versión de matriz:** `{matriz.get('schema_version', '1.0.0')}`",
        f"- **Fecha de generación:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "## Escala de Interpretación Determinista",
        "",
        "| Rango de Cumplimiento | Nivel | Dictamen | Acción Normativa |",
        "| :---: | :--- | :--- | :--- |",
    ]
    for esc in matriz["escala_interpretacion"]:
        lines.append(
            f"| **{esc['rango_min']:.0f}% – {esc['rango_max']:.2f}%** | **{esc['nivel']}** | `{esc['dictamen']}` | {esc['accion']} |"
        )

    lines.extend([
        "",
        "## Reglas de Gobernanza del Instrumento",
        "",
        f"- **Control de consistencia (TIT):** Umbral máximo provisional `{matriz['reglas_gobernanza']['umbral_tit_max_pct']}%`. Si `TIT > 25%`, el dictamen se declara `NO_CONFIABLE`.",
        f"- **Anclaje de citas (TCNA):** {matriz['reglas_gobernanza']['regla_tcna']}",
        f"- **Consenso Multiagente (Auditor A vs. Auditor B):** {matriz['reglas_gobernanza']['regla_consenso']}",
        "",
        "---",
        "",
    ])

    for inst in matriz["instrumentos"]:
        std_count = sum(1 for i in inst["items"] if i["tipo"] != "TRAMPA")
        trampa_count = sum(1 for i in inst["items"] if i["tipo"] == "TRAMPA")
        lines.extend([
            f"## {inst['nombre']} (`{inst['instrumento_id']}`)",
            "",
            f"- **Estándar base:** {inst['estandar_base']}",
            f"- **Objeto auditado:** {inst['objeto_auditado']}",
            f"- **Composición:** {std_count} ítems atómicos estándar + {trampa_count} ítem(s) trampa de control",
            "",
            "| ID Ítem | Dimensión / Subcaracterística | Indicio Observable | Ítem Atómico | Cláusula Normativa | Tipo | Evidencia | Severidad |",
            "| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
        ])
        for it in inst["items"]:
            lines.append(
                f"| `{it['item_id']}` | {it['dimension']} | {it['indicio']} | {it['enunciado']} | {it['clausula']} | {it['tipo']} | {it['modo_evidencia']} | {it['severidad_defecto']} |"
            )
        lines.extend(["", "---", ""])

    out_path.write_text("\n".join(lines), encoding="utf-8")


def validate_verdict_obj(obj: Dict[str, Any], item_meta: Dict[str, Any], corpus_norm: Optional[str]) -> Tuple[bool, List[str], bool]:
    """
    Valida contrato JSON Schema (Cap. 5.3) y anclaje de citas (TCNA).
    Retorna: (es_valido, lista_errores, todas_citas_ancladas)
    """
    errors: List[str] = []
    required = {"schema_version", "item_id", "passages", "assessment", "verdict"}
    missing = required - set(obj.keys())
    if missing:
        errors.append(f"Faltan campos obligatorios: {sorted(missing)}")
    if obj.get("verdict") not in VALID_VERDICTS:
        errors.append(f"Veredicto inválido: {obj.get('verdict')}")
    passages = obj.get("passages", [])
    if not isinstance(passages, list):
        errors.append("passages debe ser una lista")
        passages = []

    if obj.get("verdict") == "NO_CONFORME" and len(passages) < 1:
        errors.append("NO_CONFORME exige al menos 1 cita literal en passages")
    if obj.get("verdict") == "CONFORME" and item_meta.get("modo_evidencia") == "PRESENCIA" and len(passages) < 1:
        errors.append("CONFORME en modo PRESENCIA exige al menos 1 cita en passages")

    anchored = True
    if corpus_norm is not None and passages:
        for p in passages:
            if normalize_text(p) not in corpus_norm:
                anchored = False
                errors.append(f"Cita no anclada literalmente: '{p[:60]}...'")

    return (len(errors) == 0, errors, anchored)


def cohen_kappa(pairs: List[Tuple[str, str]]) -> Optional[float]:
    """Calcula Kappa de Cohen para 2 evaluadores sobre categorías nominales."""
    n = len(pairs)
    if n == 0:
        return None
    cats = sorted({a for a, _ in pairs} | {b for _, b in pairs})
    p_o = sum(1 for a, b in pairs if a == b) / n
    p_e = 0.0
    for c in cats:
        p1 = sum(1 for a, _ in pairs if a == c) / n
        p2 = sum(1 for _, b in pairs if b == c) / n
        p_e += p1 * p2
    if abs(1.0 - p_e) < 1e-12:
        return 1.0 if abs(p_o - 1.0) < 1e-12 else 0.0
    return (p_o - p_e) / (1.0 - p_e)


def clasificar_escala(pct: float, escala: List[Dict[str, Any]]) -> Dict[str, Any]:
    for row in escala:
        if row["rango_min"] <= pct <= row["rango_max"]:
            return row
    return escala[-1]


def consolidar_veredicto(v_a: str, anc_a: bool, v_b: str, anc_b: bool) -> Tuple[str, str, bool]:
    """
    Aplica reglas de consenso del Capítulo 13.2:
    - UNANIMIDAD: v_a == v_b
    - PRECAUTORIA: alguno emite NO_CONFORME con cita anclada -> NO_CONFORME + escalado
    - SIN_MAYORIA: difieren sin NO_CONFORME anclado -> EVIDENCIA_INSUFICIENTE + escalado
    """
    if v_a == v_b:
        return ("UNANIMIDAD", v_a, v_a == "EVIDENCIA_INSUFICIENTE")
    if (v_a == "NO_CONFORME" and anc_a) or (v_b == "NO_CONFORME" and anc_b):
        return ("PRECAUTORIA", "NO_CONFORME", True)
    return ("SIN_MAYORIA", "EVIDENCIA_INSUFICIENTE", True)


def ejecutar_auditoria(
    matriz: Dict[str, Any],
    data_a: Dict[str, Any],
    data_b: Dict[str, Any],
    fuentes_dir: Optional[Path],
    out_md: Path,
    out_json: Path,
) -> None:
    # Cargar corpus de fuentes si existe para verificar TCNA real
    corpus_norm: Optional[str] = None
    if fuentes_dir and fuentes_dir.exists():
        chunks = []
        for p in sorted(fuentes_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in {".md", ".txt", ".json", ".html", ".java", ".yml", ".sql"}:
                try:
                    chunks.append(p.read_text(encoding="utf-8", errors="ignore"))
                except Exception:
                    pass
        if chunks:
            corpus_norm = normalize_text("\n".join(chunks))

    map_a = {v["item_id"]: v for v in data_a.get("verdicts", [])}
    map_b = {v["item_id"]: v for v in data_b.get("verdicts", [])}

    resumen_global: Dict[str, Any] = {
        "fecha_ejecucion": datetime.now().isoformat(timespec="seconds"),
        "auditor_a": data_a.get("evaluator_id", "Auditor_A"),
        "modelo_a": data_a.get("model_id", "N/D"),
        "auditor_b": data_b.get("evaluator_id", "Auditor_B"),
        "modelo_b": data_b.get("model_id", "N/D"),
        "verificacion_anclaje_activa": corpus_norm is not None,
        "instrumentos": [],
    }

    md: List[str] = [
        "# Informe Consolidado de Super Auditoría Multiagente — THE BLOG (Fase 2)",
        "",
        f"- **Fecha de ejecución:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"- **Auditora responsable (HITL):** {matriz.get('auditora_responsable', 'Rebeca López')}",
        f"- **Auditor A:** `{resumen_global['auditor_a']}` (modelo: `{resumen_global['modelo_a']}`)",
        f"- **Auditor B:** `{resumen_global['auditor_b']}` (modelo: `{resumen_global['modelo_b']}`)",
        f"- **Verificación automática de anclaje (TCNA):** {'ACTIVA (sobre fuentes locales)' if corpus_norm is not None else 'MODO ESQUEMA (sin carpeta de fuentes)'}",
        "",
        "---",
        "",
        "## 1. Resumen Ejecutivo por Estándar",
        "",
        "| Instrumento | Estándar | Cumplimiento (%) | Nivel | Dictamen | ICM (%) | Kappa (κ) | TIT (%) | Escalados (TEH) |",
        "| :--- | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]

    detalles_md: List[str] = []
    all_pairs: List[Tuple[str, str]] = []
    total_citas = 0
    total_citas_no_ancladas = 0
    total_trampas = 0
    total_trampas_inconsistentes = 0

    for inst in matriz["instrumentos"]:
        std_items = [i for i in inst["items"] if i["tipo"] != "TRAMPA"]
        trampa_items = [i for i in inst["items"] if i["tipo"] == "TRAMPA"]

        inst_pairs: List[Tuple[str, str]] = []
        conformes = 0
        validos = 0
        escalados = 0
        filas_detalle: List[str] = []

        # Evaluar ítems estándar
        for it in std_items:
            iid = it["item_id"]
            va_obj = map_a.get(iid)
            vb_obj = map_b.get(iid)

            if not va_obj or not vb_obj:
                filas_detalle.append(
                    f"| `{iid}` | {it['dimension']} | `FALTANTE` | `FALTANTE` | `SIN_MAYORIA` | `EVIDENCIA_INSUFICIENTE` | Sí |"
                )
                escalados += 1
                continue

            ok_a, err_a, anc_a = validate_verdict_obj(va_obj, it, corpus_norm)
            ok_b, err_b, anc_b = validate_verdict_obj(vb_obj, it, corpus_norm)

            total_citas += len(va_obj.get("passages", [])) + len(vb_obj.get("passages", []))
            if not anc_a:
                total_citas_no_ancladas += 1
            if not anc_b:
                total_citas_no_ancladas += 1

            va = va_obj.get("verdict", "EVIDENCIA_INSUFICIENTE") if ok_a else "EVIDENCIA_INSUFICIENTE"
            vb = vb_obj.get("verdict", "EVIDENCIA_INSUFICIENTE") if ok_b else "EVIDENCIA_INSUFICIENTE"

            inst_pairs.append((va, vb))
            all_pairs.append((va, vb))

            regla, cons, esc = consolidar_veredicto(va, anc_a, vb, anc_b)
            if cons in {"CONFORME", "NO_CONFORME"}:
                validos += 1
                if cons == "CONFORME":
                    conformes += 1
            if esc:
                escalados += 1

            filas_detalle.append(
                f"| `{iid}` | {it['dimension']} | `{va}` | `{vb}` | `{regla}` | **{cons}** | {'Sí' if esc else 'No'} |"
            )

        # Evaluar ítems trampa (TIT)
        trampas_inst = 0
        inconsistentes_inst = 0
        for tr in trampa_items:
            tid = tr["item_id"]
            pid = tr["par_directo"]
            for m in (map_a, map_b):
                if tid in m and pid in m:
                    trampas_inst += 1
                    total_trampas += 1
                    if m[tid].get("verdict") != m[pid].get("verdict"):
                        inconsistentes_inst += 1
                        total_trampas_inconsistentes += 1

        pct_cumpl = (conformes / validos * 100.0) if validos > 0 else 0.0
        icm = (sum(1 for a, b in inst_pairs if a == b) / len(inst_pairs) * 100.0) if inst_pairs else 0.0
        kap = cohen_kappa(inst_pairs)
        tit = (inconsistentes_inst / trampas_inst * 100.0) if trampas_inst > 0 else 0.0
        teh = (escalados / len(std_items) * 100.0) if std_items else 0.0

        nivel_info = clasificar_escala(pct_cumpl, matriz["escala_interpretacion"])
        dictamen = "NO_CONFIABLE (TIT > 25%)" if tit > matriz["reglas_gobernanza"]["umbral_tit_max_pct"] else nivel_info["dictamen"]
        kap_str = f"{kap:.2f}" if kap is not None else "N/D"

        md.append(
            f"| `{inst['instrumento_id']}` | {inst['estandar_base']} | **{pct_cumpl:.1f}%** ({conformes}/{validos}) | {nivel_info['nivel']} | `{dictamen}` | {icm:.1f}% | {kap_str} | {tit:.1f}% (n={trampas_inst}) | {teh:.1f}% ({escalados}/{len(std_items)}) |"
        )

        resumen_global["instrumentos"].append({
            "instrumento_id": inst["instrumento_id"],
            "estandar_base": inst["estandar_base"],
            "conformes": conformes,
            "validos": validos,
            "cumplimiento_pct": round(pct_cumpl, 2),
            "nivel": nivel_info["nivel"],
            "dictamen": dictamen,
            "icm_pct": round(icm, 2),
            "kappa_cohen": round(kap, 4) if kap is not None else None,
            "tit_pct": round(tit, 2),
            "trampas_n": trampas_inst,
            "teh_pct": round(teh, 2),
        })

        detalles_md.extend([
            f"### {inst['nombre']} (`{inst['instrumento_id']}`)",
            "",
            f"- **Cumplimiento:** `{pct_cumpl:.1f}%` ({conformes}/{validos}) → **{nivel_info['nivel']}** (`{dictamen}`)",
            f"- **Acción normativa:** {nivel_info['accion']}",
            "",
            "| Ítem | Dimensión | Auditor A | Auditor B | Regla Consenso | Veredicto Final | Escalado HITL |",
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
            *filas_detalle,
            "",
        ])

    # Indicadores globales de la mesa
    icm_global = (sum(1 for a, b in all_pairs if a == b) / len(all_pairs) * 100.0) if all_pairs else 0.0
    kap_global = cohen_kappa(all_pairs)
    tcna_global = (total_citas_no_ancladas / total_citas * 100.0) if total_citas > 0 else 0.0
    tit_global = (total_trampas_inconsistentes / total_trampas * 100.0) if total_trampas > 0 else 0.0

    resumen_global["indicadores_mesa"] = {
        "n_items_comparados": len(all_pairs),
        "icm_global_pct": round(icm_global, 2),
        "kappa_global": round(kap_global, 4) if kap_global is not None else None,
        "tcna_pct": round(tcna_global, 2),
        "tit_global_pct": round(tit_global, 2),
        "trampas_totales_n": total_trampas,
    }

    md.extend([
        "",
        "## 2. Indicadores Globales de la Mesa Multiagente (Cap. 4 y Cap. 13)",
        "",
        f"- **Ítems estándar comparados (`n`):** `{len(all_pairs)}`",
        f"- **Concordancia Observada Global (`ICM`):** `{icm_global:.1f}%`",
        f"- **Concordancia Corregida por Azar (`Kappa de Cohen / K_mesa`):** `{f'{kap_global:.3f}' if kap_global is not None else 'N/D'}`",
        f"- **Tasa de Citas No Ancladas (`TCNA`):** `{tcna_global:.1f}%` ({total_citas_no_ancladas}/{total_citas})",
        f"- **Tasa de Inconsistencia en Ítems Trampa (`TIT`):** `{tit_global:.1f}%` ({total_trampas_inconsistentes}/{total_trampas})",
        "",
        "---",
        "",
        "## 3. Detalle de Deliberación por Instrumento",
        "",
        *detalles_md,
    ])

    out_md.write_text("\n".join(md), encoding="utf-8")
    out_json.write_text(json.dumps(resumen_global, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Orquestador Determinista de Super Auditoría SQA")
    parser.add_argument("--matriz", default="matrices_especificaciones.json", help="Ruta a matrices_especificaciones.json")
    parser.add_argument("--generar-apendices", action="store_true", help="Genera apendice_instrumentos_sqa.md")
    parser.add_argument("--auditar", action="store_true", help="Compara Auditor A vs Auditor B y genera informe")
    parser.add_argument("--a", default="auditor_a.json", help="JSON de salida del Auditor A")
    parser.add_argument("--b", default="auditor_b.json", help="JSON de salida del Auditor B")
    parser.add_argument("--fuentes", default=None, help="Carpeta opcional con artefactos fuente para verificar TCNA")
    args = parser.parse_args()

    matriz = load_json(Path(args.matriz))

    if args.generar_apendices:
        out_ap = Path("apendice_instrumentos_sqa.md")
        generar_apendices_markdown(matriz, out_ap)
        print(f"[OK] Apéndice generado: {out_ap}")

    if args.auditar:
        data_a = load_json(Path(args.a))
        data_b = load_json(Path(args.b))
        fuentes_dir = Path(args.fuentes) if args.fuentes else None
        out_md = Path("informe_super_auditoria.md")
        out_json = Path("resumen_super_auditoria.json")
        ejecutar_auditoria(matriz, data_a, data_b, fuentes_dir, out_md, out_json)
        print(f"[OK] Informe generado: {out_md}")
        print(f"[OK] Resumen JSON generado: {out_json}")

    if not args.generar_apendices and not args.auditar:
        parser.print_help()


if __name__ == "__main__":
    main()
