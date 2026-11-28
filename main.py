import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich import box

from querygenie.config import settings
from querygenie.database import initialize_demo_database, get_schema_documents
from querygenie.vector_store import SchemaVectorStore
from querygenie.llm import GroqSQLGenerator
from querygenie.agent import TextToSQLAgent

console = Console()

def display_result(result):
    console.print(Panel(result["explanation"] or "Query executed successfully.",
                        title="Explanation", border_style="green"))
    console.print(Panel(result["sql"], title="Generated SQL", border_style="cyan"))
    table = Table(box=box.ROUNDED)
    for col in result["columns"]:
        table.add_column(str(col), overflow="fold")
    for row in result["rows"]:
        table.add_row(*(str(row.get(col, "")) for col in result["columns"]))
    if result["columns"]:
        console.print(table)
    console.print(
        f"[dim]Rows: {len(result['rows'])} | Attempts: {result['attempts']} | "
        f"Retrieved schema documents: {len(result['retrieved_schema'])}[/dim]")
    if result["truncated"]:
        console.print("[yellow]Showing first 100 rows only.[/yellow]")

def main():
    console.print(Panel.fit(
        "[bold cyan]QUERYGENIE[/bold cyan]\nRAG-Powered Text-to-SQL Assistant",
        border_style="cyan"))
    if not settings.groq_api_key:
        console.print("[red]Missing GROQ_API_KEY. Copy .env.example to .env and add your key.[/red]")
        return

    console.print("[cyan]Preparing demo database...[/cyan]")
    initialize_demo_database(settings.database_path)
    schema_docs = get_schema_documents(settings.database_path)
    console.print(f"[green]Database ready: {settings.database_path} ({len(schema_docs)} tables)[/green]")

    console.print("[cyan]Loading embedding model and indexing schema...[/cyan]")
    vector_store = SchemaVectorStore(settings.chroma_path, settings.embedding_model)
    vector_store.index_schema(schema_docs)
    console.print("[green]Schema embeddings stored in ChromaDB.[/green]")

    generator = GroqSQLGenerator(settings.groq_api_key, settings.groq_model)
    agent = TextToSQLAgent(settings.database_path, generator, vector_store)
    history = []
    console.print(Panel("Ask about customers, orders, products and revenue.\nType 'exit' to quit.",
                        title="Ready", border_style="green"))
    while True:
        question = Prompt.ask("\n[bold cyan]You[/bold cyan]").strip()
        if question.lower() in {"exit", "quit"}:
            console.print("[bold green]Goodbye![/bold green]")
            break
        if not question:
            continue
        try:
            with console.status("[cyan]Retrieving schema, generating and validating SQL..."):
                result = agent.answer(question, history)
            display_result(result)
            history.extend([
                {"role": "user", "content": question},
                {"role": "assistant", "content": f"SQL: {result['sql']}\n{result['explanation']}"},
            ])
            history = history[-6:]
        except Exception as exc:
            console.print(Panel(str(exc), title="Query failed", border_style="red"))

if __name__ == "__main__":
    main()
