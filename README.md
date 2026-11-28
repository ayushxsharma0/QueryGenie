# QueryGenie — CLI RAG-Powered Text-to-SQL Agent

QueryGenie converts natural-language questions into SQL using schema RAG. It embeds SQLite table descriptions with Sentence Transformers, stores vectors in ChromaDB, retrieves relevant schema, generates SQL with Groq, validates read-only queries with SQLGlot, and executes them with Python's built-in `sqlite3`.

## Stack
- Python, Groq, Sentence Transformers, ChromaDB
- SQLite (`sqlite3` standard library; no SQLAlchemy)
- SQLGlot for SQL parsing and validation
- Rich for terminal formatting

## How it works
1. Inspect SQLite tables, columns and foreign-key relationships.
2. Embed each table description using `all-MiniLM-L6-v2`.
3. Persist embeddings and source text in ChromaDB.
4. Embed each question and retrieve the most relevant schema descriptions.
5. Ask Groq to generate SQL and a short explanation.
6. Use SQLGlot to allow one SELECT query only.
7. Execute through a read-only SQLite connection.
8. If validation or execution fails, send the error to Groq for up to two repair attempts.

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and add your Groq key:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```
Run:
```powershell
python main.py
```
The first run downloads the embedding model, creates a small four-table synthetic e-commerce database, and indexes its schema in `data/chroma/`.

## Example prompts
- Show the top 5 customers by total spend.
- Which product category generated the most revenue?
- List customers from India and their total number of orders.
- Show revenue from delivered orders by month.

Type `exit` to quit.

## Tests
```bash
pytest
```

## Resume description
**QueryGenie — RAG-Powered Text-to-SQL Agent** | Python, Groq, Sentence Transformers, ChromaDB, SQLite, SQLGlot

- Built an embedding-based schema retrieval pipeline using Sentence Transformers and ChromaDB to retrieve relevant tables, columns and relationships for natural-language questions.
- Integrated Groq LLMs for SQL generation with SQLGlot-based read-only query validation and bounded error-driven self-correction.
- Executed generated queries using Python's built-in sqlite3 module and developed a formatted command-line interface for interactive database analysis.

Only add evaluation metrics after testing against a labelled question set.

## Security
SQLGlot validation is not a complete security boundary. Query execution additionally uses SQLite read-only URI mode. This is a learning project, not a hardened production SQL gateway.
