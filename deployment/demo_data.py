"""Fixed sample data and bounded presets used by the public analytics demo."""
from pathlib import Path
from datapulse.database import ingest_csv
from datapulse.profiling import profile_csv
from datapulse.sql_guard import execute_readonly

SAMPLE = Path(__file__).resolve().parents[1] / "samples" / "sample_data.csv"
PRESETS = {
    "All sample records": "SELECT * FROM employees ORDER BY name",
    "Salary statistics": "SELECT COUNT(*) AS employees, ROUND(AVG(salary), 2) AS average_salary, MIN(salary) AS lowest_salary, MAX(salary) AS highest_salary FROM employees",
    "Find invalid salaries": "SELECT name, salary FROM employees WHERE salary <= 0 ORDER BY salary",
    "Average age": "SELECT ROUND(AVG(age), 2) AS average_age FROM employees",
    "Recent joiners": "SELECT name, join_date FROM employees ORDER BY join_date DESC",
}

def prepare(db_path):
    ingest_csv(SAMPLE, "employees", db_path)
    return profile_csv(str(SAMPLE))

def query(preset, db_path):
    return execute_readonly(PRESETS[preset], db_path)
