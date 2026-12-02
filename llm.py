"""
llm.py - everything about Gemini:
write SQL, fix SQL, explain results. The prompts are generic,
so the assistant works with any SQLite database.
"""

import os
from pathlib import Path

from langchain_google_genai import GoogleGenerativeAI


def get_llm():
    """Create the Gemini model. temperature=0 gives steady, repeatable answers."""
    return GoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )


def get_notes():
    """Optional notes about your database (a text file). Returns "" if none."""
    notes_file = os.getenv("DOMAIN_NOTES_FILE", "")
    if notes_file == "":
        return ""
    path = Path(__file__).resolve().parent / notes_file
    if not path.exists():
        return ""
    return f"\nNotes about this database:\n{path.read_text(encoding='utf-8').strip()}\n"


def clean_sql(raw_text):
    """Remove markdown fences like ```sql and extra labels from the AI answer."""
    sql = raw_text.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()

    for label in ["SQLQuery:", "SQL Query:", "SQL:"]:
        if sql.lower().startswith(label.lower()):
            sql = sql[len(label):].strip()

    return sql.rstrip(";").strip()


def generate_sql(llm, question, schema):
    """Ask the AI to turn an English question into a SQLite SELECT query."""
    prompt = f"""
You are a SQLite expert.
Write ONE SQLite SELECT query that answers the question.

Database schema:
{schema}
{get_notes()}
Rules:
- Use only the tables and columns in the schema.
- Return ONLY the SQL query. No explanation, no markdown, no backticks.
- Use only SELECT. Never change data.
- Give result columns short, readable names using AS.

Question: {question}
"""
    return llm.invoke(prompt)


def fix_sql(llm, question, schema, bad_sql, error_message):
    """Give the AI the SQLite error and ask for a corrected query."""
    prompt = f"""
You are a SQLite expert. This query failed in SQLite.

Database schema:
{schema}
{get_notes()}
Question: {question}

Failed query:
{bad_sql}

SQLite error:
{error_message}

Write a corrected SQLite SELECT query.
Return ONLY the SQL query. No explanation, no markdown, no backticks.
"""
    return llm.invoke(prompt)


def explain_result(llm, question, sql, result_df):
    """Ask the AI to explain the query result in simple English."""
    if result_df.empty:
        result_text = "The query returned no rows."
    else:
        # Only send the first 20 rows to keep the prompt small
        result_text = result_df.head(20).to_string(index=False)

    prompt = f"""
You are a friendly data assistant.
Answer the user's question in simple English using the query result.

Question: {question}
SQL used: {sql}
Total rows returned: {len(result_df)}
Result (first 20 rows at most):
{result_text}

Keep the answer to 2-4 sentences. Mention the important numbers.
Do not mention SQL or tables in the answer.
"""
    return llm.invoke(prompt)
