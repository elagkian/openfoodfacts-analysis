from pathlib import Path
from sqlalchemy import text


def exec_sql_file(engine, path: str):
    sql = Path(path).read_text(encoding="utf-8")

    statements = [s.strip() for s in sql.split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
