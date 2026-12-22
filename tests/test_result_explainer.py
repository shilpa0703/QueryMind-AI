
import pytest
import result_explainer


# Test 1: Generate a successful explanation
def test_explain_results_success(monkeypatch):

    monkeypatch.setattr(
        result_explainer,
        "generate_text",
        lambda **kwargs: "Diya ordered the highest quantity."
    )

    result = result_explainer.explain_results(
        "Who ordered the most?",
        ["name", "quantity"],
        [("Diya", 5), ("Aarav", 3)]
    )

    assert result == "Diya ordered the highest quantity."


# Test 2: Handle empty database results
def test_empty_results():

    result = result_explainer.explain_results(
        "Show customers",
        ["name"],
        []
    )

    assert "no matching records" in result


# Test 3: Handle empty explanation
def test_empty_explanation(monkeypatch):

    monkeypatch.setattr(
        result_explainer,
        "generate_text",
        lambda **kwargs: ""
    )

    with pytest.raises(RuntimeError, match="empty explanation"):

        result_explainer.explain_results(
            "Show customers",
            ["name"],
            [("Diya",)]
        )


# Test 4: Handle Groq connection error
def test_connection_error(monkeypatch):

    def mock_generate_text(**kwargs):
        raise RuntimeError("Groq connection failed")

    monkeypatch.setattr(
        result_explainer,
        "generate_text",
        mock_generate_text
    )

    with pytest.raises(
        RuntimeError,
        match="Groq connection failed"
    ):

        result_explainer.explain_results(
            "Show products",
            ["product_name"],
            [("Laptop",)]
        )


# Test 5: Handle API errors
def test_api_error(monkeypatch):

    def mock_generate_text(**kwargs):
        raise RuntimeError("API request failed")

    monkeypatch.setattr(
        result_explainer,
        "generate_text",
        mock_generate_text
    )

    with pytest.raises(
        RuntimeError,
        match="API request failed"
    ):

        result_explainer.explain_results(
            "Show products",
            ["product_name"],
            [("Laptop",)]
        )


# Test 6: Verify prompts are passed correctly
def test_prompt_arguments(monkeypatch):

    captured = {}

    def mock_generate_text(system_prompt, user_prompt):

        captured["system"] = system_prompt
        captured["user"] = user_prompt

        return "Diya ordered the highest quantity."

    monkeypatch.setattr(
        result_explainer,
        "generate_text",
        mock_generate_text
    )

    result_explainer.explain_results(
        "Who ordered the most?",
        ["name", "quantity"],
        [("Diya", 5), ("Aarav", 3)]
    )

    assert "data analyst" in captured["system"].lower()
    assert "Who ordered the most?" in captured["user"]
