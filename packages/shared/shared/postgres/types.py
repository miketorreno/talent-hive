from __future__ import annotations

from typing import TypeAlias

import asyncpg

#: Either a single connection (tests) or a pool (the running app). Both expose
#: the fetch/execute/transaction surface the repositories use.
PostgresConn: TypeAlias = asyncpg.Connection | asyncpg.Pool
