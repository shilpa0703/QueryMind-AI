
import requests

# Ollama API address
url = "http://localhost:11434/api/chat"

# Model we downloaded
model = "qwen2.5-coder:3b"

# Prompt for our AI model
prompt = """
You are an expert SQL developer.

Write an SQLite query to find all customers
who belong to Surat.

Table: customers
Columns: customer_id, name, city, email

Return only the SQL query.
"""

# Send request to Ollama
response = requests.post(
    url,
    json={
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    },
    timeout=120
)

# Get AI response
result = response.json()

# Display generated SQL
print("\nAI Generated SQL:\n")
print(result["message"]["content"])
