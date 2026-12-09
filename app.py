
import streamlit as st
import pandas as pd

from datetime import datetime, date

from sql_engine import generate_sql
from query_executor import execute_query
from result_explainer import explain_results

from conversation_store import (
    initialize_history,
    save_conversation,
    get_history,
    clear_history
)


# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="QueryMind AI",
    page_icon="🧠",
    layout="wide"
)


# -----------------------------------
# LOAD CUSTOM CSS
# -----------------------------------

try:
    with open("style.css", "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True
        )
except FileNotFoundError:
    st.warning("style.css not found. Using default styling.")


# -----------------------------------
# INITIALIZE HISTORY
# -----------------------------------

initialize_history()

if "history" not in st.session_state:
    st.session_state.history = get_history()

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []


# -----------------------------------
# DISPLAY SAVED QUERY RESULT
# -----------------------------------

def display_query_result(item, index):

    st.caption(f"Saved: {item['created_at']}")

    st.subheader("Generated SQL")

    st.code(
        item["sql"],
        language="sql"
    )

    st.subheader("Query Results")

    df = pd.DataFrame(
        item["rows"],
        columns=item["columns"]
    )

    st.dataframe(
        df,
        use_container_width=True
    )

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Results as CSV",
        data=csv_data,
        file_name=f"querymind_results_{index}.csv",
        mime="text/csv",
        key=f"download_csv_{index}"
    )

    if not df.empty:

        numeric_columns = [
            col
            for col in df.select_dtypes(
                include="number"
            ).columns
            if col.lower() != "id"
            and not col.lower().endswith("_id")
        ]

        categorical_columns = df.select_dtypes(
            include=["object", "category", "string"]
        ).columns.tolist()

        if numeric_columns and categorical_columns:

            st.subheader("📊 Data Visualization")

            category = categorical_columns[0]
            metric = numeric_columns[0]

            chart_data = (
                df.groupby(
                    category,
                    as_index=False
                )[metric].sum()
            )

            st.bar_chart(
                chart_data,
                x=category,
                y=metric
            )

    st.subheader("🤖 AI Result Explanation")

    st.write(item["explanation"])


# -----------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------

st.sidebar.title("🧠 QueryMind AI")

st.sidebar.caption("Your intelligent SQL assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "🤖 AI Query Assistant",
        "📚 Query History",
        "ℹ️ About QueryMind"
    ]
)

st.sidebar.divider()

st.sidebar.subheader("💬 Quick History")

if st.session_state.history:

    for index, item in enumerate(
        st.session_state.history[:5],
        start=1
    ):

        st.sidebar.write(
            f"{index}. {item['question']}"
        )

else:

    st.sidebar.info("No previous questions yet.")


if st.sidebar.button(
    "🗑️ Clear Chat History",
    use_container_width=True
):

    clear_history()

    st.session_state.history = []
    st.session_state.chat_messages = []

    st.rerun()


# -----------------------------------
# PAGE 1: DASHBOARD
# -----------------------------------

if page == "📊 Dashboard":

    st.title("📊 QueryMind Dashboard")

    st.write(
        "Monitor your AI-powered database activity."
    )

    history = st.session_state.history

    total_queries = len(history)
    recent_queries = min(total_queries, 5)

    today = date.today()
    today_queries = 0

    for item in history:

        try:

            query_date = datetime.strptime(
                item["created_at"],
                "%Y-%m-%d %H:%M:%S"
            ).date()

            if query_date == today:
                today_queries += 1

        except (ValueError, TypeError, KeyError):
            continue

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Queries", total_queries)
    col2.metric("Recent Queries", recent_queries)
    col3.metric("Today's Queries", today_queries)

    st.subheader("📈 Query Activity")

    activity_dates = []

    for item in history:

        try:

            query_date = datetime.strptime(
                item["created_at"],
                "%Y-%m-%d %H:%M:%S"
            ).date()

            activity_dates.append(query_date)

        except (ValueError, TypeError, KeyError):
            continue

    if activity_dates:

        activity_df = pd.DataFrame({
            "Date": activity_dates
        })

        activity_summary = (
            activity_df
            .groupby("Date")
            .size()
            .reset_index(name="Number of Queries")
            .sort_values("Date")
        )

        activity_summary["Date"] = (
            activity_summary["Date"].astype(str)
        )

        st.bar_chart(
            activity_summary,
            x="Date",
            y="Number of Queries"
        )

    else:

        st.info("Ask your first question to see query activity.")

    st.subheader("🕒 Recent Activity")

    if history:

        for item in history[:5]:

            st.write(f"**{item['question']}**")

            st.caption(
                f"Executed: {item['created_at']}"
            )

            st.divider()

    else:

        st.info("No recent activity available.")


# -----------------------------------
# PAGE 2: AI QUERY ASSISTANT
# -----------------------------------

