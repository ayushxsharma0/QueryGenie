import sqlglot
from sqlglot import exp

class UnsafeQueryError(ValueError):
    pass

def validate_read_only_select(sql: str, dialect: str = "sqlite") -> str:
    if not sql or not sql.strip():
        raise UnsafeQueryError("The model did not return a SQL query.")
    try:
        statements = sqlglot.parse(sql, read=dialect)
    except sqlglot.errors.ParseError as exc:
        raise UnsafeQueryError(f"SQL parsing failed: {exc}") from exc
    if len(statements) != 1 or statements[0] is None:
        raise UnsafeQueryError("Only one SQL statement is allowed.")
    tree = statements[0]
    if not isinstance(tree, exp.Query):
        raise UnsafeQueryError("Only SELECT queries (including SELECT CTEs) are allowed.")
    forbidden = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Alter,
                 exp.Create, exp.TruncateTable, exp.Command, exp.Merge)
    if any(tree.find(kind) for kind in forbidden):
        raise UnsafeQueryError("The query contains a prohibited operation.")
    return tree.sql(dialect=dialect)
