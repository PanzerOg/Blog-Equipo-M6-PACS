#!/usr/bin/env python3
"""Inicializa datos ficticios aislados para el perfil `testenv` de The Blog.

Nunca lee ni modifica `backend/data/*.json`. Escribe exclusivamente dentro de
`backend/target/env-sistema-data/` (o la ruta indicada con `--dir`).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DEFAULT_OUT_DIR = (
    Path(__file__).resolve().parent.parent / "backend" / "target" / "env-sistema-data"
)


def build_seed_datasets() -> dict[str, list[dict]]:
    """Retorna los 7 datasets ficticios compatibles con los modelos Java de The Blog."""
    administradores = [
        {
            "id": "admin-test-001",
            "username": "admin",
            "contraseña": "AdminTest123!",
            "nombre": "Admin",
            "apellido": "Pruebas",
            "activo": True,
            "ultimoAcceso": "2026-12-01T10:00:00",
            "numeroContrato": 1001,
            "fechaRegistro": "2026-12-01T10:00:00",
        }
    ]

    usuarios = [
        {
            "id": "usr-test-001",
            "username": "andres.tester",
            "contraseña": "TestBlog2026!",
            "nombre": "Andres",
            "apellido": "Tester",
            "activo": True,
            "ultimoAcceso": "2026-12-05T09:00:00",
            "descripcion": "Perfil ficticio principal para pruebas de sistema CP-04 y CP-05.",
            "edad": 22,
        },
        {
            "id": "usr-test-002",
            "username": "maria.ficticia",
            "contraseña": "TestBlog2026!",
            "nombre": "Maria",
            "apellido": "Ficticia",
            "activo": True,
            "ultimoAcceso": "2026-12-05T09:30:00",
            "descripcion": "Segundo perfil ficticio para pruebas de listados, comentarios y chat.",
            "edad": 24,
        },
    ]

    anuncios = [
        {
            "id": 8001,
            "titulo": "Anuncio Semilla SQA (Entorno Aislado)",
            "contenido": "Registro ficticio inicial para validar consulta y visualizacion de anuncio activo.",
            "autorId": "admin-test-001",
            "fechaCreacion": "2026-12-01T12:00:00",
            "imagen": None,
        }
    ]

    publicaciones = [
        {
            "id": 9001,
            "titulo": "Guia de Bienvenida QA - Publicacion Ficticia 1",
            "contenido": "Publicacion ficticia generada en target/env-sistema-data para probar listado y detalle (CP-04).",
            "autorId": "usr-test-001",
            "fechaCreacion": "2026-12-02T08:00:00",
        },
        {
            "id": 9002,
            "titulo": "Checklist de Adecuacion Funcional - Publicacion Ficticia 2",
            "contenido": "Segunda publicacion ficticia aislada para verificar navegacion entre publicaciones y perfiles (CP-04 / CP-05).",
            "autorId": "usr-test-002",
            "fechaCreacion": "2026-12-03T11:30:00",
        },
    ]

    comentarios = [
        {
            "id": 7001,
            "contenido": "Comentario ficticio semilla para validar carga de comentarios en detalle.",
            "autor": "usr-test-002",
            "publicacionId": 9001,
            "fechaCreacion": "2026-12-03T14:00:00",
        }
    ]

    return {
        "administrador.json": administradores,
        "usuarios.json": usuarios,
        "anuncios.json": anuncios,
        "publicaciones.json": publicaciones,
        "comentarios.json": comentarios,
        "chats.json": [],
        "mensajes.json": [],
    }


def seed_directory(out_dir: Path, reset: bool = False) -> dict[str, Path]:
    """Escribe los 7 archivos JSON ficticios en `out_dir` sin tocar backend/data."""
    repo_prod_data = (
        Path(__file__).resolve().parent.parent / "backend" / "data"
    ).resolve()
    resolved_out = out_dir.resolve()
    if resolved_out == repo_prod_data:
        raise RuntimeError(
            "OPERACION BLOQUEADA: prohibido escribir semillas de prueba en backend/data."
        )

    resolved_out.mkdir(parents=True, exist_ok=True)
    datasets = build_seed_datasets()
    written: dict[str, Path] = {}

    for filename, content in datasets.items():
        target = resolved_out / filename
        if target.exists() and not reset:
            written[filename] = target
            continue
        target.write_text(
            json.dumps(content, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        written[filename] = target
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Genera datos ficticios aislados para el perfil Spring `testenv`."
    )
    parser.add_argument(
        "--dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Directorio destino (por defecto: backend/target/env-sistema-data)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Sobrescribe los JSON ficticios existentes con el estado semilla limpio.",
    )
    args = parser.parse_args()

    written = seed_directory(args.dir, reset=args.reset)
    print(f"Entorno ficticio listo en: {args.dir.resolve()}")
    for name in sorted(written):
        print(f" - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