elif page == "🤖 AI Query Assistant":

    st.title("🤖 QueryMind AI Assistant")

    st.write(
        "Ask questions about your database in simple English."
    )

    # Clear temporary chat only

    if st.button("🧹 Clear Current Chat"):

        st.session_state.chat_messages = []

        st.rerun()

    st.divider()

    # Welcome message

    if not st.session_state.chat_messages:

        with st.chat_message("assistant"):

            st.markdown(
                """
                Hello! 👋 I'm **QueryMind**.

                I can help you explore your database using natural language.

                Try asking me:

                - Show all customers.
                - Show all products.
                - Show total quantity ordered by each customer.
                - Find the most expensive product.
                """
            )

    # Display existing chat messages

    for index, message in enumerate(
        st.session_state.chat_messages
    ):

        with st.chat_message(message["role"]):

            if message["role"] == "user":

                st.write(message["content"])

            else:

                if message.get("error"):

                    st.error(message["error"])

                else:

                    st.write(message["explanation"])

                    with st.expander("View Generated SQL"):

                        st.code(
                            message["sql"],
                            language="sql"
                        )

                    df = pd.DataFrame(
                        message["rows"],
                        columns=message["columns"]
                    )

                    st.subheader("Query Results")

                    st.dataframe(
                        df,
                        use_container_width=True
                    )

                    csv_data = df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        label="📥 Download CSV",
                        data=csv_data,
                        file_name=f"querymind_chat_{index}.csv",
                        mime="text/csv",
                        key=f"chat_download_{index}"
                    )

                    if not df.empty:

                        numeric_columns = [
                            col
                            for col in df.select_dtypes(
                                include="number"
                            ).columns
                            if col.lower() != "id"
                            and not col.lower().endswith("_id")
                        ]

                        categorical_columns = df.select_dtypes(
                            include=["object", "category", "string"]
                        ).columns.tolist()

                        if numeric_columns and categorical_columns:

                            category = categorical_columns[0]
                            metric = numeric_columns[0]

                            chart_data = (
                                df.groupby(
                                    category,
                                    as_index=False
                                )[metric].sum()
                            )

                            st.bar_chart(
                                chart_data,
                                x=category,
                                y=metric
                            )

    # Chat input

    user_question = st.chat_input(
        "Ask QueryMind something about your database..."
    )

    if user_question:

        # Display user question

        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):

            st.write(user_question)

        # Generate AI response

        with st.chat_message("assistant"):

            try:

                with st.spinner("QueryMind is thinking..."):

                    # Generate SQL

                    sql = generate_sql(user_question)

                    if not sql or not sql.strip():

                        raise ValueError(
                            "AI could not generate a SQL query."
                        )

                    # Execute SQL

                    columns, rows = execute_query(sql)

                    # Explain results

                    if rows:

                        try:

                            explanation = explain_results(
                                user_question,
                                columns,
                                rows
                            )

                        except Exception:

                            explanation = (
                                "Query executed successfully, "
                                "but AI could not generate an explanation."
                            )

                    else:

                        explanation = (
                            "The query executed successfully, "
                            "but no matching records were found."
                        )

                    # Save permanent history

                    save_conversation(
                        user_question,
                        sql,
                        columns,
                        rows,
                        explanation
                    )

                    st.session_state.history = get_history()

                # Save assistant response in current chat

                assistant_message = {
                    "role": "assistant",
                    "sql": sql,
                    "columns": columns,
                    "rows": rows,
                    "explanation": explanation
                }

                st.session_state.chat_messages.append(
                    assistant_message
                )

                st.success("Query executed successfully!")

                st.rerun()

            except Exception as error:

                error_message = (
                    f"Sorry, QueryMind encountered an error: {error}"
                )

                st.error(error_message)

                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "error": error_message
                })


# -----------------------------------
# PAGE 3: QUERY HISTORY
# -----------------------------------

elif page == "📚 Query History":

    st.title("📚 Query History")

    st.write(
        "View your previously generated SQL queries and results."
    )

    if st.session_state.history:

        for index, item in enumerate(
            st.session_state.history
        ):

            with st.expander(
                f"Question: {item['question']}",
                expanded=(index == 0)
            ):

                display_query_result(
                    item,
                    index + 1
                )

    else:

        st.info("No saved conversations yet.")


# -----------------------------------
# PAGE 4: ABOUT
# -----------------------------------

elif page == "ℹ️ About QueryMind":

    st.title("ℹ️ About QueryMind")

    st.subheader(
        "An AI-powered Natural Language to SQL Assistant"
    )

    st.write(
        """
        QueryMind allows users to interact with databases
        using simple English instead of writing SQL manually.

        It uses a local language model to generate SQL,
        executes validated read-only database queries,
        visualizes results and explains the output.
        """
    )

    st.divider()

    st.subheader("🛠️ Technology Stack")

    technologies = [
        ("Python", "Core programming language"),
        ("Ollama", "Local AI model execution"),
        ("Qwen 2.5 Coder", "SQL generation and AI explanations"),
        ("SQLite", "Database management"),
        ("SQLGlot", "SQL parsing and validation"),
        ("Pandas", "Data analysis and CSV export"),
        ("Streamlit", "Interactive web application")
    ]

    for technology, description in technologies:

        st.markdown(
            f"**{technology}** — {description}"
        )

    st.divider()

    st.subheader("✨ Key Features")

    st.markdown(
        """
        - Natural Language to SQL generation
        - SQL validation and safe query execution
        - AI-powered result explanations
        - Interactive data visualizations
        - Permanent conversation history
        - CSV data export
        - Analytics dashboard
        - Conversational AI interface
        """
    )

    st.divider()

    st.caption(
        "QueryMind AI | Built with Python and Open-Source AI"
    )


# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.caption(
    "🧠 QueryMind AI | Python | Ollama | SQLite | "
    "SQLGlot | Pandas | Streamlit"
)
