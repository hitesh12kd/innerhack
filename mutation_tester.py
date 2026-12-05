"""Exercise verifier acceptance and adversarial false-positive cases."""
import json
import os

from verifier import verify


CASES = [
    # Each task has one valid answer, one wrong answer, and one ambiguous answer.
    ("bar_chart", "C", "C", True),
    ("bar_chart", "C", "A", False),
    ("bar_chart", "C", "The answer is A, but C is tallest.", False),
    ("bar_chart", "C", "ERROR: model unavailable for chart C", False),
    ("pie_chart", "D", "The answer is D.", True),
    ("pie_chart", "D", "A", False),
    ("pie_chart", "D", "D is largest, not A.", False),
    ("pie_chart", "D", "ERROR: model unavailable for slice D", False),
    ("spatial_relation", "B", "B", True),
    ("spatial_relation", "B", "D", False),
    ("line_chart", "C to D", "C to D", True),
    ("line_chart", "C to D", "The answer is C to D, not B to C.", False),
    ("line_chart", "C to D", "ERROR: chart could not be read", False),
    ("shape_count", "5", "There are 5 circles.", True),
    ("shape_count", "5", "15 circles.", False),
    ("shape_count", "5", "I count 5 circles and 2 squares.", False),
    ("shape_count", "5", "ERROR: Could not count 5 circles", False),
    ("text_reading", "VISION", 'The word is "VISION".', True),
    ("text_reading", "VISION", "The word is “VISION”.", True),
    ("text_reading", "VISION", "DATA", False),
    ("text_reading", "VISION", "The word is VISION, with DATA below it.", False),
    ("text_reading", "VISION", "ERROR: OCR failed on VISION", False),
]


def run_mutation_tests():
    results = []
    for index, (task_type, truth, answer, expected) in enumerate(CASES, start=1):
        actual = verify(answer, truth, task_type)
        passed = actual is expected
        results.append({
            "test_id": index,
            "task_type": task_type,
            "answer": answer,
            "ground_truth": truth,
            "expected_correct": expected,
            "verified_correct": actual,
            "passed": passed,
            "mutation_caught": not actual if not expected else None,
        })
        label = "PASS" if passed else "FAIL"
        print(f"Case {index:02d}: {task_type} | {label}")

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mutation_results.json")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    negative = [item for item in results if not item["expected_correct"]]
    caught = sum(not item["verified_correct"] for item in negative)
    positives = [item for item in results if item["expected_correct"]]
    accepted = sum(item["verified_correct"] for item in positives)
    passed = sum(item["passed"] for item in results)
    print(f"False positives rejected: {caught}/{len(negative)}")
    print(f"Valid answer controls accepted: {accepted}/{len(positives)}")
    print(f"Cases passed: {passed}/{len(results)}")
    print(f"Saved verifier results to {path}")
    return passed == len(results)


if __name__ == "__main__":
    raise SystemExit(0 if run_mutation_tests() else 1)
