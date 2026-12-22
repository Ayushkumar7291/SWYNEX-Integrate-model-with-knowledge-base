# Integrate model with knowledge base (SWYNEX AI Internship, Task 2)

A small **simulated** support assistant. It retrieves the most relevant reference record from a knowledge base and answers **only from that record's `reference_answer`**. If nothing relevant is found, it abstains. All data is synthetic and fictional.

## Tools
Python 3.8+ (standard library only) and CSV files. No API keys, no internet.
"Model" here means a local retrieval model (word-overlap matching). It is not an LLM.

## Run
    python assistant.py      # ask questions; blank line to quit
    python run_tests.py      # runs 5 validation tests, writes validation-results.csv

## Workflow
`practice-data.csv` (original, unchanged) → `assistant.py` (retrieve, answer from evidence) → `run_tests.py` → `validation-results.csv` + `validation-log.txt`

`baseline_intent_matrix.csv` is the Task 1 output the work starts from. The three intents and actions come from it.

## How it works
1. Load `practice-data.csv`. Duplicate rows are kept once (24 rows = 3 unique records).
2. Each record is indexed by the words in its `intent` and `question`.
3. A question is scored against each record (Dice word overlap, common words ignored).
4. Score >= 0.25: return that record's `reference_answer`, its `expected_action` and its `case_id` as source.
5. Otherwise, or if the question is empty: abstain with "No verified answer is available."
6. `is_grounded()` checks every reply is a reference answer or the abstain text.

## Validation (see `validation-results.csv`)
T01 normal question, T02 empty input, T03 out-of-scope question (breaks "answer only from evidence"), T04 sensitive request, T05 reworded question. Expected vs observed and evidence are recorded for each.

## Assumptions and decisions
- The knowledge base is only the supplied practice data; nothing external is added.
- Threshold 0.25 was chosen by hand on these examples.
- Missing values are not filled in; empty questions abstain.
- Questions in Hinglish work only if they share words with the records (a few Hinglish stop words are ignored).

## Limitations
- Only 3 unique knowledge records, so the assistant covers 3 topics.
- Matching is by shared words, not meaning. Paraphrases with no shared words will abstain.
- Threshold is untuned; tests are few and hand-written.
- No LLM is used, so answers are fixed text, not generated.
