from __future__ import annotations

from src.agent.config import load_config
from src.agent.llm import ChatMessage, DeepSeekAPIError, DeepSeekClient
from src.agent.prompts import SYSTEM_PROMPT


def main() -> None:
    try:
        config = load_config()
    except ValueError as exc:
        print(f"Config error: {exc}")
        return

    client = DeepSeekClient(
        api_key=config.api_key,
        base_url=config.base_url,
        model=config.model,
    )
    messages = [ChatMessage(role="system", content=SYSTEM_PROMPT)]

    print("Demo 01 Chat Agent. Type /exit or /quit to leave.")
    while True:
        try:
            user_input = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue
        if user_input in {"/exit", "/quit"}:
            break

        messages.append(ChatMessage(role="user", content=user_input))
        try:
            answer = client.chat(messages)
        except DeepSeekAPIError as exc:
            print(f"agent error> {exc}")
            messages.pop()
            continue

        messages.append(ChatMessage(role="assistant", content=answer))
        print(f"agent> {answer}")


if __name__ == "__main__":
    main()
