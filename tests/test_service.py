"""Logic tests: deterministic mock models, no network or model downloads."""
from dataclasses import FrozenInstanceError
from unittest.mock import Mock

import pytest

from smartfeedback.errors import ModelError, ValidationError
from smartfeedback.presentation import EMPTY_RESULT, analyze_for_ui, reset_fields
from smartfeedback.service import CATEGORIES, SENTIMENTS, FeedbackAnalyzer, checked_scores

TEXT = "The instructor explains the subject clearly."
POS = {"Positive": .91, "Neutral": .06, "Negative": .03}
NEG = {"Positive": .03, "Neutral": .06, "Negative": .91}
NEUTRAL = {"Positive": .10, "Neutral": .80, "Negative": .10}
CAT = dict.fromkeys(CATEGORIES, .03)
CAT["Teaching quality"] = .82


@pytest.fixture
def models():
    m = Mock()
    m.sentiment.return_value = POS
    m.category.return_value = CAT
    m.summarize.return_value = "Clear teaching."
    return m


@pytest.fixture
def engine(models):
    return FeedbackAnalyzer(models, detector=lambda _: ("en", .99))


def test_positive_complete_result(engine, models):
    result = engine.analyze(TEXT)
    assert result.sentiment == "Positive"
    assert result.category == "Teaching quality"
    assert result.summary == "Clear teaching."
    assert result.word_count == 6
    assert result.summary_word_count == 2
    assert result.sentiment_scores[0] == ("Positive", .91)
    models.summarize.assert_called_once_with(TEXT)


@pytest.mark.parametrize("scores,expected", [(NEG, "Negative"), (NEUTRAL, "Neutral")])
def test_other_sentiments(engine, models, scores, expected):
    models.sentiment.return_value = scores
    assert engine.analyze(TEXT).sentiment == expected


def test_mixed_sentence_evidence(engine, models):
    models.sentiment.side_effect = [NEUTRAL, POS, NEG]
    result = engine.analyze("The teacher explains concepts clearly. The computers are very slow.")
    assert result.sentiment == "Mixed"
    assert result.mixed_evidence
    assert dict(result.sentiment_scores) == NEUTRAL
    assert result.summary.startswith("Positive feedback:")
    assert "\nConcern:" in result.summary
    assert models.summarize.call_count == 2


def test_no_mixed_for_low_scores(engine, models):
    models.sentiment.side_effect = [POS, POS, {"Positive": .25, "Neutral": .25, "Negative": .50}]
    result = engine.analyze("The lecturer is very helpful. The lab rooms are crowded.")
    assert result.sentiment == "Positive"
    assert not result.mixed_evidence


def test_invalid_input_never_calls_models(engine, models):
    with pytest.raises(ValidationError):
        engine.analyze("")
    models.sentiment.assert_not_called()
    models.category.assert_not_called()
    models.summarize.assert_not_called()


@pytest.mark.parametrize("stage", ["sentiment", "category", "summarize"])
def test_handles_model_failures(engine, models, stage):
    getattr(models, stage).side_effect = RuntimeError("private diagnostic")
    with pytest.raises(ModelError, match="could not complete") as exc:
        engine.analyze(TEXT)
    assert "private" not in str(exc.value)


@pytest.mark.parametrize("summary", ["", "   ", None, 42])
def test_invalid_summary(engine, models, summary):
    models.summarize.return_value = summary
    with pytest.raises(ModelError, match="empty summary"):
        engine.analyze(TEXT)


@pytest.mark.parametrize("scores", [
    {"Positive": 1.0},
    {"Positive": float("nan"), "Neutral": 0, "Negative": 1},
    {"Positive": float("inf"), "Neutral": 0, "Negative": 0},
    {"Positive": -0.2, "Neutral": .7, "Negative": .5},
    {"Positive": .9, "Neutral": .9, "Negative": .9},
    {"Positive": "bad", "Neutral": .2, "Negative": .2},
    {"Positive": True, "Neutral": 0, "Negative": 0},
])
def test_rejects_malformed_model_scores(scores):
    with pytest.raises(ModelError):
        checked_scores(scores, SENTIMENTS)


def test_sorted_scores():
    assert checked_scores(NEUTRAL, SENTIMENTS)[0] == ("Neutral", .80)


def test_result_immutable(engine):
    result = engine.analyze(TEXT)
    with pytest.raises(FrozenInstanceError):
        result.sentiment = "wrong"


def test_ui_success(engine):
    status, sentiment, scores, category, cats, summary, counts = analyze_for_ui(engine, TEXT)
    assert status.startswith("Analysis completed.")
    assert sentiment == "Positive" and scores["Positive"] == .91
    assert category == "Teaching quality" and cats[category] == .82
    assert summary == "Clear teaching." and "6 words" in counts


def test_ui_failure_clears_stale_results(engine):
    output = analyze_for_ui(engine, "")
    assert output[0].startswith("Unable to analyze:")
    assert output[1:] == EMPTY_RESULT


def test_reset_clears_input_and_outputs():
    assert reset_fields() == ("", "", *EMPTY_RESULT)
