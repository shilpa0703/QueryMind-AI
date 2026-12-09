
import pytest
from unittest.mock import Mock

import result_explainer


# Test 1: Generate a successful explanation
def test_explain_results_success(monkeypatch):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": "Diya ordered the highest quantity."
        }
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    result = result_explainer.explain_results(
        "Who ordered the most?",
        ["name", "quantity"],
        [("Diya", 5), ("Aarav", 3)]
    )

    assert result == "Diya ordered the highest quantity."


# Test 2: Handle missing message
def test_missing_message(monkeypatch):

    mock_response = Mock()

    mock_response.json.return_value = {}

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    with pytest.raises(RuntimeError, match="Invalid Ollama response"):
        result_explainer.explain_results(
            "Show customers",
            ["name"],
            [("Diya",)]
        )


# Test 3: Handle empty explanation
def test_empty_explanation(monkeypatch):

    mock_response = Mock()

    mock_response.json.return_value = {
        "message": {
            "content": ""
        }
    }

    mock_response.raise_for_status.return_value = None

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    with pytest.raises(RuntimeError, match="empty explanation"):
        result_explainer.explain_results(
            "Show customers",
            ["name"],
            [("Diya",)]
        )


# Test 4: Handle Ollama connection error
def test_connection_error(monkeypatch):

    def mock_post(*args, **kwargs):
        raise result_explainer.requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        mock_post
    )

    with pytest.raises(RuntimeError, match="Cannot connect to Ollama"):
        result_explainer.explain_results(
            "Show products",
            ["product_name"],
            [("Laptop",)]
        )


# Test 5: Handle Ollama timeout
def test_timeout_error(monkeypatch):

    def mock_post(*args, **kwargs):
        raise result_explainer.requests.exceptions.Timeout()

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        mock_post
    )

    with pytest.raises(RuntimeError, match="too long to respond"):
        result_explainer.explain_results(
            "Show products",
            ["product_name"],
            [("Laptop",)]
        )


# Test 6: Handle HTTP error
def test_http_error(monkeypatch):

    mock_response = Mock()

    mock_response.raise_for_status.side_effect = (
        result_explainer.requests.exceptions.HTTPError()
    )

    monkeypatch.setattr(
        result_explainer.requests,
        "post",
        lambda *args, **kwargs: mock_response
    )

    with pytest.raises(RuntimeError, match="Ollama API error"):
        result_explainer.explain_results(
            "Show products",
            ["product_name"],
            [("Laptop",)]
        )
