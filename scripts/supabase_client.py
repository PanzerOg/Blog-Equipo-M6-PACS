#!/usr/bin/env python3
"""Cliente ligero de PostgREST para Supabase usando solo biblioteca estandar Python.

Opera exclusivamente mediante la llave `service_role` desde variables de entorno
para mantener la base de datos en modo "caja negra" (escritura restringida al CI).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


DEFAULT_TIMEOUT_SEC = 25


@dataclass(frozen=True)
class SupabaseConfig:
    """Configuracion de conexion REST hacia Supabase."""

    url: str
    service_key: str

    @property
    def rest_base(self) -> str:
        return f"{self.url.rstrip('/')}/rest/v1"


def load_supabase_config() -> SupabaseConfig | None:
    """Lee SUPABASE_URL y SUPABASE_SERVICE_KEY del entorno si estan configuradas."""
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()
    if not url or not key:
        return None
    return SupabaseConfig(url=url, service_key=key)


def _request(
    config: SupabaseConfig,
    method: str,
    path_and_query: str,
    payload: Any | None = None,
    prefer: str | None = None,
) -> Any:
    """Ejecuta una peticion HTTP autenticada contra Supabase PostgREST."""
    target = f"{config.rest_base}/{path_and_query.lstrip('/')}"
    headers = {
        "apikey": config.service_key,
        "Authorization": f"Bearer {config.service_key}",
        "Accept": "application/json",
    }
    body: bytes | None = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if prefer:
        headers["Prefer"] = prefer

    req = urllib.request.Request(target, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT_SEC) as resp:
            raw = resp.read().decode("utf-8").strip()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"Error Supabase HTTP {exc.code} en {method} {path_and_query}: {err_body}"
        ) from exc


def upsert_rows(
    config: SupabaseConfig,
    table: str,
    rows: list[dict[str, Any]],
    on_conflict: str,
) -> None:
    """Inserta o actualiza filas de forma idempotente usando resolution=merge-duplicates."""
    if not rows:
        return
    query = urllib.parse.urlencode({"on_conflict": on_conflict})
    _request(
        config=config,
        method="POST",
        path_and_query=f"{table}?{query}",
        payload=rows,
        prefer="resolution=merge-duplicates,return=minimal",
    )


def delete_eq(
    config: SupabaseConfig,
    table: str,
    column: str,
    value: str,
) -> None:
    """Elimina filas donde `column = eq.<value>` antes de reinsertar detalles."""
    query = urllib.parse.urlencode({column: f"eq.{value}"})
    _request(
        config=config,
        method="DELETE",
        path_and_query=f"{table}?{query}",
        payload=None,
        prefer="return=minimal",
    )
