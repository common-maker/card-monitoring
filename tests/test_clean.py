"""Checks for src/clean.py, using a small made-up file (no Kaggle data)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clean import CLEAN_COLUMNS, clean_file  # noqa: E402

HEADER = "TransactionID,TransactionDT,TransactionAmt,ProductCD,card1,card4,card6,addr1,P_emaildomain,isFraud,V1\n"
GOOD = [
    "10,86400,59.950,W,111,visa,debit,315.0,a.com,0,1",
    "9,86400,31.125,C,222,,,,,1,1",             # same second as 10, and optional columns are empty
    "8,90000,20000,H,333,visa,credit,204.0,b.com,0,1",  # very large, but not wrong
]
BAD = {
    "missing_required": "20,90001,5.0,W,,visa,debit,1.0,a.com,0,1",
    "not_a_number": "21,90002,abc,W,111,visa,debit,1.0,a.com,0,1",
    "bad_label": "22,90003,5.0,W,111,visa,debit,1.0,a.com,2,1",
    "not_positive": "23,90004,0,W,111,visa,debit,1.0,a.com,0,1",
    "duplicate_id": "8,90005,7.0,W,111,visa,debit,1.0,a.com,0,1",
}


def run(tmp_path, rows, name="out"):
    raw = tmp_path / "raw.csv"
    raw.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")
    counts = clean_file(raw, tmp_path / name)
    return counts, *(pd.read_csv(tmp_path / name / f, dtype=str) for f in ("clean.csv", "rejected.csv"))


def test_good_rows_are_all_kept(tmp_path):
    counts, clean, rejected = run(tmp_path, GOOD)
    assert counts == (3, 3, 0)
    assert list(clean.columns) == CLEAN_COLUMNS
    assert len(clean) == 3 and len(rejected) == 0


@pytest.mark.parametrize("reason", BAD)
def test_bad_row_is_rejected_with_its_reason(tmp_path, reason):
    counts, clean, rejected = run(tmp_path, [*GOOD, BAD[reason]])
    assert counts == (4, 3, 1)
    assert rejected["reason"].tolist() == [reason]
    assert len(clean) == 3


@pytest.mark.parametrize("row", [
    "x1,90002,5.0,W,111,visa,debit,1.0,a.com,0,1",
    "21,abc,5.0,W,111,visa,debit,1.0,a.com,0,1",
    "21,90002,inf,W,111,visa,debit,1.0,a.com,0,1",
    "21,90002,5.0,W,111,visa,debit,north,a.com,0,1",
])
def test_text_in_any_number_column_is_rejected(tmp_path, row):
    counts, _, rejected = run(tmp_path, [*GOOD, row])
    assert counts == (4, 3, 1)
    assert rejected["reason"].tolist() == ["not_a_number"]


def test_rows_in_equals_rows_out_plus_rejected(tmp_path):
    (rows_in, rows_out, n_rejected), clean, rejected = run(tmp_path, [*GOOD, *BAD.values()])
    assert (rows_in, rows_out, n_rejected) == (8, 3, 5)
    assert (len(clean), len(rejected)) == (3, 5)


def test_a_bad_row_does_not_remove_a_good_one_with_the_same_id(tmp_path):
    _, clean, rejected = run(tmp_path, ["7,90000,abc,W,1,visa,debit,1.0,a.com,0,1", "7,90001,5.0,W,1,visa,debit,1.0,a.com,0,1"])
    assert clean["amount"].tolist() == ["5.0"]
    assert rejected["reason"].tolist() == ["not_a_number"]


def test_sorted_by_time_then_by_id_as_a_number(tmp_path):
    _, clean, _ = run(tmp_path, GOOD)
    assert clean["transaction_id"].tolist() == ["9", "10", "8"]


def test_values(tmp_path):
    _, clean, _ = run(tmp_path, GOOD)
    row = clean.set_index("transaction_id").loc["10"]
    assert pd.Timestamp(row["event_time"]) == pd.Timestamp("2017-12-02T00:00:00+00:00")
    assert row["amount"] == "59.950"  # not rounded, not changed
    assert row["addr1"] == "315"      # a code, not a decimal number


def test_empty_optional_columns_stay_empty(tmp_path):
    _, clean, _ = run(tmp_path, GOOD)
    row = clean.set_index("transaction_id").loc["9"]
    assert row[["card4", "card6", "addr1", "email_domain"]].isna().all()
    text = (tmp_path / "out" / "clean.csv").read_text(encoding="utf-8").lower()
    assert "nan" not in text and "<na>" not in text


def test_two_runs_give_the_same_files_and_do_not_change_the_raw_file(tmp_path):
    rows = [*GOOD, *BAD.values()]
    run(tmp_path, rows, "first")
    before = (tmp_path / "raw.csv").read_bytes()
    clean_file(tmp_path / "raw.csv", tmp_path / "second")
    assert (tmp_path / "raw.csv").read_bytes() == before
    for name in ("clean.csv", "rejected.csv"):
        assert (tmp_path / "first" / name).read_bytes() == (tmp_path / "second" / name).read_bytes()
