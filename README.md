\---

title: SmartFeedback AI
emoji: 🎓
colorFrom: blue
colorTo: green
sdk: gradio
sdk\_version: "5.49.1"
python\_version: "3.12"
app\_file: app.py
pinned: false
---

# SmartFeedback AI — Student Feedback Analysis System

**SE321L Software Construction and Development (Open-Ended Lab), Option B**  
NIIT Lahore, Department of Software Engineering — Fall 2026

A small, interactive decision-support application that turns one anonymous English student comment into an overall sentiment, a primary feedback category, and an AI-generated summary. It runs public pretrained models locally on CPU. It does not train a new model or require a paid inference API.

## 1\. Run locally (Windows)

Install Python 3.12 from [python.org](https://www.python.org/downloads/) (enable Add Python to PATH) and Git from [git-scm.com](https://git-scm.com/downloads). Open PowerShell in the extracted **SmartFeedback\_AI** folder.

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install --upgrade pip
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe app.py
```

Open http://127.0.0.1:7860 in your browser. Use one of the four example comments or enter at least four words and at most 1,200 characters of anonymous English feedback. The first successful analysis downloads approximately 900 MB of model assets, so allow time and disk space. Later runs reuse the cache. Stop the server with Ctrl+C.

**Linux/macOS:** use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows commands. The provided requirements use CPU PyTorch wheels on Linux/Windows and standard wheels on macOS. The reference tests ran on Linux with Python 3.12.16; Windows/macOS have not been tested here.

## 2\. Tests and quality checks

The unit tests deliberately mock only the model adapter; the real validation and business logic execute. The tests also exercise the actual English language detector for two cases.

```powershell
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt
.\\.venv\\Scripts\\python.exe -m pytest -q
.\\.venv\\Scripts\\python.exe -m ruff check .
```

Recorded local results are in `docs/pytest-results.txt` and `docs/lint-results.txt`. A real Gradio HTTP API integration check (valid mixed feedback, then blank input) also passed: see `docs/gradio-api-results.json`. Browser screenshot capture was unavailable in the development environment; capture your own genuine screenshots after launch. The GitHub Actions workflow runs these checks automatically on pushes and pull requests. The workflow has not yet run on GitHub.

To reproduce actual model inference (internet access needed on first use):

```powershell
.\\.venv\\Scripts\\python.exe -m scripts.smoke\_test
```

This evaluates four fabricated comments, saves them and their actual unrounded outputs to `docs/live-model-results.json`, and measures elapsed runtime per request. The first request includes model initialization. These four demonstrations are not a statistically representative accuracy benchmark.

## 3\. Model architecture

|Technique|Public pretrained model|Output|
|-|-|-|
|Sentiment classification|[Multilingual DistilBERT sentiment student](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student)|Positive, neutral, negative and whole-text scores|
|Zero-shot category classification|[DeBERTa-v3-xsmall zero-shot](https://huggingface.co/MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33)|One primary category, ranked candidate scores|
|Abstractive summarization|[Falconsai T5-small summarization](https://huggingface.co/Falconsai/text_summarization)|Generated short summary|

When positive and negative sentences are both confidently detected (at least 0.75 model score), the service reports **Mixed** and summarizes the identified positive and negative sentence groups separately. This evaluates up to six sentences of at least four words each; it is an explicit heuristic, not a fourth model label. The original full-text scores remain visible. Category scores are relative to the seven configured labels and not calibrated probabilities of correctness.

```mermaid
flowchart LR
  A\[Anonymous feedback] --> B\[Gradio UI]
  B --> C\[Input validation]
  C --> D\[FeedbackAnalyzer]
  D --> E\[Sentiment model]
  D --> F\[Zero-shot classifier]
  D --> G\[Summarizer]
  E --> H\[Validated result]
  F --> H
  G --> H
  H --> B
  C --> I\[Safe error message]
  D --> I
  I --> B
```

The adapter loads weights only when requested, uses pinned model revisions, refuses remote custom code and accepts only safetensors weights. Model inputs longer than 512 tokens are rejected rather than silently truncated. The application does not implement a database, raw feedback logging or user accounts. Do not submit names, identifying details or sensitive student information. Hosting infrastructure may have its own access logs.

## 4\. Repository structure

```text
SmartFeedback\_AI/
  app.py                        Gradio user interface
  smartfeedback/
    validation.py               Input and language contract
    errors.py                   Controlled exception types
    service.py                  Business logic and result contract
    models.py                   Hugging Face pipeline adapter
    presentation.py             Result mapping, clear/reset
  tests/                        PyTest unit cases
  scripts/smoke\_test.py         Real model smoke-test script
  .github/workflows/ci.yml      Automatic unit tests and lint checks
  docs/                         Results, test evidence, AI log, viva aid
  README.md                     Setup and deployment guide
  requirements.txt              Runtime dependencies
  requirements-dev.txt          Lightweight test dependencies
  pyproject.toml                Test and lint settings
```

## 5\. Publish to GitHub (student action)

The included source folder contains real local Git commits made while developing this prototype, attributed to AI-assisted development. They do not represent student work. Verify and modify the code yourself, then record your own subsequent commits and update the AI-assistance log.

1. Create a new empty private or public GitHub repository (do not initialize it with a README).
2. From the extracted project directory, run:

```powershell
git log --oneline
git remote add origin https://github.com/YOUR\_USERNAME/smartfeedback-ai.git
git push -u origin main
```

Before making your own edits and commits, set the repository's local author identity with `git config user.name "YOUR NAME"` and `git config user.email "YOUR EMAIL"`. Commit your verified changes with a meaningful message before pushing.

3. Open the Actions tab and verify that the quality workflow has completed successfully. Copy your actual repository URL into the report.
4. Do not publish personal information, tokens, cached weights or the virtual environment.

## 6\. Deploy on Hugging Face Spaces (student action)

1. Sign in at [Hugging Face Spaces](https://huggingface.co/spaces) and click **Create new Space**.
2. Set the name to `smartfeedback-ai` (or another available name), choose **Gradio**, and CPU Basic hardware. Choose a visibility setting acceptable to your course. Create the Space.
3. In PowerShell, clone the newly created Space into a sibling folder (the exact repository URL is shown in its Files tab):

```powershell
git clone https://huggingface.co/spaces/YOUR\_USERNAME/smartfeedback-ai ../smartfeedback-space
git archive --format=zip --output=../smartfeedback-space-upload.zip HEAD
Expand-Archive -Force ../smartfeedback-space-upload.zip ../smartfeedback-space
cd ../smartfeedback-space
git add .
git commit -m "Deploy SmartFeedback AI prototype"
git push
```

Hugging Face may request authentication; sign in using your own credential manager or a write-enabled access token. Never paste tokens into source files, report or screenshots. GitHub and Space are separate repositories: the GitHub repository preserves the development history, while the Space hosts the app.

4. Wait for the build to finish and the App tab to load. Run all four examples plus an empty input. The initial model downloads may take a few minutes. Verify that the app runs on the hosted environment; local verification does not establish that the remote build is successful.
5. Copy the actual Space URL and take your own hosted screenshots for the final report and PPT.

For official guidance, see [Gradio Spaces](https://huggingface.co/docs/hub/spaces-sdks-gradio), [configuration](https://huggingface.co/docs/hub/spaces-config-reference) and [dependency management](https://huggingface.co/docs/hub/spaces-dependencies).

## 7\. Limitations and student verification

* English-only input; automatic language identification is imperfect for very short or mixed-language comments.
* Models can misclassify hedged, sarcastic, ambiguous, or domain-specific text.
* A summary can omit relevant details or produce incorrect content. Compare it with the original before using any result.
* Single-comment analysis only; no longitudinal monitoring, authentication or persistent storage.
* Three pretrained models have been run locally; actual Hugging Face deployment and GitHub CI remain to be verified by the student.
* Unit tests validate software behavior, not model accuracy. An evaluation on anonymized, independently annotated comments is future work.
* Review code and results, write your own evidence-backed contribution, complete the AI assistance log, and prepare the viva before submission.

Hugging Face deployment: not done (PRO subscription required).

