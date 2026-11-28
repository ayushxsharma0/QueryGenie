import pytest
from querygenie.sql_validator import validate_read_only_select, UnsafeQueryError

def test_select_allowed():
    assert "SELECT" in validate_read_only_select("SELECT 1").upper()

def test_cte_allowed():
    query = "WITH x AS (SELECT 1 AS n) SELECT n FROM x"
    assert "WITH" in validate_read_only_select(query).upper()

@pytest.mark.parametrize("query", [
    "DELETE FROM customers", "DROP TABLE customers",
    "UPDATE customers SET name='x'", "SELECT 1; SELECT 2",
])
def test_unsafe_sql_rejected(query):
    with pytest.raises(UnsafeQueryError):
        validate_read_only_select(query)
