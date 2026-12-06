import sqlite3
from contextlib import closing

import pandas as pd

from banks_etl import config
from banks_etl.load import load_to_csv, load_to_db, run_queries, run_query


def test_load_to_csv_without_index(banks_df, tmp_path):
    path = tmp_path / "out" / "banks.csv"  # folder does not exist yet
    load_to_csv(banks_df, path)

    assert path.read_text().splitlines()[0] == "Name,MC_USD_Billion"
    pd.testing.assert_frame_equal(pd.read_csv(path), banks_df)


def test_load_to_db_replaces_table_on_rerun(banks_df, tmp_path):
    with closing(sqlite3.connect(tmp_path / "test.db")) as conn:
        load_to_db(banks_df, conn, "Largest_banks")
        load_to_db(banks_df, conn, "Largest_banks")  # second run must not duplicate rows

        result = run_query("SELECT COUNT(*) AS n FROM Largest_banks", conn)
    assert result.loc[0, "n"] == 2


def test_project_sql_queries_run(banks_df, tmp_path, capsys):
    df = banks_df.assign(MC_GBP_Billion=[346.34, 185.22])
    with closing(sqlite3.connect(tmp_path / "test.db")) as conn:
        load_to_db(df, conn, config.TABLE_NAME)
        run_queries(config.SQL_DIR, conn)

    output = capsys.readouterr().out
    for sql_file in sorted(config.SQL_DIR.glob("*.sql")):
        assert f"[{sql_file.name}]" in output
    assert "265.78" in output  # average GBP of the two sample banks
