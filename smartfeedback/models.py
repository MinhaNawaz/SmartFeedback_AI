"""Hugging Face model adapter: lazy, CPU-friendly and replaceable."""
import re
from threading import Lock

from .errors import ModelError, ValidationError
from .service import CATEGORIES

SENTIMENT_MODEL = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"
CATEGORY_MODEL = "MoritzLaurer/deberta-v3-xsmall-zeroshot-v1.1-all-33"
SUMMARY_MODEL = "Falconsai/text_summarization"
REVISIONS = {
    SENTIMENT_MODEL: "cf991100d706c13c0a080c097134c05b7f436c45",
    CATEGORY_MODEL: "262ae02f29173eec1c250f90804dc7edc677dcff",
    SUMMARY_MODEL: "6e505f907968c4a9360773ff57885cdc6dca4bfd",
}
HYPOTHESIS = "This feedback is about {}."
MAX_TOKENS = 512


class HuggingFaceModels:
    """Load each public pretrained model only when it is first requested.

    No API key, remote custom code or model training is required.
    Only safetensors weights are accepted. All model inference uses CPU.
    """

    def __init__(self, pipeline_factory=None):
        self._factory = pipeline_factory
        self._pipelines = {}
        self._lock = Lock()

    def _pipeline(self, task: str, model: str):
        with self._lock:
            if task not in self._pipelines:
                factory = self._factory
                if factory is None:
                    from transformers import pipeline
                    factory = pipeline
                self._pipelines[task] = factory(
                    task, model=model, revision=REVISIONS[model], device=-1, trust_remote_code=False,
                    model_kwargs={"use_safetensors": True},
                )
            return self._pipelines[task]

    @staticmethod
    def _check_tokens(pipe, text: str, pair: str | None = None) -> None:
        """Reject over-budget input instead of silently omitting feedback."""
        token_ids = pipe.tokenizer(text, text_pair=pair, add_special_tokens=True,
                                   truncation=False)["input_ids"]
        if len(token_ids) > MAX_TOKENS:
            raise ValidationError("Feedback contains too many model tokens. Please shorten it.")

    def sentiment(self, text: str) -> dict[str, float]:
        pipe = self._pipeline("text-classification", SENTIMENT_MODEL)
        self._check_tokens(pipe, text)
        result = pipe(text, top_k=None, truncation=False)
        return {row["label"].capitalize(): row["score"] for row in result}

    def category(self, text: str) -> dict[str, float]:
        pipe = self._pipeline("zero-shot-classification", CATEGORY_MODEL)
        for label in CATEGORIES:
            self._check_tokens(pipe, text, HYPOTHESIS.format(label))
        result = pipe(text, candidate_labels=list(CATEGORIES),
                      hypothesis_template=HYPOTHESIS, multi_label=False)
        if len(result["labels"]) != len(result["scores"]):
            raise ModelError("The AI returned invalid category scores. Please try again.")
        return dict(zip(result["labels"], result["scores"]))

    def summarize(self, text: str) -> str:
        pipe = self._pipeline("summarization", SUMMARY_MODEL)
        # T5 is trained with the summarization prefix. Explicitly add it.
        # The pipeline may already provide a prefix from model config: avoid duplication.
        configured_prefix = getattr(pipe, "prefix", "") or ""
        model_input = text if configured_prefix.strip() else "summarize: " + text
        self._check_tokens(pipe, configured_prefix + model_input)
        target = min(110, max(35, len(text.split()) + 15))
        summary = pipe(model_input, max_length=target, min_length=5,
                       do_sample=False, num_beams=3, no_repeat_ngram_size=3,
                       truncation=False)[0]["summary_text"]
        return re.sub(r"\s+([,.!?;:])", r"\1", summary).strip()
