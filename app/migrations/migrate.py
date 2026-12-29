import os
from pathlib import Path

import psycopg
from psycopg import sql


def run():
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5) as conn:
        for path in sorted(Path(__file__).parent.glob("*.sql")):
            conn.execute(path.read_text(encoding="utf-8"))
            print(f"Applied {path.name}", flush=True)
        create_monitor_user(
            conn, os.environ["MONITOR_USER"], os.environ["MONITOR_PASSWORD"]
        )


def create_monitor_user(conn, user, password):
    exists = conn.execute(
        "SELECT 1 FROM pg_roles WHERE rolname = %s", (user,)
    ).fetchone()
    action = sql.SQL("ALTER" if exists else "CREATE")
    name = sql.Identifier(user)

    conn.execute(
        sql.SQL("{} ROLE {} LOGIN PASSWORD {}").format(
            action, name, sql.Literal(password)
        )
    )
    conn.execute(sql.SQL("GRANT pg_monitor TO {}").format(name))
    conn.execute(sql.SQL("GRANT SELECT ON products TO {}").format(name))
    print(f"Monitoring user {user} is ready", flush=True)


if __name__ == "__main__":
    run()
