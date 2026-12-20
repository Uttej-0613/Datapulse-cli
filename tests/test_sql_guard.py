import sqlite3
import pytest
from datapulse.sql_guard import validate_select, execute_readonly, UnsafeQuery


def test_select_is_allowed_and_limited():
    assert "LIMIT" in validate_select("SELECT 1").upper()


@pytest.mark.parametrize("sql", [
    "DROP TABLE users", "DELETE FROM users", "SELECT 1; SELECT 2",
    "PRAGMA table_info(users)", "ATTACH DATABASE 'x' AS x",
    "SELECT readfile('secret.txt')", "SELECT load_extension('evil')",
])
def test_unsafe_sql_is_rejected(sql):
    with pytest.raises(UnsafeQuery):
        validate_select(sql)


def test_readonly_query_executes(tmp_path):
    db = tmp_path / "test.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE people(name TEXT, age INTEGER)")
    con.execute("INSERT INTO people VALUES('Ada', 36)")
    con.commit()
    con.close()
    result = execute_readonly("SELECT name, age FROM people", db)
    assert result["rows"] == [{"name": "Ada", "age": 36}]


def test_query_results_are_capped(tmp_path, monkeypatch):
    import datapulse.sql_guard as guard
    monkeypatch.setattr(guard, "MAX_ROWS", 2)
    db = tmp_path / "many.db"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE values_table(value INTEGER)")
    con.executemany("INSERT INTO values_table VALUES(?)", [(1,), (2,), (3,)])
    con.commit()
    con.close()
    result = guard.execute_readonly("SELECT value FROM values_table ORDER BY value", db)
    assert result["row_count"] == 2
    assert result["truncated"] is True


def test_cte_and_union_are_allowed():
    assert "WITH" in validate_select("WITH nums AS (SELECT 1 AS n) SELECT n FROM nums").upper()
    assert "UNION" in validate_select("SELECT 1 UNION SELECT 2").upper()


def test_engine_authorizer_blocks_write_without_parser(tmp_path):
    from datapulse.sql_guard import _authorize_sql
    connection = sqlite3.connect(tmp_path / "authorizer.db")
    try:
        connection.execute("CREATE TABLE example(x)")
        connection.set_authorizer(_authorize_sql)
        assert connection.execute("SELECT count(*) FROM example").fetchone() == (0,)
        with pytest.raises(sqlite3.DatabaseError):
            connection.execute("INSERT INTO example VALUES(1)")
        with pytest.raises(sqlite3.DatabaseError):
            connection.execute("PRAGMA query_only=OFF")
    finally:
        connection.close()
