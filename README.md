# AI-Powered SQL Assistant
Built an NLP-to-SQL assistant enabling non-technical users to query databases   using natural language.

<img width="1642" height="867" alt="image" src="https://github.com/user-attachments/assets/a10797a5-82d9-43e7-802c-13af6d9d6ccb" />

## Objective
Ask questions about a MySQL database in plain English.
The assistant writes the SQL with Gemini, runs it safely and explains the result.

A small t-shirt store database in `sample_db/` is included as a reference and test database.

## Project Architecture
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

## Features
Natural language to SQL: no SQL knowledge needed
Self-correcting: if MySQL rejects a query, the AI gets the error and one chance to fix it
Plain-English answers: a 2–4 sentence summary of the result
Data tools: table view, optional bar chart, CSV download, "SQL used" viewer

## Author 
Anurag Tiwari



