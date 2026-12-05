"""Streamlit dashboard for benchmark results."""
import json
import os
import streamlit as st

st.set_page_config(page_title="AI Visual Benchmark", layout="wide")
st.title("AI Visual Benchmark")
ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(ROOT, "results.json")

def load_results():
    if not os.path.exists(RESULTS_PATH):
        return None, "results.json was not found. Run `python pipeline.py` first."
    try:
        with open(RESULTS_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
        return (data, None) if isinstance(data, list) else (None, "results.json must contain a list of test results.")
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"Could not read results.json: {exc}"

results, error = load_results()
if error:
    st.error(error)
    st.stop()
evaluated = [item for item in results if item.get("evaluation_status", "evaluated") == "evaluated"]
errors = [item for item in results if item.get("evaluation_status") == "error"]
total = len(evaluated)
correct = sum(bool(item.get("correct")) for item in evaluated)
models = sorted({item.get("model") for item in results if item.get("model")})
types = sorted({item.get("task_type", "unknown") for item in results})
cols = st.columns(3)
cols[0].metric("Evaluated Responses", total, f"{len(errors)} API errors" if errors else None)
cols[1].metric("Correct", correct)
cols[2].metric("Overall Accuracy", f"{100*correct/total if total else 0:.1f}%")
if models:
    st.subheader("Model comparison")
    comparison = []
    for model in models:
        group = [item for item in evaluated if item.get("model") == model]
        score = sum(bool(item.get("correct")) for item in group)
        comparison.append({"Model": model, "Correct": f"{score}/{len(group)}", "Accuracy": f"{100*score/len(group) if group else 0:.1f}%"})
    st.dataframe(comparison, use_container_width=True, hide_index=True)
st.divider()
st.subheader("Accuracy by Task Type")
for col, task_type in zip(st.columns(min(6, len(types))), types):
    group = [x for x in evaluated if x.get("task_type") == task_type]
    count = sum(bool(x.get("correct")) for x in group)
    col.metric(task_type, f"{100*count/len(group) if group else 0:.1f}%", f"{count}/{len(group)} correct")
st.divider()
filters = st.columns(2)
selection = filters[0].selectbox("Filter task family", ["All", *types])
model_selection = filters[1].selectbox("Filter model", ["All", *models])
correctness = st.selectbox("Filter result", ["All", "Correct Only", "Wrong Only"])
filtered = [x for x in results if (selection == "All" or x.get("task_type") == selection)
            and (model_selection == "All" or x.get("model") == model_selection)
            and x.get("evaluation_status", "evaluated") == "evaluated"
            and (correctness == "All" or bool(x.get("correct")) == (correctness == "Correct Only"))]
for item in filtered:
    icon = "CORRECT" if item.get("correct") else "WRONG"
    with st.expander(f"{item.get('model', 'Model')} | Test {item.get('test_id', '?')} | {item.get('task_type', 'unknown')} | {icon}"):
        left, right = st.columns(2)
        image_path = item.get("image_path", "")
        if not os.path.isabs(image_path):
            image_path = os.path.join(ROOT, image_path)
        with left:
            if os.path.isfile(image_path):
                st.image(image_path, use_container_width=True)
            else:
                st.warning(f"Image file not found: {item.get('image_path', '')}")
        with right:
            st.markdown(f"**Question:** {item.get('question', '')}")
            st.markdown(f"**Ground Truth:** {item.get('ground_truth', '')}")
            st.markdown(f"**AI Answer:** {item.get('ai_answer', '')}")
            st.markdown(f"**Model:** {item.get('model', 'unknown')}")
            metadata = item.get("metadata")
            if metadata:
                st.markdown("**Ground truth source metadata**")
                st.json(metadata)
            st.success("Correct") if item.get("correct") else st.error("Incorrect")
