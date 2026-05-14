"""Eval runner: runs each question through run_agent and writes a JSONL results file."""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from agent import run_agent

QUESTIONS_FILE = Path(__file__).parent / "questions.json"
RESULTS_DIR = Path(__file__).parent / "results"


def run_eval(question_ids: list[str] = None, max_steps: int = 10):
    questions = json.loads(QUESTIONS_FILE.read_text())
    if question_ids:
        questions = [q for q in questions if q["id"] in question_ids]

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    results_file = RESULTS_DIR / f"eval_{timestamp}.jsonl"
    RESULTS_DIR.mkdir(exist_ok=True)

    print(f"Running {len(questions)} question(s), max_steps={max_steps} → {results_file}")

    with results_file.open("w") as out:
        for i, q in enumerate(questions):
            if i > 0:
                time.sleep(10)
            print(f"  [{q['id']}] {q['question'][:60]}...", flush=True)
            t0 = time.monotonic()
            result = run_agent(q["question"], max_steps=max_steps)
            elapsed = round(time.monotonic() - t0, 2)

            answer = result.get("answer", {})
            record = {
                "id": q["id"],
                "question": q["question"],
                "tags": q.get("tags", []),
                "status": result["status"],
                "steps": result.get("steps"),
                "confidence": answer.get("confidence"),
                "summary": answer.get("summary"),
                "trials": answer.get("trials", []),
                "papers": answer.get("papers", []),
                "caveats": answer.get("caveats"),
                "elapsed_s": elapsed,
            }
            out.write(json.dumps(record) + "\n")
            print(f"         status={record['status']}  confidence={record['confidence']}  {elapsed}s")

    print(f"\nDone. Results written to {results_file}")
    return results_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run clinical triage agent eval.")
    parser.add_argument("ids", nargs="*", metavar="ID", help="Question IDs to run (default: all)")
    parser.add_argument("--max-steps", type=int, default=10, help="Max agent steps per question (default: 10)")
    args = parser.parse_args()
    run_eval(question_ids=args.ids or None, max_steps=args.max_steps)
