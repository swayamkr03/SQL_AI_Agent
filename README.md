# AI SQL Agent

A local AI SQL agent that uses Ollama and LangChain to answer questions about the Chinook SQLite sample database.

## Features

- Runs locally with Ollama
- Uses the free Llama model
- Connects to the Chinook SQLite database
- Shows the generated SQL queries in the terminal with `verbose=True`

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

## Project Files

- `app.py` - Main Python app
- `Chinook_Sqlite.sqlite` - Local SQLite sample database
- `requirements.txt` - Python dependencies
