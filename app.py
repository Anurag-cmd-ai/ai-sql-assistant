"""
app.py - the Streamlit screen.   Run with:  streamlit run app.py

Flow: question -> AI writes SQL -> clean -> safety check -> run in SQLite
      (if SQLite gives an error, the AI gets ONE chance to fix the query)
      -> show table -> AI explains the result
"""

import os
import time
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
try:
    for key, value in st.secrets.items(): 
        if isinstance(value, str):
            os.environ.setdefault(key, value)
except Exception:
    pass  

# This must be the first Streamlit command
st.set_page_config(page_title="AI-Powered SQL Assistant", page_icon="🗄️", layout="wide")

from db import (
    add_limit, get_engine, get_schema, get_settings, get_table_overview,
    is_safe_sql, run_query, test_connection,
)
from llm import clean_sql, explain_result, fix_sql, generate_sql, get_llm

# Examples for the SAMPLE t-shirt database. Replace them when you use your own data.
EXAMPLES = [
    "How many t-shirts are in stock in total?",
    "What is the average price of each brand?",
    "Which t-shirts have a discount above 20%?",
    "Show the 5 most expensive t-shirts",
    "What is the stock value of each brand?",
    "Which Nike t-shirts are Red?",
]


# cache_resource = create these only once, not on every click
@st.cache_resource
def load_engine():
    return get_engine()


@st.cache_resource
def load_llm():
    return get_llm()


@st.cache_data(ttl=60)
def load_tables(_engine):
    return get_table_overview(_engine)


def run_pipeline(question, engine, llm, max_rows):
    """Answer one question. Returns a dictionary; 'error' is None when it worked."""
    start_time = time.perf_counter()

    schema = get_schema(engine)
    sql = clean_sql(generate_sql(llm, question, schema))
    was_fixed = False

    # Try at most 2 times: the original query, then one AI-fixed query
    for attempt in range(2):
        safe, message = is_safe_sql(sql)
        if not safe:
            return {"error": f"Query blocked: {message}", "sql": sql}

        sql = add_limit(sql, max_rows)

        try:
            df = run_query(engine, sql)
            break
        except Exception as error:
            if attempt == 1:
                return {"error": f"The query failed twice. Last error: {error}", "sql": sql}
            sql = clean_sql(fix_sql(llm, question, schema, sql, str(error)))
            was_fixed = True

    return {
        "error": None,
        "question": question,
        "sql": sql,
        "df": df,
        "answer": explain_result(llm, question, sql, df),
        "seconds": time.perf_counter() - start_time,
        "was_fixed": was_fixed,
    }


def show_sidebar(engine):
    """Left panel. Returns the 'max rows' setting."""
    settings = get_settings()
    with st.sidebar:
        st.subheader("Connection")
        st.success(f"Connected to `{settings['file']}`")
        st.caption("SQLite file, opened read-only")

        st.subheader("Settings")
        max_rows = st.slider("Max rows shown", 10, 500, 100, step=10)

        st.subheader("Tables")
        for table in load_tables(engine):
            with st.expander(f"{table['table']}  ({table['rows']} rows)"):
                st.write(", ".join(table["columns"]))
    return max_rows


def queue_question(question):
    """Example-button callback: remember the question so it runs next."""
    st.session_state["pending_question"] = question


def show_result(result):
    """Answer first, then numbers, table, optional chart, download and SQL."""
    df = result["df"]

    st.caption(f"Question: {result['question']}")

    with st.container(border=True):
        st.markdown("**Answer**")
        st.write(result["answer"])

    col1, col2, col3 = st.columns(3)
    col1.metric("Rows", len(df))
    col2.metric("Columns", df.shape[1])
    col3.metric("Time", f"{result['seconds']:.1f} s")

    if result["was_fixed"]:
        st.caption("The first query failed, so the AI corrected it automatically.")

    st.markdown("**Data**")
    st.dataframe(df, hide_index=True)

    # A bar chart needs 2+ rows, one label column and at least one number column
    number_cols = list(df.select_dtypes("number").columns)
    label_cols = [c for c in df.columns if c not in number_cols]
    if len(df) >= 2 and number_cols and label_cols:
        if st.checkbox("Show chart"):
            st.bar_chart(df.set_index(label_cols[0])[number_cols])

    st.download_button("Download CSV", df.to_csv(index=False), "result.csv", "text/csv")

    st.markdown("**SQL Query:**")
    st.code(result["sql"], language="sql")


def main():
    st.title("AI-Powered SQL Assistant")
    st.caption("Ask in plain English. The app writes the SQL, runs it on MySQL and explains the result.")
    app_password = os.getenv("APP_PASSWORD")
    if app_password:
       entered = st.text_input("Password", type="password")
       if entered != app_password:
          st.stop()
 
    if not os.getenv("GOOGLE_API_KEY"):
        st.error("GOOGLE_API_KEY is missing. Add it to your .env file.")
        st.stop()

    engine = load_engine()
    connected, message = test_connection(engine)
    if not connected:
        st.error(message)
        st.info("Check that MySQL is running and that DB_USER / DB_PASSWORD in .env are correct.")
        st.stop()

    llm = load_llm()
    max_rows = show_sidebar(engine)

    # A form runs only when Ask is pressed (or Enter)
    with st.form("question_form"):
        question = st.text_input(
            "Ask a question about your data",
            placeholder="e.g. How many rows are in each table?",
        )
        submitted = st.form_submit_button("Ask", type="primary")

    st.caption("Examples (written for the sample t-shirt database)")
    columns = st.columns(3)
    for index, example in enumerate(EXAMPLES):
        columns[index % 3].button(
            example, key=f"example_{index}", on_click=queue_question,
            args=(example,), use_container_width=True,
        )

    # A question can come from an example button or from the form
    question_to_run = st.session_state.pop("pending_question", None)
    if submitted:
        question_to_run = question.strip()
        if question_to_run == "":
            st.warning("Please type a question first.")

    if question_to_run:
        try:
            with st.spinner("Working on it..."):
                result = run_pipeline(question_to_run, engine, llm, max_rows)
        except Exception as error:
            result = {"error": f"Something went wrong: {error}", "sql": None}

        if result["error"]:
            st.session_state.pop("last_result", None)
            st.error(result["error"])
            if result["sql"]:
                st.code(result["sql"], language="sql")
        else:
            st.session_state["last_result"] = result

    st.divider()

    # last_result is kept so ticking "Show chart" does not lose the answer
    if "last_result" in st.session_state:
        show_result(st.session_state["last_result"])


main()
