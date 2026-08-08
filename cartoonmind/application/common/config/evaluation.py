"""Evaluation settings configuration.

Defines default parameters governing faithfulness and answer accuracy checks.
"""

DEFAULT_EVALUATION_METRICS = ["faithfulness", "answer_relevance"]
EVALUATION_PASSING_THRESHOLDS = {
    "faithfulness": 0.8,
    "answer_relevance": 0.8,
}
