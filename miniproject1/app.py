import streamlit as st
import openai
import os
import html
import json
from pathlib import Path

# Get your OpenRouter API key from Streamlit secrets or environment.
# Accessing `st.secrets` can raise StreamlitSecretNotFoundError when no secrets
# file/directory exists, so wrap in try/except and fall back to environment var.
api_key = None
try:
    # This may raise if no secrets.toml is present
    api_key = st.secrets.get("openrouter_api_key")
except Exception:
    api_key = None

if not api_key:
    api_key = os.environ.get("OPENROUTER_API_KEY")

# Set up the OpenAI client for OpenRouter only when we have an API key.
client = None
if api_key:
    try:
        client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
    except Exception:
        # If initialization fails, leave client as None and show an error later in the UI.
        client = None

st.set_page_config(page_title="SQL Query Generator0", layout="wide")

st.title("SQL Query Generator")
st.write("Describe your query in natural language for SQL generation.")

# Inject lightweight custom CSS for styling (includes Google Fonts)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Roboto+Mono:wght@400;700&display=swap');

    /* Center main content and limit width */
    /* Increased top padding to avoid being visually cut off by Streamlit's header */
    .block-container{max-width:900px; margin-left:auto; margin-right:auto; padding-top:3.5rem;}

    /* Global font */
    html, body, [class^="css"], .stApp { font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }

    /* Title style */
    .stTitle { color: #0f4c81; font-weight:700; }

    /* Buttons */
    .stButton>button { background-color: #0f4c81; color: #fff; border-radius: 8px; padding: 8px 14px; }
    div[data-testid="stDownloadButton"] button { background-color: #006d5b; }

    /* Centered result styling */
    .center-result { display:flex; justify-content:center; }
    /* Box that holds the SQL result */
    .sql-box { background: #ffffff; border: 1px solid #e6eef6; border-radius: 10px; padding: 12px; box-shadow: 0 6px 18px rgba(15,76,129,0.06); max-width:720px; }
    .center-result .sql-code { background:transparent; border-radius:6px; padding:0; max-width:700px; overflow:auto; font-family: 'Roboto Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, monospace; font-size:14px; white-space:pre-wrap; }

    /* Quick visual tweak for sidebar */
    [data-testid="stSidebar"] { background-color: #fbfdff; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar settings
st.sidebar.header("Settings")
if not api_key or client is None:
    st.sidebar.warning("OpenRouter API key not found. Add it to `.streamlit/secrets.toml` or set `OPENROUTER_API_KEY`.")

model = st.sidebar.selectbox("Model", ["mistralai/mistral-7b-instruct:free"], index=0)
st.sidebar.markdown("---")
with st.sidebar.expander("Examples"):
    st.write("Find users who signed up this month and have not verified their email:")
    st.code("SELECT * FROM users WHERE signup_date >= '2025-10-01' AND verified = 0;", language="sql")
    st.write("Count orders per customer in last 30 days:")
    st.code("SELECT customer_id, COUNT(*) AS orders FROM orders WHERE created_at >= CURRENT_DATE - INTERVAL '30 days' GROUP BY customer_id;", language="sql")

# Optional DB schema input
with st.sidebar.expander("Database schema (optional)"):
    st.session_state.db_schema = st.text_area("Paste table schemas here (DDL or plain text)", height=120, value=st.session_state.get("db_schema", ""))

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Describe the SQL you want")
    # Use session_state for the text area so we can programmatically load previous prompts
    user_input = st.text_area("Natural language description", height=160, placeholder='e.g. List active customers who placed an order in the last 7 days', key="user_input")
    generate = st.button("Generate SQL", key="generate")

with col2:
    st.subheader("Quick tips")
    st.markdown("- Be specific about tables and columns when possible.\n- Ask for sample limits (e.g. LIMIT 10) if you want short results.")
    st.markdown("---")
    st.subheader("Last result")
    # Result will be shown centered below the main columns

# Initialize history storage in session state (with optional persistence)
if "history" not in st.session_state:
    history_file = Path(__file__).parent / "history.json"
    if history_file.exists():
        try:
            with open(history_file, "r", encoding="utf-8") as f:
                st.session_state.history = json.load(f)
        except Exception:
            st.session_state.history = []
    else:
        st.session_state.history = []

# DB schema stored in session state
if "db_schema" not in st.session_state:
    st.session_state.db_schema = ""

if not api_key or client is None:
    st.error(
        "OpenRouter API key not found or client couldn't be initialized.\n"
        "Add your key to `.streamlit/secrets.toml` as `openrouter_api_key = \"your_key\"` "
        "or set the environment variable `OPENROUTER_API_KEY` before running Streamlit."
    )
    st.markdown(
        """
    Example `.streamlit/secrets.toml` entry:
    ```toml
    openrouter_api_key = "your_key_here"
    ```
    """
    )
else:
    # Only call the API when the user explicitly clicks Generate
    if generate and st.session_state.user_input and st.session_state.user_input.strip():
        with st.spinner("Generating SQL query..."):
            try:
                # Build system prompt, optionally include DB schema
                system_prompt = "You are an expert SQL assistant. Convert user input into SQL queries only."
                if st.session_state.get("db_schema"):
                    system_prompt += "\nDatabase schema:\n" + st.session_state.get("db_schema")

                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": st.session_state.user_input}
                    ],
                )
                # Some responses may differ in structure; defensively pull text
                sql_query = getattr(response.choices[0].message, "content", None) or response.choices[0].message.content
                sql_query = sql_query.strip()
                st.success("Here's your SQL query:")
                # Center the result by creating three columns and putting the result in the middle one
                c_left, c_center, c_right = st.columns([1, 2, 1])
                with c_center:
                    # Render a safe HTML preformatted block so we can style it with CSS
                    safe_sql = html.escape(sql_query)
                    # Provide an id so JS can copy the content
                    st.markdown(f'<div class="center-result"><div class="sql-box"><pre id="sqlResult" class="sql-code">{safe_sql}</pre></div></div>', unsafe_allow_html=True)
                    st.download_button("Download SQL", sql_query, file_name="query.sql", mime="text/sql")
                    # Copy-to-clipboard button using a small JS snippet
                    copy_js = """
                    <script>
                    function copySql(){
                        const text = document.getElementById('sqlResult').innerText;
                        navigator.clipboard.writeText(text).then(()=>{
                            const btn = document.getElementById('copyBtn');
                            btn.innerText = 'Copied!';
                            setTimeout(()=>btn.innerText='Copy SQL',1500);
                        });
                    }
                    </script>
                    <button id="copyBtn" onclick="copySql()">Copy SQL</button>
                    """
                    st.markdown(copy_js, unsafe_allow_html=True)
                # Save to history (keep newest at end). Limit history to last 50 entries.
                entry = {
                    "prompt": st.session_state.user_input,
                    "sql": sql_query,
                    "model": model,
                }
                st.session_state.history.append(entry)
                # Persist history to disk (best-effort)
                try:
                    history_file = Path(__file__).parent / "history.json"
                    with open(history_file, "w", encoding="utf-8") as f:
                        json.dump(st.session_state.history, f, ensure_ascii=False, indent=2)
                except Exception:
                    pass
                if len(st.session_state.history) > 50:
                    st.session_state.history = st.session_state.history[-50:]
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    else:
        # Show an empty code block or hint in the centered area when nothing generated yet
        c_left, c_center, c_right = st.columns([1, 2, 1])
        with c_center:
            st.info("No SQL generated yet — type a description and click 'Generate SQL'.")

# History UI in sidebar (below examples)
with st.sidebar.expander("History", expanded=False):
    if st.session_state.history:
        # show most recent first
        labels = [f"{len(st.session_state.history)-i}: {h['prompt'][:80].replace('\n',' ')}" for i, h in enumerate(st.session_state.history[::-1])]
        sel = st.selectbox("Previous prompts", labels, key="history_select")
        sel_index = labels.index(sel)
        # map back to history index
        hist_idx = len(st.session_state.history) - 1 - sel_index
        if st.button("Load selected", key="load_history"):
            st.session_state.user_input = st.session_state.history[hist_idx]["prompt"]
        if st.button("Delete selected", key="delete_history"):
            st.session_state.history.pop(hist_idx)
    else:
        st.info("No history yet — generate a query to populate history.")