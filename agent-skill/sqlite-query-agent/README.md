# SQLite Query Agent (agent skill)

Ask your AI agent (Claude Code, Cursor, Codex, Gemini CLI, ...) plain-English questions
about any SQLite database. The agent reads the schema, writes the SQL, runs it read-only
and explains the answer.

This is the agent-skill version of the main SQL_AI_Agent app in this repo. It needs no
Ollama or local model, because your agent writes the SQL.

**Get it on Agensi (free):** https://www.agensi.io/skills/sqlite-query-agent

## What's inside
- `SKILL.md` - instructions the agent follows
- `scripts/run_query.py` - read-only query runner (Python 3.8+, standard library only)

## Install manually
Copy the `sqlite-query-agent` folder into your agent's skills folder, for example
`~/.claude/skills/` for Claude Code, then ask a question about a `.db` / `.sqlite` file.

## Safety
Three independent guards block any change to your data: the file is opened in
read-only mode, `PRAGMA query_only` is on, and only single SELECT/WITH statements
are accepted.

## Try the script yourself
```bash
python scripts/run_query.py ../../Chinook_Sqlite.sqlite --schema
python scripts/run_query.py ../../Chinook_Sqlite.sqlite "SELECT Name FROM Artist LIMIT 5"
```
