from openai import OpenAI
import tiktoken
import os
from rich import print


# ------------------------ TOKEN COUNTER ------------------------ #
def num_tokens_from_messages(messages, model="gpt-4o-mini"):
    try:
        encoding = tiktoken.encoding_for_model(model)
    except Exception:
        encoding = tiktoken.get_encoding("cl100k_base")

    num_tokens = 0
    for message in messages:
        num_tokens += 4
        for key, value in message.items():
            if isinstance(value, str):
                num_tokens += len(encoding.encode(value))
            if key == "name":
                num_tokens -= 1

    num_tokens += 2
    return num_tokens


# ------------------------ MANAGER ------------------------ #
class OpenAiManager:
    def __init__(self):
        self.chat_history = []

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            exit("Ooops! You forgot to set OPENAI_API_KEY in your environment!")

        self.client = OpenAI(api_key=api_key)


    # -------------------------------- SIMPLE CHAT -------------------------------- #
    def chat(self, prompt=""):
        if not prompt:
            print("[red]No input!")
            return

        chat_question = [
            {"role": "user", "content": prompt}
        ]

        print("[yellow]Asking ChatGPT...")

        completion = self.client.responses.create(
            model="gpt-4o-mini",
            input=chat_question
        )

        answer = completion.output_text
        print(f"[green]\n{answer}\n")
        return answer


    # -------------------------------- CHAT WITH HISTORY -------------------------------- #
    def chat_with_history(self, prompt=""):
        if not prompt:
            print("[red]No input!")
            return

        # Add new user msg
        self.chat_history.append({"role": "user", "content": prompt})

        print(f"[coral]Token length: {num_tokens_from_messages(self.chat_history)}")

        while num_tokens_from_messages(self.chat_history) > 8000:
            self.chat_history.pop(1)
            print("[red]Old message removed to fit token limit")

        print("[yellow]Asking ChatGPT with history...")

        completion = self.client.responses.create(
            model="gpt-4o-mini",
            input=self.chat_history
        )

        answer = completion.output_text

        # Save assistant response
        self.chat_history.append({"role": "assistant", "content": answer})

        print(f"[green]\n{answer}\n")
        return answer


    def save_chat_history(self, filename):
        try:
            with open(filename, "w", encoding="utf-8") as file:
                for message in self.chat_history:
                    role = message.get("role", "unknown")
                    content = message.get("content", "")
                    file.write(f"[{role.upper()}] {content}\n")
            print(f"[green]Chat history saved to {filename} ✅")
        except Exception as e:
            print(f"[red]Failed to save chat history: {e}")


# ========================= MAIN LOOP ========================= #

if __name__ == "__main__":
    openai_manager = OpenAiManager()

    # Quick test
    openai_manager.chat("Hey ChatGPT, what is 2 + 2? Answer like Yoda.")

    # Initial history setup
    FIRST_SYSTEM_MESSAGE = {
        "role": "system",
        "content": "Act like Jack Sparrow."
    }
    FIRST_USER_MESSAGE = {
        "role": "user",
        "content": "Ahoy! Who are ye and how did ye get here?"
    }

    openai_manager.chat_history.append(FIRST_SYSTEM_MESSAGE)
    openai_manager.chat_history.append(FIRST_USER_MESSAGE)

    while True:
        new_prompt = input("\n\nNext question for Jack Sparrow:\n> ")
        openai_manager.chat_with_history(new_prompt)

