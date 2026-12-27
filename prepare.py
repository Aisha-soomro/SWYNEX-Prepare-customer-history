"""Task 01: validate, split (grouped by customer_id), then encode contract. Standard library only."""
import csv, random, sys
from collections import Counter

FIELDS = ["customer_id", "tenure_months", "monthly_charge", "tickets", "contract", "churn"]
NUMERIC = ["tenure_months", "monthly_charge", "tickets"]
CONTRACTS = {"Monthly", "Quarterly", "Annual"}
SEED, TEST_GROUPS = 42, 2

def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Empty file or wrong header: {reader.fieldnames}")
        rows = list(reader)
    if not rows:
        raise ValueError("No data rows")
    return rows

def missing_counts(rows):
    return {f: sum(not (r[f] or "").strip() for r in rows) for f in FIELDS}

def validate(rows):
    """Return a list of problems. Nothing is filled in or altered."""
    errors = []
    for line, r in enumerate(rows, start=2):
        if None in r:
            errors.append(f"line {line}: too many columns")
        for f in FIELDS:
            v = (r[f] or "").strip()
            if not v:
                errors.append(f"line {line}: missing {f}")
            elif f in NUMERIC and not (v.isascii() and v.isdigit()):
                errors.append(f"line {line}: {f} must be a non-negative integer, got {v!r}")
            elif f == "contract" and v not in CONTRACTS:
                errors.append(f"line {line}: unknown contract {v!r}")
            elif f == "churn" and v not in {"0", "1"}:
                errors.append(f"line {line}: churn must be 0 or 1, got {v!r}")
    return errors

def split(rows):
    ids = sorted({r["customer_id"] for r in rows})
    if len(ids) <= TEST_GROUPS:
        raise ValueError("Not enough customers to split")
    random.Random(SEED).shuffle(ids)
    test_ids = set(ids[:TEST_GROUPS])
    return ([r for r in rows if r["customer_id"] not in test_ids],
            [r for r in rows if r["customer_id"] in test_ids])

def fit_categories(train):
    return sorted({r["contract"] for r in train})

def encode(rows, categories, split_name):
    out = []
    for r in rows:
        row = {"customer_id": r["customer_id"], "split": split_name}
        row.update({f: r[f] for f in NUMERIC})
        row.update({f"contract_{c}": int(r["contract"] == c) for c in categories})
        row["churn"] = r["churn"]
        out.append(row)
    return out

def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)

def main(path="practice-data.csv"):
    rows = load(path)
    print("Rows:", len(rows), "| Unique customer_id:", len({r['customer_id'] for r in rows}))
    print("Missing values:", missing_counts(rows))
    print("Exact duplicate rows:", len(rows) - len({tuple(r.values()) for r in rows}))
    errors = validate(rows)
    if errors:
        sys.exit("Validation failed:\n" + "\n".join(errors))
    train, test = split(rows)
    cats = fit_categories(train)   # learned from training rows only
    tr, te = encode(train, cats, "train"), encode(test, cats, "test")
    write("clean-data.csv", tr + te); write("train.csv", tr); write("test.csv", te)
    for name, part in (("train", train), ("test", test)):
        churn = sum(int(r["churn"]) for r in part)
        print(f"{name}: rows={len(part)} ids={sorted({r['customer_id'] for r in part})} "
              f"churn={churn} ({churn/len(part):.1%}) contracts={dict(Counter(r['contract'] for r in part))}")
    print("Encoder categories (from train):", cats)

if __name__ == "__main__":
    main(*sys.argv[1:])
