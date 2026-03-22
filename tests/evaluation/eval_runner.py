"""Evaluation runner using Ragas for faithfulness and relevance metrics."""

import json
import logging
from pathlib import Path

import pytest

logger = logging.getLogger(__name__)

GOLDEN_DATASET_PATH = Path(__file__).parent / "golden_dataset.json"


def load_golden_dataset() -> list[dict]:
    with open(GOLDEN_DATASET_PATH) as f:
        return json.load(f)


@pytest.mark.evaluation
class TestEvaluation:
    """Evaluation tests using golden dataset.

    These tests require a live LLM connection and are not run in CI by default.
    Run with: make eval
    """

    def test_golden_dataset_exists(self):
        dataset = load_golden_dataset()
        assert len(dataset) >= 5
        for item in dataset:
            assert "question" in item
            assert "ground_truth" in item

    def test_golden_dataset_format(self):
        dataset = load_golden_dataset()
        for item in dataset:
            assert isinstance(item["question"], str)
            assert isinstance(item["ground_truth"], str)
            assert isinstance(item.get("expected_tools", []), list)

    @pytest.mark.skip(reason="Requires live LLM connection - run manually with make eval")
    async def test_ragas_faithfulness(self):
        """Evaluate agent responses against golden dataset using Ragas.

        Target: faithfulness >= 0.8, answer_relevancy >= 0.8
        """
        try:
            from ragas import evaluate
            from ragas.metrics import answer_relevancy, faithfulness
            from datasets import Dataset
        except ImportError:
            pytest.skip("ragas and datasets packages required for evaluation")

        dataset = load_golden_dataset()

        # This would run the agent for each question and collect responses
        # For now, we validate the structure
        eval_data = {
            "question": [d["question"] for d in dataset],
            "ground_truth": [d["ground_truth"] for d in dataset],
            "answer": ["placeholder"] * len(dataset),  # Would be filled by agent
            "contexts": [["placeholder"]] * len(dataset),  # Would be filled by RAG
        }

        hf_dataset = Dataset.from_dict(eval_data)

        result = evaluate(
            hf_dataset,
            metrics=[faithfulness, answer_relevancy],
        )

        assert result["faithfulness"] >= 0.8, f"Faithfulness {result['faithfulness']} < 0.8"
        assert result["answer_relevancy"] >= 0.8, f"Relevancy {result['answer_relevancy']} < 0.8"
