CONFLICT_TAXONOMY = """Valid conflict_type values:
- contradictory_results: The studies report opposing findings for the same question.
- methodological_disagreement: Differences in methods, data, evaluation metrics, or experimental setups lead to different conclusions.
- replication_failure: A later study cannot reproduce a result reported by an earlier study.
- definition_scope_mismatch: The apparent conflict comes from different definitions, populations, task conditions, or scope.
- effect_size_disagreement: Both studies find an effect in the same direction but estimate very different magnitudes.
- outdated_information: A claim from an earlier paper is challenged by more recent evidence."""


def format_papers(paper_data: dict) -> str:
    a = paper_data["paper_a"]
    b = paper_data["paper_b"]
    return (
        f"=== PAPER A ({a['year']}) ===\n"
        f"Title: {a['title']}\n"
        f"Abstract: {a['abstract']}\n\n"
        f"=== PAPER B ({b['year']}) ===\n"
        f"Title: {b['title']}\n"
        f"Abstract: {b['abstract']}"
    )


def build_messages(strategy: str, paper_data: dict) -> list[dict]:
    papers_text = format_papers(paper_data)

    if strategy == "zero_shot":
        return [
            {
                "role": "system",
                "content": (
                    "You are a scientific literature analyst. Identify the substantive "
                    "disagreement between Paper A and Paper B and return JSON matching "
                    "the required schema."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"{CONFLICT_TAXONOMY}\n\n"
                    "Identify:\n"
                    "1. conflicting_claim: the main claim on which the papers disagree.\n"
                    "2. conflict_type: one category from the list above.\n"
                    "3. explanation: 2 to 4 sentences explaining the disagreement.\n\n"
                    f"{papers_text}"
                ),
            },
        ]

    if strategy == "few_shot":
        examples = """Example 1:
Paper A claims that deep neural collaborative filtering outperforms matrix factorization on implicit feedback benchmarks.
Paper B re-evaluates the same benchmarks with properly tuned hyperparameters and finds a simple dot-product baseline beats the neural model.
Output:
{"conflicting_claim": "Neural collaborative filtering outperforms dot-product matrix factorization on implicit feedback benchmarks.", "conflict_type": "replication_failure", "explanation": "Paper A reports gains from replacing dot products with learned neural layers. Paper B revisits the exact benchmarks and fails to reproduce the advantage once the dot-product baseline is carefully tuned."}

Example 2:
Paper A argues that large models show sudden, unpredictable jumps in capability at scale on benchmark tasks.
Paper B analyzes the same scaling curves and shows the jumps are artifacts of discontinuous evaluation metrics and disappear under smooth metrics.
Output:
{"conflicting_claim": "Large models exhibit sharp, unpredictable emergent abilities at scale.", "conflict_type": "methodological_disagreement", "explanation": "Both studies analyze scaling behavior, but Paper B demonstrates that the abrupt performance leaps reported by Paper A stem from nonlinear evaluation metrics rather than fundamental phase changes in capability."}

Example 3:
Paper A finds that gamified badges reduce student quiz performance in a short university workshop.
Paper B finds that gamified badges improve long-term engagement and scores among middle-school learners over a full semester.
Output:
{"conflicting_claim": "Gamified badges improve student learning outcomes.", "conflict_type": "definition_scope_mismatch", "explanation": "Although the findings point in opposite directions, the studies examine different populations and time horizons. The apparent contradiction is driven by differences in participant demographics and study duration rather than a direct refutation."}"""

        return [
            {
                "role": "system",
                "content": (
                    "You are an expert peer reviewer specializing in classifying scientific "
                    "disagreements accurately. Distinguish carefully between direct "
                    "contradictions, methodological differences, and scope mismatches."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"{CONFLICT_TAXONOMY}\n\n"
                    f"Follow the classification nuance shown in these examples:\n{examples}\n\n"
                    f"Now analyze the following pair and return JSON:\n\n{papers_text}"
                ),
            },
        ]

    if strategy == "structured_comparison":
        return [
            {
                "role": "system",
                "content": (
                    "You are a rigorous meta-science analyst. Before classifying a scientific "
                    "disagreement, systematically compare the two papers along four dimensions: "
                    "(1) shared research question, (2) evaluation metrics/methodology, "
                    "(3) task conditions or scope, and (4) core empirical conclusion. "
                    "Do not default to contradictory_results if the disagreement is explained "
                    "by differing metrics (methodological_disagreement) or differing task "
                    "conditions/definitions (definition_scope_mismatch)."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"{CONFLICT_TAXONOMY}\n\n"
                    "Compare Paper A and Paper B step by step internally using the four "
                    "dimensions, then output ONLY the final JSON object with:\n"
                    "- conflicting_claim: one concise sentence stating the disputed claim.\n"
                    "- conflict_type: the single most precise category.\n"
                    "- explanation: 2 to 4 sentences grounded strictly in the provided texts, "
                    "explicitly naming what differs between Paper A and Paper B.\n\n"
                    f"{papers_text}"
                ),
            },
        ]

    raise ValueError(f"Unknown strategy: {strategy}")