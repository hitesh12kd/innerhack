"""Synthetic visual reasoning task generation."""
import os
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
CHARTS_DIR = os.path.join(ROOT_DIR, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

def generate_bar_chart(index):
    labels = ["A", "B", "C", "D", "E"]
    values = random.sample(range(10, 99), 5)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, values, color=["#4472C4", "#ED7D31", "#70AD47", "#FFC000", "#8064A2"])
    ax.bar_label(bars, padding=3)
    ax.set_ylim(0, max(values) + 15)
    ax.set_ylabel("Value")
    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, f"bar_{index}.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return {"image_path": path, "task_type": "bar_chart", "question": "Which bar has the highest value? Reply with ONLY the letter (A, B, C, D, or E).", "ground_truth": labels[values.index(max(values))], "metadata": dict(zip(labels, values))}

def generate_pie_chart(index):
    labels = ["A", "B", "C", "D"]
    values = random.sample(range(5, 55), 4)
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    ax.set_title("Compare the Slices")
    ax.axis("equal")
    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, f"pie_{index}.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return {"image_path": path, "task_type": "pie_chart", "question": "Which slice is the largest? Reply with ONLY the letter (A, B, C, or D).", "ground_truth": labels[values.index(max(values))], "metadata": dict(zip(labels, values))}

def generate_shape_count(index):
    count, centers, radius, attempts = random.randint(2, 7), [], 0.09, 0
    while len(centers) < count and attempts < 10000:
        attempts += 1
        point = (random.uniform(0.13, 0.87), random.uniform(0.18, 0.82))
        if all((point[0]-x)**2 + (point[1]-y)**2 >= (2.25*radius)**2 for x, y in centers):
            centers.append(point)
    if len(centers) != count:
        raise RuntimeError("Could not place circles without overlap")
    fig, ax = plt.subplots(figsize=(7, 5))
    for x, y in centers:
        ax.add_patch(plt.Circle((x, y), radius, facecolor="#4F81BD", edgecolor="#1F3A5F", linewidth=2))
    ax.set(xlim=(0, 1), ylim=(0, 1), title="Count the Circles")
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    path = os.path.join(CHARTS_DIR, f"shapes_{index}.png")
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return {"image_path": path, "task_type": "shape_count", "question": "How many circles are in this image? Reply with ONLY the number.", "ground_truth": str(count), "metadata": {"count": count}}

def generate_text_image(index):
    word = random.choice(["PYTHON", "VISION", "BENCH", "NEURAL", "MODEL", "IMAGE", "CHART", "DATA", "PIXEL", "LAYER"])
    image = Image.new("RGB", (500, 180), "white")
    draw = ImageDraw.Draw(image)
    font = None
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf"):
        try:
            font = ImageFont.truetype(name, 64)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default()
    box = draw.textbbox((0, 0), word, font=font)
    width, height = box[2]-box[0], box[3]-box[1]
    draw.text(((500-width)/2-box[0], (180-height)/2-box[1]), word, fill="#1F2937", font=font)
    path = os.path.join(CHARTS_DIR, f"text_{index}.png")
    image.save(path)
    return {"image_path": path, "task_type": "text_reading", "question": "What single word is written in this image? Reply with ONLY the word in capital letters.", "ground_truth": word, "metadata": {"word": word}}

def generate_task(index):
    return (generate_bar_chart, generate_pie_chart, generate_shape_count, generate_text_image)[index % 4](index)
