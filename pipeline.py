"""Run the benchmark and write results.json."""
import json
import os
import random
import shutil
from datetime import datetime, timezone
from uuid import uuid4
from ai_evaluator import MODEL_NAMES, ask_ai
import image_generator
from image_generator import generate_task
from verifier import verify

NUM_TESTS = int(os.getenv("BENCHMARK_TASKS", "30"))
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
SEED = int(os.getenv("BENCHMARK_SEED", "42"))

def main():
    if not 1 <= NUM_TESTS <= 600:
        raise ValueError("BENCHMARK_TASKS must be between 1 and 600")
    if not MODEL_NAMES:
        raise ValueError("Set at least one model in GEMINI_MODELS or GEMINI_MODEL")
    random.seed(SEED)
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid4().hex[:8]}"
    image_generator.set_output_dir(os.path.join(ROOT_DIR, "charts", "runs", run_id))
    tasks = [generate_task(i) for i in range(NUM_TESTS)]
    results = []
    for model in MODEL_NAMES:
        print(f"\nEvaluating {model} ({NUM_TESTS} shared tasks)", flush=True)
        for i, task in enumerate(tasks):
            answer = ask_ai(task["image_path"], task["question"], model=model)
            correct = verify(answer, task["ground_truth"], task["task_type"])
            image_path = os.path.relpath(task["image_path"], ROOT_DIR)
            status = "error" if answer.startswith("ERROR:") else "evaluated"
            results.append({"test_id": i+1, "seed": SEED, "model": model, "image_path": image_path, "task_type": task["task_type"], "question": task["question"], "ground_truth": task["ground_truth"], "metadata": task.get("metadata", {}), "ai_answer": answer, "correct": correct, "evaluation_status": status})
            print(f"[{i+1:02d}/{NUM_TESTS}] {task['task_type']}: truth={task['ground_truth']} | AI={answer[:30]} | {'CORRECT' if correct else 'WRONG'}", flush=True)
    evaluated = [item for item in results if item["evaluation_status"] == "evaluated"]
    if not evaluated:
        print("\nNo model responses were evaluated successfully; previous benchmark results were left untouched.", flush=True)
        return 2
    path = os.path.join(ROOT_DIR, "results.json")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
    os.makedirs(PUBLIC_DIR, exist_ok=True)
    shutil.copy2(path, os.path.join(PUBLIC_DIR, "results.json"))
    shutil.copytree(os.path.join(ROOT_DIR, "charts"), os.path.join(PUBLIC_DIR, "charts"), dirs_exist_ok=True)
    print("\nAccuracy by model and task type")
    for model in MODEL_NAMES:
        group = [item for item in results if item["model"] == model and item["evaluation_status"] == "evaluated"]
        count = sum(item["correct"] for item in group)
        errors = sum(item["model"] == model and item["evaluation_status"] == "error" for item in results)
        print(f"\n{model}: {count}/{len(group)} evaluated ({100*count/len(group) if group else 0:.1f}%); {errors} API errors")
        for task_type in sorted({item["task_type"] for item in group}):
            family = [item for item in group if item["task_type"] == task_type and item["evaluation_status"] == "evaluated"]
            family_correct = sum(item["correct"] for item in family)
            print(f"  {task_type:18} {family_correct}/{len(family)} ({100*family_correct/len(family) if family else 0:.1f}%)")
    print(f"Saved results to {path}")
    print(f"Updated Vercel dashboard assets in {PUBLIC_DIR}")

if __name__ == "__main__":
    raise SystemExit(main() or 0)
