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
total = len(results)
correct = sum(bool(item.get("correct")) for item in results)
cols = st.columns(3)
cols[0].metric("Total Tests", total)
cols[1].metric("Correct", correct)
cols[2].metric("Overall Accuracy", f"{100*correct/total if total else 0:.1f}%")
st.divider()
st.subheader("Accuracy by Task Type")
types = ("bar_chart", "pie_chart", "shape_count", "text_reading")
for col, task_type in zip(st.columns(4), types):
    group = [x for x in results if x.get("task_type") == task_type]
    count = sum(bool(x.get("correct")) for x in group)
    col.metric(task_type, f"{100*count/len(group) if group else 0:.1f}%", f"{count}/{len(group)} correct")
st.divider()
selection = st.selectbox("Filter tests", ["All", "Correct Only", "Wrong Only", *types])
if selection == "Correct Only":
    filtered = [x for x in results if x.get("correct")]
elif selection == "Wrong Only":
    filtered = [x for x in results if not x.get("correct")]
elif selection == "All":
    filtered = results
else:
    filtered = [x for x in results if x.get("task_type") == selection]
for item in filtered:
    icon = "CORRECT" if item.get("correct") else "WRONG"
    with st.expander(f"Test {item.get('test_id', '?')} | {item.get('task_type', 'unknown')} | {icon}"):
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
            metadata = item.get("metadata")
            if metadata:
                st.markdown("**Ground truth source metadata**")
                st.json(metadata)
            st.success("Correct") if item.get("correct") else st.error("Incorrect")
