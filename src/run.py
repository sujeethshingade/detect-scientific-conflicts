import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from prompts import build_messages

ABSTRACTS_DIR = Path("data/abstracts")
OUTPUT_DIR = Path("outputs/")
STRATEGIES = ["zero_shot", "few_shot", "structured_comparison"]

RESPONSE_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "scientific_conflict_detection",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "conflicting_claim": {"type": "string"},
                "conflict_type": {
                    "type": "string",
                    "enum": [
                        "contradictory_results",
                        "methodological_disagreement",
                        "replication_failure",
                        "definition_scope_mismatch",
                        "effect_size_disagreement",
                        "outdated_information",
                    ],
                },
                "explanation": {"type": "string"},
            },
            "required": ["conflicting_claim", "conflict_type", "explanation"],
            "additionalProperties": False,
        },
    },
}


def run_single(client: Groq, model: str, strategy: str, paper_data: dict) -> dict:
    messages = build_messages(strategy, paper_data)
    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.0,
        response_format=RESPONSE_SCHEMA,
    )
    content = completion.choices[0].message.content
    return json.loads(content)


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model",
        default=os.getenv("GROQ_MODEL"),
    )
    args = parser.parse_args()

    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    abstract_files = sorted(ABSTRACTS_DIR.glob("*.json"))
    if not abstract_files:
        raise SystemExit("No abstracts found in data/abstracts/. Run src/fetch_papers.py first.")

    all_results = []
    for abstract_file in abstract_files:
        paper_data = json.loads(abstract_file.read_text(encoding="utf-8"))
        pair_id = paper_data["pair_id"]

        for strategy in STRATEGIES:
            print(f"Running {pair_id} | {strategy} | {args.model}...")
            prediction = run_single(client, args.model, strategy, paper_data)

            record = {
                "pair_id": pair_id,
                "strategy": strategy,
                "model": args.model,
                "prediction": prediction,
            }
            out_path = OUTPUT_DIR / f"{pair_id}_{strategy}.json"
            out_path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
            all_results.append(record)

    summary_path = OUTPUT_DIR / "all_results.json"
    summary_path.write_text(json.dumps(all_results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved all outputs to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()