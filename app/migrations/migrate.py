import os
from pathlib import Path

import psycopg


def run():
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5) as conn:
        for path in sorted(Path(__file__).parent.glob("*.sql")):
            conn.execute(path.read_text(encoding="utf-8"))
            print(f"Applied {path.name}", flush=True)


if __name__ == "__main__":
    run()
