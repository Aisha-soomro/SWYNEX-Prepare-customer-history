"""Runs the validation cases and records observed results."""
import csv, contextlib, io, os, tempfile
import prepare as p

results = []
def record(tid, case, expected, observed, ok):
    results.append(dict(test_id=tid, test_case=case, expected=expected, observed=observed,
                        pass_fail="PASS" if ok else "FAIL", evidence=f"test-log.txt [{tid}]"))

rows = p.load("practice-data.csv")
errs = p.validate(rows)
with contextlib.redirect_stdout(io.StringIO()):
    p.main()
with open("clean-data.csv") as f: n = len(list(csv.DictReader(f)))
record("T01", "Normal input", "160 rows accepted and written; 0 errors", f"{n} rows written; {len(errs)} errors", n == 160 and not errs)

bad = [dict(rows[0], monthly_charge="")]
e = p.validate(bad)
with tempfile.TemporaryDirectory() as d:
    empty = os.path.join(d, "empty.csv"); open(empty, "w").close()
    try:
        p.load(empty); msg = "accepted"
    except ValueError as x:
        msg = f"rejected: {x}"
record("T02", "Missing or empty input (synthetic)", "Blank value reported, not filled; empty file rejected",
       f"{e}; empty file {msg}", e == ["line 2: missing monthly_charge"] and bad[0]["monthly_charge"] == "" and msg.startswith("rejected"))

e = p.validate([dict(rows[0], contract="Weekly", tickets="-1", churn="2")])
record("T03", "Constraint violation (synthetic)", "3 errors: tickets, contract, churn", f"{len(e)} errors: {e}", len(e) == 3)

train, test = p.split(rows)
overlap = {r["customer_id"] for r in train} & {r["customer_id"] for r in test}
record("T04", "Split leakage check", "No customer_id in both splits; 120 train + 40 test",
       f"overlap={len(overlap)}; train={len(train)}; test={len(test)}", not overlap and (len(train), len(test)) == (120, 40))

cats = p.fit_categories([r for r in train if r["contract"] != "Annual"])
enc = p.encode([dict(rows[0], contract="Annual")], cats, "test")[0]
record("T05", "Encoder fitted on train only (synthetic)", "A category absent from train creates no new column",
       f"categories={cats}; columns={[k for k in enc if k.startswith('contract_')]}", "contract_Annual" not in enc)

with open("validation-results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=results[0].keys()); w.writeheader(); w.writerows(results)
for r in results:
    print(f"[{r['test_id']}] {r['pass_fail']} | {r['test_case']}\n  expected: {r['expected']}\n  observed: {r['observed']}")
