import json
from pathlib import Path

GOLD_DIR = Path("data/gold")
RESULTS_FILE = Path("outputs/results.json")


def main() -> None:
    golds = {
        json.loads(p.read_text(encoding="utf-8"))["pair_id"]: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(GOLD_DIR.glob("*.json"))
    }
    results = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))

    print("\n=== DETAILED COMPARISON ===\n")
    rows = []
    for item in results:
        pid = item["pair_id"]
        strat = item["strategy"]
        pred = item["prediction"]
        gold = golds[pid]

        type_match = pred["conflict_type"] == gold["conflict_type"]
        print(f"[{pid} | {strat}]")
        print(f"  Gold Type : {gold['conflict_type']}")
        print(f"  Pred Type : {pred['conflict_type']} ({'MATCH' if type_match else 'MISMATCH'})")
        print(f"  Gold Claim: {gold['conflicting_claim']}")
        print(f"  Pred Claim: {pred['conflicting_claim']}")
        print(f"  Gold Expl : {gold['explanation']}")
        print(f"  Pred Expl : {pred['explanation']}\n")

        rows.append(
            f"| {pid} | {strat} | {gold['conflict_type']} | {pred['conflict_type']} "
            f"| {'Yes' if type_match else 'No'} | _TODO_ | _TODO (1-5)_ |"
        )

    print("=== MARKDOWN RESULTS TABLE ===\n")
    print("| Pair | Strategy | Gold Type | Predicted Type | Type Match | Claim Match | Explanation (1-5) |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()