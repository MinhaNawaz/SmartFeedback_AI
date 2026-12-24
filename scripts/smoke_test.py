"""Run real pretrained models on synthetic comments and save reproducible evidence."""
import argparse
import json
import time
from dataclasses import asdict
from pathlib import Path

from smartfeedback.models import HuggingFaceModels
from smartfeedback.service import FeedbackAnalyzer

EXAMPLES = [
    "The lecturer is an excellent teacher and explains every topic clearly. I really enjoyed the discussions and the helpful examples. The course materials were well organized and easy to follow.",
    "I really love the lecturer's explanations and enjoy every lesson. I hate the outdated laboratory computers and unreliable internet. The computers frequently freeze during programming exercises.",
    "I am very disappointed with how the laboratory was managed. The computers are terrible and the internet never works. These problems prevented me from completing the programming exercises on time.",
    "The examination instructions were unclear and the marking criteria were not explained. I would appreciate more detailed feedback on my assignments.",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="docs/live-model-results.json")
    args = parser.parse_args()
    engine = FeedbackAnalyzer(HuggingFaceModels())
    results = []
    for text in EXAMPLES:
        start = time.perf_counter()
        result = engine.analyze(text)
        row = {"input": text, "elapsed_seconds": round(time.perf_counter() - start, 2),
               **asdict(result)}
        results.append(row)
        print(json.dumps(row, indent=2), flush=True)
    Path(args.output).write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
