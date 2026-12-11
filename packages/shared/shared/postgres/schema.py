from __future__ import annotations

from pathlib import Path

import asyncpg

from .types import PostgresConn

_SCHEMA_PATH = Path(__file__).with_name("schema.sql")

# The bot and worker both apply the schema on startup. Serialize that work so
# two processes cannot race each other's CREATE TYPE/TABLE statements.
_SCHEMA_LOCK_KEY = 6_572_021_377_001
_SCHEMA_LOCK_SQL = "SELECT pg_advisory_xact_lock($1)"


def load_schema() -> str:
    """Return the DDL for the Talent Hive Postgres data model."""
    return _SCHEMA_PATH.read_text(encoding="utf-8")


async def apply_schema(conn: PostgresConn) -> None:
    """Apply the schema to a Postgres connection, idempotently.

    Every statement in ``schema.sql`` is guarded (CREATE ... IF NOT EXISTS and
    DO-block enum creation), so calling this repeatedly over an existing
    database is safe. An advisory transaction lock serializes concurrent
    startup migrations (the bot and worker both connect at boot).
    """
    if isinstance(conn, asyncpg.Pool):
        async with conn.acquire() as connection:
            async with connection.transaction():
                await connection.execute(_SCHEMA_LOCK_SQL, _SCHEMA_LOCK_KEY)
                await connection.execute(load_schema())
        return

    async with conn.transaction():
        await conn.execute(_SCHEMA_LOCK_SQL, _SCHEMA_LOCK_KEY)
        await conn.execute(load_schema())
