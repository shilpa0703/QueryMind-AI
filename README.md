# 🧠 QueryMind AI
### An AI-Powered Natural Language to SQL Assistant

QueryMind AI is an intelligent database assistant that allows users to interact with databases using natural language instead of writing SQL queries manually.

Powered by a locally running Large Language Model (LLM) through Ollama, QueryMind converts English questions into SQL queries, executes validated read-only queries, visualizes results, and provides AI-generated explanations.

## ✨ Features

- **Natural Language to SQL:** Convert everyday English questions into SQL queries.
- **AI-Powered SQL Generation:** Uses Qwen 2.5 Coder through Ollama.
- **SQL Validation:** Validates generated SQL and blocks unsafe operations.
- **Read-Only Database Execution:** Protects database records from modifications.
- **AI Result Explanation:** Explains query results in simple English.
- **Interactive Dashboard:** Displays query statistics and activity.
- **Data Visualization:** Generates charts from query results.
- **Conversation History:** Saves previous queries and responses.
- **CSV Export:** Download query results.
- **Automated Testing:** Uses pytest to test core application modules.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Ollama | Local LLM execution |
| Qwen 2.5 Coder | SQL generation and explanations |
| SQLite | Database |
| SQLGlot | SQL parsing and validation |
| Pandas | Data processing |
| Streamlit | Web application |
| Pytest | Automated testing |

## 🏗️ Project Architecture

1. User enters a question in natural language.
2. Schema Reader retrieves database information.
3. SQL Engine sends the question and schema to Ollama.
4. The AI generates an SQL query.
5. SQL Validator checks the generated query.
6. Query Executor executes the validated query against SQLite.
7. Result Explainer generates a natural-language explanation.
8. Streamlit displays results, charts, and explanations.
9. Conversation Store saves the interaction.

## 📁 Project Structure

```text
QueryMind/
│
├── app.py
├── database.py
├── schema_reader.py
├── sql_engine.py
├── query_executor.py
├── sql_validator.py
├── result_explainer.py
├── conversation_store.py
├── style.css
├── requirements.txt
├── .gitignore
├── README.md
│
└── tests/
    ├── test_sql_validator.py
    ├── test_query_executor.py
    ├── test_sql_engine.py
    ├── test_result_explainer.py
    └── test_conversation_store.py
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd QueryMind
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and configure Ollama

Download Ollama from:

https://ollama.com/

Pull the required model:

```bash
ollama pull qwen2.5-coder:3b
```

Make sure Ollama is running before using QueryMind.

### 5. Initialize the database

```bash
python database.py
```

### 6. Launch QueryMind

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 💬 Example Questions

Try asking QueryMind:

- Show all customers.
- Show all products.
- Find the most expensive product.
- Show total quantity ordered by each customer.
- Find customers from Surat.
- Show the total sales quantity by product.

## 🧪 Automated Testing

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Generate test coverage:

```bash
python -m pytest tests/ --cov=. --cov-report=term-missing
```

## 🔒 Security and Validation

QueryMind includes several safeguards:

- SQL parsing and validation before execution.
- Restrictions on modifying database records.
- Read-only SQLite connections.
- SQLite query-only mode.
- A maximum of 100 returned rows in the SQL Engine execution function.

This is an educational portfolio project, not a production-hardened database service.

## 🚀 Future Improvements

- Support for multiple database systems.
- Improved SQL generation accuracy.
- User authentication and role-based access.
- Query performance optimization.
- Cloud deployment.
- Advanced analytics and visualizations.

## 👩‍💻 Project Purpose

QueryMind AI was developed as a hands-on AI engineering portfolio project to explore Large Language Models, Natural Language Processing, database interaction, prompt engineering, SQL validation, and application development.

---

## 📸 Application Screenshots

### 1. Dashboard
![QueryMind Dashboard](screenshots/dashboard.png)

### 2. AI Query Assistant
![AI Query Assistant](screenshots/query_assistant.png)

### 3. Generated SQL and Results
![SQL Results](screenshots/sql_results.png)

### 4. AI Insights and Visualization
![AI Insights](screenshots/ai_insights.png)

### 5. Query History
![Query History](screenshots/query_history.png)


**Built with Python, Streamlit, SQLite, Ollama, and Open-Source AI.**