# SmartFeedback AI — Student Feedback Analysis System

SmartFeedback AI takes one anonymous English student comment and returns its overall sentiment, its primary category, and a short AI-generated summary. It runs public pretrained models locally on CPU. It does not train a new model or use a paid API.

## Features

- Sentiment analysis: Positive, Negative, Neutral, or Mixed, with scores.
- Seven feedback categories:
  - Teaching Quality
  - Assessment and Grading
  - Laboratory and IT Facilities
  - Administration and Student Support
  - Course Content
  - Campus Facilities
  - Other
- Short AI-generated summary and word-count comparison.
- Input validation and controlled error messages.
- Gradio web interface with examples and a clear button.

## Run Locally (Windows)

Install Python 3.12 and Git, then open PowerShell in the project folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860).

Enter at least four words and at most 1,200 characters. The first analysis downloads approximately 900 MB of models.

Press `Ctrl+C` to stop the application.

**Linux or macOS:**

Use `python3 -m venv .venv` and `.venv/bin/python` instead.

## Tests and Quality Checks

Install development dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Run unit tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Run lint checks:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
```

**Test Results:** All 50 unit tests passed on Windows with Python 3.12.

GitHub Actions automatically runs tests and lint checks on pushes and pull requests.

To run the real models on four sample comments:

```powershell
.\.venv\Scripts\python.exe -m scripts.smoke_test
```

Results are saved to `docs/live-model-results.json`.

## Models Used

| Task | Model |
|---|---|
| Sentiment Analysis | [DistilBERT Multilingual Sentiment](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student) |
| Category Classification | [DeBERTa-v3-xsmall Zero-Shot](https://huggingface.co/MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33) |
| Text Summarization | [Falconsai T5-small](https://huggingface.co/Falconsai/text_summarization) |

**Mixed Sentiment:** Mixed is an application-level rule, not a model label. It is reported when both a positive and a negative sentence score at least 0.75. Up to six sentences containing four or more words are checked.

## How It Works

```mermaid
flowchart LR
    A[Feedback] --> B[Gradio UI]
    B --> C[Validation]
    C --> D[FeedbackAnalyzer]
    D --> E[Sentiment Model]
    D --> F[Category Model]
    D --> G[Summarizer]
    E --> H[Result]
    F --> H
    G --> H
    H --> B
```

## Project Structure

```text
app.py                  Gradio interface
smartfeedback/
  validation.py         Input and language checks
  errors.py             Application errors
  service.py            Business logic
  models.py             Hugging Face model adapter
  presentation.py       Result display and reset
tests/                  PyTest unit tests
scripts/smoke_test.py   Real model test
.github/workflows/      CI checks
docs/                   Test evidence and AI assistance log
```

## Limitations

- English only; language detection can be incorrect for short or mixed-language text.
- Models may misinterpret sarcasm or ambiguous comments.
- Generated summaries may miss or change details. Always read the original comment.
- Processes one comment at a time.
- No database or user accounts.
- Unit tests verify software behaviour, not model accuracy.
- Runs locally and is not deployed to Hugging Face Spaces.

**Privacy Note:** Do not enter names or other personal information.

## AI Assistance

This prototype was developed with AI assistance, including the initial commits.

For details, see [`docs/AI-ASSISTANCE-LOG.md`](docs/AI-ASSISTANCE-LOG.md).ence-backed contribution, complete the AI assistance log, and prepare the viva before submission.
