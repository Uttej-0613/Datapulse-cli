from deployment.demo_data import PRESETS, prepare, query

def test_public_preset_queries(tmp_path):
    db = tmp_path / "demo.db"
    profile = prepare(db)
    assert profile["rows"] == 4
    for name in PRESETS:
        result = query(name, db)
        assert result["row_count"] > 0
    assert query("Find invalid salaries", db)["row_count"] == 2
