"""Terminal chat loop for the Gemini desktop agent."""

from google import genai
from google.genai import errors, types

from config import MODEL_NAME
from tools.browser import open_url, web_search
from tools.files import delete_file, list_files, read_file, write_file
from tools.notes import take_note
from tools.system import open_target


SYSTEM_INSTRUCTION = (
    "You are a helpful desktop assistant. Work only inside the workspace. "
    "Ask before destructive actions and explain what you did."
)

TOOLS = [
    write_file,
    read_file,
    list_files,
    delete_file,
    take_note,
    open_url,
    web_search,
    open_target,
]


def main() -> None:
    """Run the terminal chat loop."""
    try:
        with genai.Client() as client:
            config = types.GenerateContentConfig(
                tools=TOOLS,
                system_instruction=SYSTEM_INSTRUCTION,
            )
            chat = client.chats.create(model=MODEL_NAME, config=config)

            print("Gemini desktop agent. Type 'exit' to quit.")
            while True:
                user_input = input("You: ").strip()
                if user_input.lower() == "exit":
                    break

                if not user_input:
                    continue

                try:
                    response = chat.send_message(user_input)
                    print(f"Agent: {response.text or 'No response received.'}")
                except errors.APIError as error:
                    print(f"Agent: The Gemini API request failed: {error}")
    except ValueError as error:
        print(f"Agent: Could not start the Gemini client: {error}")


if __name__ == "__main__":
    main()
