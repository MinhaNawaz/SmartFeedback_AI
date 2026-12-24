"""Adapter tests use mock pipelines to verify call contracts."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from smartfeedback.errors import ValidationError
from smartfeedback.models import MAX_TOKENS, REVISIONS, SENTIMENT_MODEL, HuggingFaceModels
from smartfeedback.service import CATEGORIES


def fake_pipe(result):
    pipe = Mock(return_value=result)
    pipe.tokenizer.return_value = {"input_ids": [1, 2, 3]}
    pipe.prefix = ""
    return pipe


def test_sentiment_lazy_loading_and_labels():
    pipe = fake_pipe([{"label": "positive", "score": .8},
                      {"label": "neutral", "score": .15}, {"label": "negative", "score": .05}])
    factory = Mock(return_value=pipe)
    models = HuggingFaceModels(factory)
    factory.assert_not_called()
    assert models.sentiment("The lecture was very clear.")["Positive"] == .8
    models.sentiment("The lesson was very interesting.")
    factory.assert_called_once_with(
        "text-classification", model=SENTIMENT_MODEL, revision=REVISIONS[SENTIMENT_MODEL],
        device=-1, trust_remote_code=False, model_kwargs={"use_safetensors": True}
    )
    assert pipe.call_args.kwargs == {"top_k": None, "truncation": False}


def test_category_candidate_labels():
    pipe = fake_pipe({"labels": list(CATEGORIES), "scores": [1/len(CATEGORIES)] * len(CATEGORIES)})
    adapter = HuggingFaceModels(Mock(return_value=pipe))
    assert set(adapter.category("The library is very helpful.")) == set(CATEGORIES)
    assert pipe.call_args.kwargs["candidate_labels"] == list(CATEGORIES)
    assert pipe.call_args.kwargs["multi_label"] is False
    assert pipe.tokenizer.call_count == len(CATEGORIES)


def test_summary_deterministic_generation():
    pipe = fake_pipe([{"summary_text": "Clear lecture."}])
    pipe.model = SimpleNamespace()
    adapter = HuggingFaceModels(Mock(return_value=pipe))
    assert adapter.summarize("The instructor explains everything quite clearly.") == "Clear lecture."
    assert pipe.call_args.args[0].startswith("summarize: ")
    assert pipe.call_args.kwargs["do_sample"] is False


def test_reject_token_overflow_before_inference():
    pipe = fake_pipe([])
    pipe.tokenizer.return_value = {"input_ids": [1] * (MAX_TOKENS + 1)}
    adapter = HuggingFaceModels(Mock(return_value=pipe))
    with pytest.raises(ValidationError, match="too many model tokens"):
        adapter.sentiment("The lecturer is very clear.")
    pipe.assert_not_called()
