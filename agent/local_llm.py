
from ollama import chat


MODEL_NAME = "qwen3:4b"


def ask_local_model(prompt: str) -> str:
    """
    Send a prompt to the locally running Ollama model.
    Return the model's response as text.
    """

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are DataPilot, an AI data analyst. "
                    "Give clear, accurate and concise answers."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )

    return response.message.content


if __name__ == "__main__":
    question = "Explain how DuckDB helps DataPilot analyse sales data."

    print("\nDataPilot is thinking...\n")

    answer = ask_local_model(question)

    print("DataPilot:")
    print(answer)
