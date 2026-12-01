# AI-Powered SQL Assistant

Ask questions about a MySQL database in plain English.
The assistant writes the SQL with Gemini, runs it safely and explains the result.

A small t-shirt store database in `sample_db/` is included as a reference and test database.

## Files
```
ai-sql-assistant/
├── app.py              # Streamlit screen (run this)
├── db.py               # MySQL: connect, schema, run queries, safety check
├── llm.py              # Gemini: write SQL, fix SQL, explain results
├── requirements.txt
├── .env.example        # copy to .env and fill in
├── .gitignore
├── README.md
└── sample_db/          # reference / test database (t-shirt store)
    ├── tshirt_store_schema.sql
    ├── tshirt_store_queries.sql
    └── tshirt_store_notes.txt
```

## Quick start (sample database)
1. MySQL Workbench -> open `sample_db/tshirt_store_schema.sql` -> change the password on the `CREATE USER` line -> run all.
2. Copy `.env.example` to `.env`, add your Gemini API key and the same DB password.
3. `pip install -r requirements.txt`
4. `streamlit run app.py`

## Use your own database
1. Create a read-only MySQL user (`GRANT SELECT` only).
2. Set `DB_NAME`, `DB_USER`, `DB_PASSWORD` in `.env`.
3. Optional: write a notes file about your tables and set `DOMAIN_NOTES_FILE`.
4. Replace `EXAMPLES` in `app.py` with questions about your data.

## Safety
Read-only MySQL user + SELECT-only check + one statement only + automatic LIMIT.
