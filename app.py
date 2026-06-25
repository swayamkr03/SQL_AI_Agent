import re
import sqlite3

from langchain_ollama import OllamaLLM

DB_PATH = "Chinook_Sqlite.sqlite"
MODEL_NAME = "llama3.2"

llm = OllamaLLM(
    model=MODEL_NAME,
    temperature=0,
)


def get_schema(connection):
    rows = connection.execute(
        """
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
        ORDER BY name;
        """
    ).fetchall()

    return "\n\n".join(row[0] for row in rows)


def clean_sql(text):
    text = text.strip()
    text = re.sub(r"^```sql\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip().rstrip(";")


def validate_sql(sql):
    first_word = sql.lstrip().split(maxsplit=1)[0].lower()

    if first_word not in {"select", "with"}:
        raise ValueError("Only SELECT queries are allowed.")

    if ";" in sql:
        raise ValueError("Only one SQL statement is allowed.")


def generate_sql(question, schema):
    prompt = f"""
You are a SQLite expert. Write exactly one SQLite SELECT query for the user's question.
Return only SQL. Do not use markdown. Do not explain the query.

Important Chinook database relationships:
- Artist.ArtistId = Album.ArtistId
- Album.AlbumId = Track.AlbumId
- Track.TrackId = InvoiceLine.TrackId
- Invoice.InvoiceId = InvoiceLine.InvoiceId
- Customer.CustomerId = Invoice.CustomerId
- For album counts by artist, join Artist to Album and count Album.AlbumId.

Database schema:
{schema}

Question: {question}
SQL:
"""

    return clean_sql(llm.invoke(prompt))


def run_sql(connection, sql):
    cursor = connection.execute(sql)
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    return columns, rows


def format_results(columns, rows):
    if not rows:
        return "No rows returned."

    lines = [" | ".join(columns)]
    lines.append(" | ".join("-" for _ in columns))

    for row in rows[:20]:
        lines.append(" | ".join(str(value) for value in row))

    return "\n".join(lines)


def generate_answer(question, sql, result_table):
    prompt = f"""
Answer the user's question using only the SQL result below.
Be concise.

Question: {question}
SQL: {sql}
SQL result:
{result_table}

Answer:
"""

    return llm.invoke(prompt).strip()


def main():
    connection = sqlite3.connect(DB_PATH)
    schema = get_schema(connection)

    print("Ask questions about the Chinook database.")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("Question: ").strip()

        if question.lower() in {"exit", "quit"}:
            break

        if not question:
            continue

        try:
            sql = generate_sql(question, schema)
            validate_sql(sql)
            columns, rows = run_sql(connection, sql)
            result_table = format_results(columns, rows)
            answer = generate_answer(question, sql, result_table)
        except Exception as error:
            print(f"\nError: {error}\n")
            continue

        print("\nSQL:")
        print(sql)
        print("\nAnswer:")
        print(answer)
        print()

    connection.close()


if __name__ == "__main__":
    main()
