import sqlite3
from .database import execute_read_query
from .sql_validator import validate_read_only_select, UnsafeQueryError

class TextToSQLAgent:
    def __init__(self, database_path: str, generator, vector_store):
        self.database_path = database_path
        self.generator = generator
        self.vector_store = vector_store

    def answer(self, question: str, history=None, max_retries: int = 2):
        retrieved = self.vector_store.retrieve(question, top_k=4)
        if not retrieved:
            raise RuntimeError("No schema retrieved. Check the ChromaDB index.")
        schema = "\n".join(retrieved)
        generated = self.generator.generate(question, schema, history)
        sql, explanation = generated["sql"], generated["explanation"]
        attempts, last_error = 0, None
        while attempts <= max_retries:
            try:
                safe_sql = validate_read_only_select(sql, "sqlite")
                columns, rows, truncated = execute_read_query(
                    self.database_path, safe_sql, max_rows=100)
                return {"sql": safe_sql, "explanation": explanation,
                        "columns": columns, "rows": rows, "attempts": attempts + 1,
                        "truncated": truncated, "retrieved_schema": retrieved}
            except (UnsafeQueryError, sqlite3.Error) as exc:
                last_error = str(exc)
                if attempts >= max_retries:
                    break
                attempts += 1
                repair_prompt = (
                    f"The previous SQL failed validation or execution.\nSQL: {sql}\n"
                    f"Error: {last_error}\nOriginal question: {question}\n"
                    "Repair it. Return JSON with sql and explanation. Use only the "
                    "supplied schema and one read-only SELECT.")
                generated = self.generator.generate(repair_prompt, schema, history)
                sql, explanation = generated["sql"], generated["explanation"]
        raise RuntimeError(f"Query failed after {attempts + 1} attempt(s): {last_error}")
