
import conversation_store


# Use a separate temporary database for every test
def setup_test_database(monkeypatch, tmp_path):
    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(
        conversation_store,
        "DB_PATH",
        test_db
    )

    conversation_store.initialize_history()


# Test 1: Initialize conversation history
def test_initialize_history(monkeypatch, tmp_path):
    setup_test_database(monkeypatch, tmp_path)

    history = conversation_store.get_history()

    assert history == []


# Test 2: Save a conversation
def test_save_conversation(monkeypatch, tmp_path):
    setup_test_database(monkeypatch, tmp_path)

    conversation_store.save_conversation(
        "Show all customers",
        "SELECT * FROM customers",
        ["customer_id", "name"],
        [(1, "Aarav")],
        "One customer found."
    )

    history = conversation_store.get_history()

    assert len(history) == 1
    assert history[0]["question"] == "Show all customers"


# Test 3: Retrieve saved SQL
def test_retrieve_saved_sql(monkeypatch, tmp_path):
    setup_test_database(monkeypatch, tmp_path)

    conversation_store.save_conversation(
        "Show products",
        "SELECT * FROM products",
        ["product_id", "product_name"],
        [(1, "Laptop")],
        "One product found."
    )

    history = conversation_store.get_history()

    assert history[0]["sql"] == "SELECT * FROM products"


# Test 4: Retrieve saved explanation
def test_retrieve_explanation(monkeypatch, tmp_path):
    setup_test_database(monkeypatch, tmp_path)

    conversation_store.save_conversation(
        "Show customers",
        "SELECT * FROM customers",
        ["name"],
        [("Diya",)],
        "Diya is a customer."
    )

    history = conversation_store.get_history()

    assert history[0]["explanation"] == "Diya is a customer."


# Test 5: Clear conversation history
def test_clear_history(monkeypatch, tmp_path):
    setup_test_database(monkeypatch, tmp_path)

    conversation_store.save_conversation(
        "Show customers",
        "SELECT * FROM customers",
        ["name"],
        [("Aarav",)],
        "One customer found."
    )

    conversation_store.clear_history()

    history = conversation_store.get_history()

    assert history == []
