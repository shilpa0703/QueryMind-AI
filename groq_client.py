import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)


def get_api_key():
    """Get the Groq API key from local or cloud secrets."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GROQ_API_KEY"]
        except (KeyError, FileNotFoundError):
            api_key = None

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. "
            "Add it to your .env file or Streamlit Secrets."
        )

    return api_key


def get_groq_client():
    """Create a Groq API client."""

    return Groq(
        api_key=get_api_key(),
        timeout=120.0,
        max_retries=2
    )


def generate_text(system_prompt, user_prompt):
    """Generate text using the configured Groq model."""

    client = get_groq_client()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_tokens=2048
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("Groq returned an empty response.")

    return content.strip()