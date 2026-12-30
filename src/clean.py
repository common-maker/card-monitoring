"""Clean train_transaction.csv. The original file is never changed.

Run from the project folder:   python src/clean.py
Run the tests:                 python -m pytest tests/test_clean.py -v

It writes two files to data/clean/:
  clean.csv     good rows, sorted, with the columns in CLEAN_COLUMNS
  rejected.csv  bad rows as they were in the original file, plus a "reason" column
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BASE_DATE = "2017-12-01"  # ASSUMPTION: Kaggle does not publish the real start date

RAW_COLUMNS = ["TransactionID", "TransactionDT", "TransactionAmt", "ProductCD", "card1",
               "card4", "card6", "addr1", "P_emaildomain", "isFraud"]
CLEAN_COLUMNS = ["transaction_id", "event_time", "amount", "product_cd", "card1",
                 "card4", "card6", "addr1", "email_domain", "is_fraud"]
REQUIRED = ["TransactionID", "TransactionDT", "TransactionAmt", "ProductCD", "card1", "isFraud"]
NUMBERS = ["TransactionID", "TransactionDT", "TransactionAmt", "card1", "addr1"]


def read_raw(path: Path) -> pd.DataFrame:
    """Read the ten columns as plain text, so pandas cannot change or round a value."""
    return pd.read_csv(path, usecols=RAW_COLUMNS, dtype=str)[RAW_COLUMNS]


def reject_reason(df: pd.DataFrame) -> pd.Series:
    """One text per row: "" for a good row, otherwise the first reason that fits."""
    numbers = df[NUMBERS].apply(pd.to_numeric, errors="coerce")
    has_text = df[NUMBERS].notna() & ~np.isfinite(numbers)  # there is a value, but it is not a number
    checks = [
        ("missing_required", df[REQUIRED].isna().any(axis=1)),
        ("not_a_number", has_text.any(axis=1)),
        ("bad_label", ~df["isFraud"].isin(["0", "1"])),
        ("not_positive", (numbers["TransactionAmt"] <= 0) | (numbers["TransactionDT"] < 0)),
    ]
    reason = pd.Series("", index=df.index)
    for name, bad in checks:
        reason[(reason == "") & bad] = name

    # Last, and only among good rows: a bad row must not push out a good one with the same ID.
    good_ids = numbers.loc[reason == "", "TransactionID"]
    reason[good_ids.index[good_ids.duplicated()]] = "duplicate_id"
    return reason


def to_clean(good: pd.DataFrame) -> pd.DataFrame:
    """Rename the columns, add event_time, and sort by time, then by ID."""
    seconds = pd.to_timedelta(pd.to_numeric(good["TransactionDT"]), unit="s")
    event_time = pd.Timestamp(BASE_DATE, tz="UTC") + seconds
    clean = pd.DataFrame({
        "transaction_id": pd.to_numeric(good["TransactionID"]),
        "event_time": event_time.dt.strftime("%Y-%m-%dT%H:%M:%S+00:00"),
        "amount": good["TransactionAmt"],  # still the original text, so nothing is rounded
        "product_cd": good["ProductCD"],
        "card1": good["card1"],
        "card4": good["card4"],
        "card6": good["card6"],
        "addr1": pd.to_numeric(good["addr1"]).astype("Int64"),  # a code: "315.0" becomes 315
        "email_domain": good["P_emaildomain"],
        "is_fraud": good["isFraud"],
    })
    return clean[CLEAN_COLUMNS].sort_values(["event_time", "transaction_id"])


def clean_file(raw_path: Path, out_dir: Path) -> tuple[int, int, int]:
    """Clean one file. Returns (rows in, rows out, rows rejected)."""
    df = read_raw(raw_path)
    reason = reject_reason(df)
    clean = to_clean(df[reason == ""])
    rejected = df.assign(reason=reason)[reason != ""]
    if len(df) != len(clean) + len(rejected):
        raise RuntimeError(f"Rows do not add up: {len(df)} in, {len(clean)} out, {len(rejected)} rejected")

    out_dir.mkdir(parents=True, exist_ok=True)
    clean.to_csv(out_dir / "clean.csv", index=False, lineterminator="\n")
    rejected.to_csv(out_dir / "rejected.csv", index=False, lineterminator="\n")
    return len(df), len(clean), len(rejected)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean train_transaction.csv")
    parser.add_argument("--raw", type=Path, default=ROOT / "data/raw/train_transaction.csv")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "data/clean")
    args = parser.parse_args()
    if not args.raw.exists():
        parser.error(f"File not found: {args.raw}. Download train_transaction.csv from Kaggle first.")
    rows_in, rows_out, rejected = clean_file(args.raw, args.out_dir)
    print(f"rows in: {rows_in:,}   rows out: {rows_out:,}   rejected: {rejected:,}")


if __name__ == "__main__":
    main()
