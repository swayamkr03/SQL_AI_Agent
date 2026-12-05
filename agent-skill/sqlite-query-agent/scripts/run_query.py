#!/usr/bin/env python3
"""Read-only SQLite query runner for the sqlite-query-agent skill.

Usage:
  python run_query.py <db_path> --schema            # list tables, columns, row counts
  python run_query.py <db_path> "<SELECT ...>"      # run one read-only query
  python run_query.py <db_path> "<SELECT ...>" --limit 200 --format json

Safety layers (any one of them blocks writes):
  1. The database is opened read-only (SQLite URI mode=ro).
  2. PRAGMA query_only = ON is set on the connection.
  3. The SQL must be a single statement that starts with SELECT or WITH
     and contains no write/DDL keywords.
"""
import argparse
import json
import os
import re
import sqlite3
import sys

FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH|"
    r"PRAGMA|VACUUM|REINDEX|GRANT|REVOKE|BEGIN|COMMIT|ROLLBACK|SAVEPOINT|RELEASE)\b",
    re.IGNORECASE,
)


def strip_comments_and_strings(sql: str) -> str:
    """Remove comments and quoted literals so keyword checks ignore them."""
    sql = re.sub(r"--[^\n]*", " ", sql)
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    sql = re.sub(r"'(?:[^']|'')*'", "''", sql)
    sql = re.sub(r'"(?:[^"]|"")*"', '""', sql)
    return sql


def validate(sql: str) -> str:
    cleaned = strip_comments_and_strings(sql).strip().rstrip(";").strip()
    if not cleaned:
        raise ValueError("Empty query.")
    if ";" in cleaned:
        raise ValueError("Only one statement is allowed.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT (or WITH ... SELECT) queries are allowed.")
    bad = FORBIDDEN.search(cleaned)
    if bad:
        raise ValueError(f"Blocked keyword: {bad.group(1).upper()}. This tool is read-only.")
    return sql.strip().rstrip(";")


def connect(db_path: str) -> sqlite3.Connection:
    if not os.path.isfile(db_path):
        raise FileNotFoundError(f"Database not found: {db_path}")
    uri = "file:" + os.path.abspath(db_path) + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.execute("PRAGMA query_only = ON")
    return conn


def show_schema(conn: sqlite3.Connection) -> None:
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view') "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    if not tables:
        print("No tables found.")
        return
    for (name,) in tables:
        q = name.replace('"', '""')
        try:
            count = conn.execute(f'SELECT COUNT(*) FROM "{q}"').fetchone()[0]
        except sqlite3.Error:
            count = "?"
        print(f"\n## {name}  ({count} rows)")
        for _, col, ctype, notnull, _, pk in conn.execute(f'PRAGMA table_info("{q}")'):
            flags = " PK" if pk else ""
            flags += " NOT NULL" if notnull else ""
            print(f"  - {col} {ctype or ''}{flags}")
        for fk in conn.execute(f'PRAGMA foreign_key_list("{q}")'):
            print(f"  -> {fk[3]} references {fk[2]}.{fk[4]}")


def print_table(cols, rows) -> None:
    cells = [[("NULL" if v is None else str(v)) for v in r] for r in rows]
    widths = [min(40, max([len(c)] + [len(r[i]) for r in cells])) for i, c in enumerate(cols)]
    fmt = lambda vals: " | ".join(v[:40].ljust(w) for v, w in zip(vals, widths))
    print(fmt(cols))
    print("-+-".join("-" * w for w in widths))
    for r in cells:
        print(fmt(r))


def run(conn, sql, limit, fmt) -> None:
    cur = conn.execute(sql)
    cols = [d[0] for d in cur.description] if cur.description else []
    rows = cur.fetchmany(limit + 1)
    truncated = len(rows) > limit
    rows = rows[:limit]
    if fmt == "json":
        print(json.dumps({"columns": cols, "rows": rows, "truncated": truncated}, default=str, indent=2))
    else:
        print_table(cols, rows)
        print(f"\n{len(rows)} row(s)" + (f" (truncated at {limit}; refine the query)" if truncated else ""))


def main() -> int:
    p = argparse.ArgumentParser(description="Read-only SQLite query runner")
    p.add_argument("db_path")
    p.add_argument("sql", nargs="?")
    p.add_argument("--schema", action="store_true", help="show tables and columns")
    p.add_argument("--limit", type=int, default=100, help="max rows to print (default 100)")
    p.add_argument("--format", choices=["table", "json"], default="table")
    a = p.parse_args()
    try:
        conn = connect(a.db_path)
        if a.schema:
            show_schema(conn)
        elif a.sql:
            run(conn, validate(a.sql), max(1, a.limit), a.format)
        else:
            p.error("give --schema or a SQL query")
        return 0
    except (ValueError, FileNotFoundError) as e:
        print(f"REJECTED: {e}", file=sys.stderr)
        return 2
    except sqlite3.Error as e:
        print(f"SQL ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
