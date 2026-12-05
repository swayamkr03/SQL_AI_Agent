---
name: sqlite-query-agent
description: Answer plain-English questions about any SQLite database (.db, .sqlite, .sqlite3) with safe, read-only SQL. Use when the user asks what is in a SQLite file, wants totals, rankings, trends or lookups from it, or asks for a SQL query against it.
---

# SQLite Query Agent

Turn a user's question into a correct, read-only SQL query, run it on their SQLite
database, and explain the answer in plain language. The database is never modified.

## Requirements
- Python 3.8+ (standard library only, nothing to install)
- A SQLite database file the user points to

All queries MUST go through `scripts/run_query.py` (path relative to this skill's folder).
Never open the database another way and never write to it.

## Workflow

1. **Find the database.** Use the path the user gives. If none is given, look for
   `*.db`, `*.sqlite` or `*.sqlite3` files in the working folder; if there are several,
   ask which one.

2. **Read the schema first, every time.**
   ```bash
   python scripts/run_query.py <db_path> --schema
   ```
   Note table names, columns, primary keys and the `->` foreign-key lines.
   Never guess a table or column name.

3. **Write one query.**
   - A single `SELECT` (or `WITH ... SELECT`). No INSERT, UPDATE, DELETE, DROP, ALTER,
     CREATE, ATTACH or PRAGMA: the script rejects them.
   - Join along the foreign keys shown in the schema.
   - Select only the columns needed; add `ORDER BY` for rankings and `LIMIT` for "top N".
   - For text matching use `LIKE '%term%'` (case-insensitive for ASCII in SQLite).
   - Dates in SQLite are usually text: use `strftime('%Y', col)`, `date(col)` etc.

4. **Run it.**
   ```bash
   python scripts/run_query.py <db_path> "<your SQL>"
   ```
   Options: `--limit N` (default 100 rows printed), `--format json`.

5. **Handle errors.** If you get `SQL ERROR`, read the message, re-check the schema,
   fix the query and run it again (up to 2 retries). If you get `REJECTED`, the request
   needs a write: tell the user this skill is read-only.

6. **Answer.** Lead with the direct answer in one or two sentences, then show the
   result (a short table for multiple rows). Show the SQL you ran in a code block so the
   user can reuse it. If the output says it was truncated, say so and offer to refine.

## If the user asks to change data
Explain that this skill is read-only by design. You may write the UPDATE/INSERT
statement for them to review and run themselves, but never execute it.

## Examples

**"Who are the top 5 customers by total spend?"** (Chinook sample DB)
```sql
SELECT c.FirstName || ' ' || c.LastName AS customer, ROUND(SUM(i.Total), 2) AS spent
FROM Customer c JOIN Invoice i ON i.CustomerId = c.CustomerId
GROUP BY c.CustomerId ORDER BY spent DESC LIMIT 5
```

**"How many orders per month in 2024?"**
```sql
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS orders
FROM orders WHERE strftime('%Y', order_date) = '2024'
GROUP BY month ORDER BY month
```
