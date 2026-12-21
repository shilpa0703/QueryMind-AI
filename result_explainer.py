import streamlit as st

MODEL = "gemma4:31b"
OLLAMA_URL = "https://ollama.com/api/chat"

HEADERS = {
    "Authorization": f"Bearer {st.secrets['OLLAMA_API_KEY']}",
    "Content-Type": "application/json"
}


def explain_results(question, columns, rows):

    prompt = f"""
You are QueryMind, a helpful data analyst.

User question:
{question}

Database columns:
{columns}

Query results:
{rows}

Explain these results in simple English.
Include important observations and numbers.
Do not invent information.
Keep the explanation concise.
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            headers=HEADERS,
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        if "message" not in data:
            raise ValueError(
                "Invalid response received from Ollama."
            )

        explanation = data["message"].get("content", "").strip()

        if not explanation:
            raise ValueError(
                "Ollama returned an empty explanation."
            )

        return explanation

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Please make sure Ollama is running."
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Ollama took too long to respond. "
            "Please try again."
        )

    except requests.exceptions.HTTPError:

        raise RuntimeError(
            "Ollama API error. Check whether "
            "qwen2.5-coder:3b is installed."
        )

    except ValueError as error:

        raise RuntimeError(
            f"Invalid Ollama response: {error}"
        )
