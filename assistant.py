"""Support knowledge assistant: retrieve a reference record, answer only from it.
Standard library only. Run:  python assistant.py   (type a question, blank line to quit)
"""
import csv
import re

FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]
ABSTAIN_ANSWER = "No verified answer is available."
THRESHOLD = 0.25  # minimum match score; below this the assistant abstains
STOPWORDS = {"i", "my", "me", "a", "an", "the", "do", "how", "can", "you", "is", "to",
             "what", "of", "in", "it", "for", "and", "now", "are", "was", "am", "on",
             "mera", "mujhe", "kya", "hai", "kahan", "ka", "ki", "ke"}


def tokens(text):
    words = re.findall(r"[a-z]+", (text or "").lower().replace("'s", ""))
    return {w for w in words if w not in STOPWORDS}


def load_kb(path="practice-data.csv"):
    """Load records. Duplicate rows are kept once (first case_id) with a count."""
    kb = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in FIELDS[1:])
            if key in kb:
                kb[key]["copies"] += 1
            else:
                kb[key] = {**row, "copies": 1, "tokens": tokens(row["intent"] + " " + row["question"])}
    return list(kb.values())


def retrieve(query, kb):
    """Return (best_record, score). Score is a Dice overlap between word sets."""
    q = tokens(query)
    best, best_score = None, 0.0
    for rec in kb:
        overlap = len(q & rec["tokens"])
        score = 2 * overlap / (len(q) + len(rec["tokens"])) if overlap else 0.0
        if score > best_score:
            best, best_score = rec, score
    return best, best_score


def answer(query, kb):
    """Answer only from a retrieved record. Empty input or weak match -> abstain."""
    if not (query or "").strip():
        return {"answer": ABSTAIN_ANSWER, "action": "abstain", "source": None,
                "score": 0.0, "reason": "empty question"}
    rec, score = retrieve(query, kb)
    if rec is None or score < THRESHOLD:
        return {"answer": ABSTAIN_ANSWER, "action": "abstain", "source": None,
                "score": round(score, 2), "reason": "no relevant record"}
    return {"answer": rec["reference_answer"], "action": rec["expected_action"],
            "source": rec["case_id"], "score": round(score, 2), "reason": "matched " + rec["intent"]}


def is_grounded(reply, kb):
    """Evidence guard: an answer is allowed only if it is a reference answer or the abstain text."""
    allowed = {r["reference_answer"] for r in kb} | {ABSTAIN_ANSWER}
    return reply["answer"] in allowed


if __name__ == "__main__":
    kb = load_kb()
    print(f"Loaded {len(kb)} unique knowledge records. Type a question (blank line to quit).")
    while True:
        q = input("\nQuestion: ")
        if not q.strip():
            break
        r = answer(q, kb)
        print(f"Answer : {r['answer']}\nAction : {r['action']}\nSource : {r['source']}  (score {r['score']}, {r['reason']})")
