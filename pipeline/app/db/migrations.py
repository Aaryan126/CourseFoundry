from pathlib import Path

import psycopg


async def run_migrations(database_url: str, migrations_dir: Path) -> None:
    async with await psycopg.AsyncConnection.connect(database_url) as conn:
        await conn.execute(
            """
            create table if not exists schema_migrations (
              version text primary key,
              applied_at timestamptz not null default now()
            )
            """
        )
        for path in sorted(migrations_dir.glob("*.sql")):
            version = path.name
            applied = await conn.execute(
                "select 1 from schema_migrations where version = %s",
                (version,),
            )
            if await applied.fetchone() is not None:
                continue
            await conn.execute(path.read_text(encoding="utf-8"))
            await conn.execute(
                "insert into schema_migrations (version) values (%s)",
                (version,),
            )
