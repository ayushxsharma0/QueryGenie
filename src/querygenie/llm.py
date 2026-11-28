import json
from groq import Groq

SYSTEM_PROMPT = """You are QueryGenie, a careful text-to-SQL assistant.
Return ONLY valid JSON with keys: sql and explanation.
Use only tables and columns in the supplied schema context.
Generate exactly one read-only SELECT query (SELECT may use a WITH/CTE).
Never generate INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE,
PRAGMA, ATTACH, DETACH, or multiple statements.
Do not guess columns. If the question cannot be answered from the schema,
return an empty sql string and explain why.
Use explicit JOIN conditions. Limit output to 100 rows unless asked otherwise.
Do not include markdown fences.
"""

class GroqSQLGenerator:
    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")
        self.client = Groq(api_key=api_key)
        self.model = model

    def generate(self, question: str, schema_context: str, history=None):
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend((history or [])[-4:])
        messages.append({"role": "user", "content":
            f"Relevant database schema:\n{schema_context}\n\nQuestion:\n{question}\nReturn JSON only."})
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=0.1,
            response_format={"type": "json_object"})
        raw = response.choices[0].message.content or "{}"
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError("Groq returned invalid JSON.") from exc
        return {"sql": str(data.get("sql", "")).strip(),
                "explanation": str(data.get("explanation", "")).strip()}
