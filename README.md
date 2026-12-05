# AI SQL Agent

A local AI SQL assistant that uses Ollama, Llama, and SQLite to answer questions about the Chinook sample database.

## Features

- Runs locally with Ollama
- Uses the free Llama model
- Connects to the Chinook SQLite database
- Shows the generated SQL query and final answer
- Blocks non-SELECT SQL statements for safer local querying

## Requirements

- Python 3.10 or newer
- Ollama installed
- The `llama3.2` model pulled locally

## Setup

Install Ollama from:

https://ollama.com/download

Pull the model:

```powershell
ollama pull llama3.2
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install Python packages:

```powershell
pip install -r requirements.txt
```

## Run

```powershell
python app.py
```

Ask a question, for example:

```text
Which artist has the most albums?
```

Type `exit` to quit.

Example output:

```text
SQL:
SELECT T1.Name, COUNT(T2.AlbumId) AS AlbumCount
FROM Artist AS T1
INNER JOIN Album AS T2 ON T1.ArtistId = T2.ArtistId
GROUP BY T1.Name
ORDER BY AlbumCount DESC
LIMIT 1

Answer:
Iron Maiden has the most albums.
```

## Use it as an AI agent skill

This project is also available as an agent skill for Claude Code, Cursor, Codex and
other agents that support `SKILL.md`. It works with any SQLite database, not just
Chinook, and needs no Ollama or local model because your agent writes the SQL. The
same SELECT-only safety applies.

- Get it free on Agensi: https://www.agensi.io/skills/sqlite-query-agent
- Source: [`agent-skill/sqlite-query-agent`](agent-skill/sqlite-query-agent)

## Project Files

- `app.py` - Main Python app
- `Chinook_Sqlite.sqlite` - Local SQLite sample database
- `requirements.txt` - Python dependencies
- `agent-skill/sqlite-query-agent/` - Agent skill version (SKILL.md + read-only query script)
