# Visual Task Factory

Visual Task Factory creates synthetic image questions with known answers, asks a vision model to answer them, and scores its responses against the answers produced by the task generator.

## What it does

- Generates bar charts, pie charts, circle-counting images, and single-word images.
- Stores each question, ground truth, image path, and task metadata with the model response.
- Reports accuracy overall and by task family in the terminal and dashboard.
- Runs deterministic verifier cases for valid answers, wrong answers, ambiguous answers, and API errors.

The ground truth is generated before the model sees the image. The model receives only the image and question; the verifier compares its response to the saved ground truth.

## Requirements

- Python 3.11 or newer
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

The default model is `gemini-3.5-flash-lite`. Set `GEMINI_MODEL` in `.env` to select another model available to your API key.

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

The pipeline generates 20 tasks (five per family), saves images in `charts/`, and writes `results.json`. Each result includes the benchmark seed and source metadata used to determine the ground truth. The verifier accepts only one unambiguous answer and marks API errors incorrect. The mutation command writes validation cases to `mutation_results.json` without changing the benchmark images.

Set `BENCHMARK_SEED` in `.env` to reproduce the generated task content. The dashboard opens at `http://localhost:8501` and shows overall and per-family accuracy, images, answers, and ground-truth metadata.

## Deploy the results dashboard to Vercel

The Vercel site serves the benchmark dashboard and the most recently committed results. Run `python pipeline.py` locally before pushing to refresh `public/results.json` and `public/charts/`.

The hosted page also has a live image-analysis form. It sends an uploaded PNG, JPEG, or WebP image (up to 3 MB) and the question to the `/api/analyze` Python Function, which calls Gemini and can compare the response with a supplied ground truth. Set `GEMINI_API_KEY` in the Vercel project's Environment Variables; keep it out of GitHub and do not add it to `public/`. Image and question requests are sent to Gemini for analysis. The project does not save uploaded images.

Import `https://github.com/hitesh12kd/innerhack` as a project in Vercel. The repository's `vercel.json` sets `public/` as the static output and gives the analysis function up to 60 seconds. Push updates to `main` to trigger new deployments after the GitHub repository is connected.

## Interpreting results

The benchmark uses controlled synthetic images, so its score describes performance on these task families and prompts. A single 20-task run is a smoke benchmark, not a broad estimate of real-world visual understanding. Use more tasks, multiple seeds, and additional models before drawing broader conclusions.
