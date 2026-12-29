import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
TIMEOUT_SECONDS = 5

METRICS_QUERY = """
    SELECT
        (SELECT count(*) FROM pg_stat_activity WHERE backend_type = 'client backend'),
        pg_database_size(current_database()),
        (SELECT count(*) FROM products)
"""


def measure():
    with psycopg.connect(
        host=os.environ["PGHOST"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["MONITOR_USER"],
        password=os.environ["MONITOR_PASSWORD"],
        connect_timeout=TIMEOUT_SECONDS,
        options=f"-c statement_timeout={TIMEOUT_SECONDS * 1000}",
        autocommit=True,
    ) as conn:
        started = time.perf_counter()
        conn.execute("SELECT 1")
        response_ms = round((time.perf_counter() - started) * 1000, 2)
        connections, size, products = conn.execute(METRICS_QUERY).fetchone()

    return {
        "response_ms": response_ms,
        "connections": connections,
        "database_size_bytes": size,
        "products": products,
    }


def collect():
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        return {"timestamp": timestamp, "status": "ok", "metrics": measure()}
    except Exception as error:
        message = " ".join(str(error).split())
        return {"timestamp": timestamp, "status": "fail", "error": message}


def append_line(name, line):
    with open(OUTPUT_DIR / name, "a", encoding="utf-8") as file:
        file.write(line + "\n")
    print(line, flush=True)


def save(result):
    temporary = OUTPUT_DIR / "metrics.json.tmp"
    temporary.write_text(json.dumps(result, indent=2), encoding="utf-8")
    temporary.replace(OUTPUT_DIR / "metrics.json")

    if result["status"] == "ok":
        details = " ".join(f"{key}={value}" for key, value in result["metrics"].items())
    else:
        details = f"error={result['error']}"
    append_line("monitor.log", f"{result['timestamp']} status={result['status']} {details}")


def previous_status():
    try:
        content = (OUTPUT_DIR / "metrics.json").read_text(encoding="utf-8")
        return json.loads(content)["status"]
    except (OSError, ValueError, KeyError):
        return "ok"


def alert(result):
    if result["status"] == "fail":
        line = f"{result['timestamp']} ALERT database is down: {result['error']}"
    else:
        line = f"{result['timestamp']} RECOVERED database is back"
    append_line("alerts.log", line)


def read_interval():
    return int(os.environ.get("MONITOR_INTERVAL", "30"))


def is_fresh():
    age = time.time() - (OUTPUT_DIR / "metrics.json").stat().st_mtime
    return age <= 2 * read_interval()


def main():
    interval = read_interval()
    (OUTPUT_DIR / "alerts.log").touch()
    status = previous_status()
    while True:
        result = collect()
        save(result)
        if result["status"] != status:
            alert(result)
            status = result["status"]
        time.sleep(interval)


if __name__ == "__main__":
    if "--healthcheck" in sys.argv:
        sys.exit(0 if is_fresh() else 1)
    main()
