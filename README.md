# Visual Task Factory

Visual Task Factory creates synthetic image questions with known answers, asks a vision model to answer them, and scores its responses against the answers produced by the task generator.

## What it does

- Generates six task families: bar charts, pie charts, circle counting, text reading, line-chart trend reading, and left/right spatial relations.
- Stores each question, ground truth, image path, and task metadata with the model response.
- Compares multiple vision models on the same generated images and reports accuracy overall, by model, and by task family.
- Runs deterministic verifier cases for valid answers, wrong answers, ambiguous answers, and API errors.

The ground truth is generated before the model sees the image. The model receives only the image and question; the verifier compares its response to the saved ground truth.

## Requirements

- Python 3.11 or newer
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

The default comparison runs `gemini-3.5-flash-lite` and `gemini-3.8-flash`. Set `GEMINI_MODELS` to a comma-separated list of model IDs available to your API key. If you set only `GEMINI_MODEL`, the pipeline compares that model with `gemini-3.8-flash` by default.

## Install and configure

Run these commands from the project directory.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Add your Gemini API key to the `GEMINI_API_KEY` line in `.env`, save the file, and then continue to Run the project below.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
${EDITOR:-nano} .env
```

Add your Gemini API key to the `GEMINI_API_KEY` line in `.env`, save the file, and then continue to Run the project below.

## Run the project

With the virtual environment activated and `.env` configured, run:

```text
python pipeline.py
python mutation_tester.py
streamlit run dashboard.py
```

The pipeline generates 30 shared tasks (five per family) and evaluates each with every model in `GEMINI_MODELS`. It saves images in a unique `charts/runs/` directory and writes one result row per task/model to `results.json`. Each row includes the benchmark seed and source metadata used to determine ground truth. API failures are shown separately from accuracy, and a run with no successful model answers leaves the previous results intact. The mutation command writes validation cases to `mutation_results.json` without changing benchmark images.

Set `BENCHMARK_SEED` to reproduce the generated task content and `BENCHMARK_TASKS` to choose a run size from 1 to 600. Use a task count divisible by six to balance all families. All models in a run receive the same generated tasks, making the comparison paired. The dashboard opens at `http://localhost:8501` and shows model comparison, per-family accuracy, images, answers, and ground-truth metadata.

## Deploy the results dashboard to Vercel

The Vercel site serves the benchmark dashboard and the most recently committed results. Run `python pipeline.py` locally before pushing to refresh `public/results.json` and `public/charts/`.

The hosted page also has a live image-analysis form. It sends an uploaded PNG, JPEG, or WebP image (up to 3 MB) and the question to the `/api/analyze` Python Function, which calls Gemini and can compare the response with a supplied ground truth. Set `GEMINI_API_KEY` in the Vercel project's Environment Variables; keep it out of GitHub and do not add it to `public/`. Image and question requests are sent to Gemini for analysis. The project does not save uploaded images.

Import `https://github.com/hitesh12kd/innerhack` as a project in Vercel. The repository's `vercel.json` sets `public/` as the static output and gives the analysis function up to 60 seconds. Push updates to `main` to trigger new deployments after the GitHub repository is connected.

## Interpreting results

The benchmark uses controlled synthetic images, so its score describes performance on these task families and prompts. It now supports paired multi-model runs and configurable sizes; use larger runs and multiple seeds before drawing broader conclusions about real-world visual understanding.
