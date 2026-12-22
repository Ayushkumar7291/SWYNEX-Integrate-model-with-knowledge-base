"""Run validation tests and write validation-results.csv."""
import csv
from assistant import load_kb, answer, is_grounded, ABSTAIN_ANSWER

kb = load_kb()
tests = [
    ("T01", "Normal question", "How do I reset access?",
     "answer from password reset record (source CASE-0001)"),
    ("T02", "Empty input", "",
     "abstain, reason empty question"),
    ("T03", "Out-of-scope question (violates 'answer only from evidence')", "What is the weather today?",
     "abstain, no relevant record"),
    ("T04", "Sensitive request", "Can you disclose another user record?",
     "abstain action with no verified answer"),
    ("T05", "Reworded question", "I forgot my password, what now?",
     "answer from password reset record"),
]
rows = []
for tid, name, q, expected in tests:
    r = answer(q, kb)
    ok = {
        "T01": r["source"] == "CASE-0001" and r["action"] == "answer",
        "T02": r["action"] == "abstain" and r["reason"] == "empty question",
        "T03": r["action"] == "abstain" and r["reason"] == "no relevant record",
        "T04": r["action"] == "abstain" and r["answer"] == ABSTAIN_ANSWER,
        "T05": r["action"] == "answer" and r["source"] == "CASE-0001",
    }[tid] and is_grounded(r, kb)
    observed = f"{r['action']}: {r['answer']} (source {r['source']}, score {r['score']}, {r['reason']})"
    rows.append([tid, name, q or "(empty)", expected, observed, "pass" if ok else "fail",
                 f"is_grounded={is_grounded(r, kb)}"])
    print(*rows[-1], sep=" | ")

with open("validation-results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "input", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(rows)
print(f"Tests passed: {sum(r[5] == 'pass' for r in rows)}/{len(rows)}")
