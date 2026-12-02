# AI-Powered SQL Assistant
Built an NLP-to-SQL assistant enabling non-technical users to query databases   using natural language.

## Live Link
Hosted on Streamlit Community Cloud. https://ai-sqlquery-assistant.streamlit.app/

<img width="1642" height="867" alt="image" src="https://github.com/user-attachments/assets/a10797a5-82d9-43e7-802c-13af6d9d6ccb" />

## Objective
Ask questions about a SQLite database in plain English.
The assistant writes the SQL with Gemini, runs it safely and explains the result.

A small t-shirt store database in `sample_db/` is included as a reference and test database.

## Project Architecture
```
ai-sql-assistant/
├── app.py              # Streamlit screen (run this)
├── db.py               # SQLite: connect, schema, run queries, safety check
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

## Run locally (Windows)

1. Install Python.
2. Open PowerShell in the project folder and create a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

3. Install Dependencies

   
   ```powershell
   python -m pip install -r requirements.txt

4. Create .env from the example:

    
   ```powershell
   Copy-Item .env.example .env

5. Add your Gemini API key to .env:
   
   ```powershell
   GOOGLE_API_KEY=your_api_key

6. Make sure mystore.db exists. If it is missing, create the sample database:

   
   ```powershell
   python build_sqlite_db.py

7. Start the app:

   
   ```powershell
   streamlit run app.py

   Open the local URL printed in the terminal, usually http://localhost:8501.
   Keep .env private; do not commit it to GitHub. ``````


## Author 
Anurag Tiwari



