from groq_client import generate_text

try:
    answer = generate_text(
        system_prompt="You are a helpful AI assistant.",
        user_prompt="Write one SQL query to display all records from a customers table."
    )

    print("GROQ CONNECTION SUCCESSFUL!")
    print(answer)

except Exception as error:
    print("GROQ CONNECTION FAILED!")
    print(error)