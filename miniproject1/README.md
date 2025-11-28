# SQL Query Generator (Streamlit)

A small Streamlit app that converts natural-language prompts into SQL queries using an OpenAI-compatible model (OpenRouter). It provides a tidy UI with a sidebar for model selection, optional DB schema input, examples, and a history of generated queries. Generated SQL appears in a styled box and can be copied or downloaded.

## Features
- Convert natural language to SQL using an LLM (OpenRouter/OpenAI-compatible client).
 - Sidebar controls: model selection, examples, and optional DB schema input.
- Centered, boxed SQL result with Copy and Download buttons.
- In-memory session history persisted to `history.json` in the project root.
- Safe rendering: SQL is HTML-escaped before being embedded in the UI.

## Quick start (Windows / PowerShell)

1. Create and activate a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Provide your OpenRouter API key. You can either:

- Create `.streamlit/secrets.toml` with the following content:

```toml
openrouter_api_key = "your_key_here"
```

- Or set an environment variable before running Streamlit:

```powershell
$env:OPENROUTER_API_KEY = "your_key_here"
```

4. Run the app:

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\app.py
```

5. Open your browser at: http://localhost:8501

## Usage notes
- Paste a brief description of the desired query into the main text area and click "Generate SQL".
- If you paste a DB schema into the sidebar expander, it will be included in the system prompt and the model will use it to generate more accurate queries.
- Generated queries are saved to `history.json` in the project root (best-effort). If you prefer not to track history, delete or ignore that file.

## Files of interest
- `app.py` — main Streamlit app.
- `requirements.txt` — Python dependencies.
- `.streamlit/secrets.toml` — not included in repo; contains your API key when present.
- `history.json` — created at runtime to persist history. Consider adding it to `.gitignore`.

## Troubleshooting
- If Streamlit raises a secret-not-found error, ensure `.streamlit/secrets.toml` exists or `OPENROUTER_API_KEY` is set in the environment, then restart the Streamlit server.
- If the model call fails, check your API key and network connectivity.
- If the clipboard copy button doesn't work, try a modern browser (Chrome, Edge) on localhost.

## Security
- Do not commit `.streamlit/secrets.toml` or `history.json` containing sensitive keys into version control. Add `.streamlit/secrets.toml` and `history.json` to `.gitignore`.

## Next improvements (suggested)
- Add timestamps and usernames to history entries.
- Provide explicit UI controls to export/import or clear history.
- Replace the inline JS copy button with a Streamlit Component for more robust clipboard handling.

---

If you'd like, I can add `.gitignore` entries for secrets/history and include a small sample `history.json` with anonymized entries for testing.
