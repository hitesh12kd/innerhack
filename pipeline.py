"""Run the benchmark and write results.json."""
import json
import os
import random
import shutil
from ai_evaluator import ask_ai
from image_generator import generate_task
from verifier import verify

NUM_TESTS = 20
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
SEED = int(os.getenv("BENCHMARK_SEED", "42"))

def main():
    random.seed(SEED)
    results = []
    for i in range(NUM_TESTS):
        task = generate_task(i)
        answer = ask_ai(task["image_path"], task["question"])
        correct = verify(answer, task["ground_truth"], task["task_type"])
        image_path = os.path.relpath(task["image_path"], ROOT_DIR)
        results.append({"test_id": i+1, "seed": SEED, "image_path": image_path, "task_type": task["task_type"], "question": task["question"], "ground_truth": task["ground_truth"], "metadata": task.get("metadata", {}), "ai_answer": answer, "correct": correct})
        print(f"[{i+1:02d}/{NUM_TESTS}] {task['task_type']}: truth={task['ground_truth']} | AI={answer[:30]} | {'CORRECT' if correct else 'WRONG'}")
    path = os.path.join(ROOT_DIR, "results.json")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
    os.makedirs(PUBLIC_DIR, exist_ok=True)
    shutil.copy2(path, os.path.join(PUBLIC_DIR, "results.json"))
    shutil.copytree(os.path.join(ROOT_DIR, "charts"), os.path.join(PUBLIC_DIR, "charts"), dirs_exist_ok=True)
    print("\nAccuracy by task type")
    for task_type in ("bar_chart", "pie_chart", "shape_count", "text_reading"):
        group = [item for item in results if item["task_type"] == task_type]
        count = sum(item["correct"] for item in group)
        print(f"{task_type:12} {count}/{len(group)} ({100*count/len(group) if group else 0:.1f}%)")
    count = sum(item["correct"] for item in results)
    print(f"{'Overall':12} {count}/{len(results)} ({100*count/len(results) if results else 0:.1f}%)")
    print(f"\nSaved results to {path}")
    print(f"Updated Vercel dashboard assets in {PUBLIC_DIR}")

if __name__ == "__main__":
    main()
