from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable, Literal, Sequence


Role = Literal["system", "user", "assistant"]


class DeepSeekAPIError(RuntimeError):
    pass


@dataclass(frozen=True)
class ChatMessage:
    role: Role
    content: str

    def to_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


PostJson = Callable[[str, dict[str, str], dict[str, object], int], dict[str, object]]


class DeepSeekClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com",
        model: str = "deepseek-v4-flash",
        post_json: PostJson | None = None,
        timeout: int = 60,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.post_json = post_json or _post_json
        self.timeout = timeout

    def chat(
        self,
        messages: Sequence[ChatMessage],
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [message.to_dict() for message in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        data = self.post_json(
            f"{self.base_url}/chat/completions",
            headers,
            payload,
            self.timeout,
        )
        return _extract_assistant_content(data)


def _post_json(
    url: str,
    headers: dict[str, str],
    payload: dict[str, object],
    timeout: int,
) -> dict[str, object]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise DeepSeekAPIError(f"DeepSeek API returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise DeepSeekAPIError(f"DeepSeek API request failed: {exc.reason}") from exc

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DeepSeekAPIError("DeepSeek API returned invalid JSON.") from exc

    if not isinstance(parsed, dict):
        raise DeepSeekAPIError("DeepSeek API returned an unexpected response shape.")
    return parsed


def _extract_assistant_content(data: dict[str, object]) -> str:
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise DeepSeekAPIError("DeepSeek API response did not include assistant content.")

    first_choice = choices[0]
    if not isinstance(first_choice, dict):
        raise DeepSeekAPIError("DeepSeek API response did not include assistant content.")

    message = first_choice.get("message")
    if not isinstance(message, dict):
        raise DeepSeekAPIError("DeepSeek API response did not include assistant content.")

    content = message.get("content")
    if not isinstance(content, str) or not content:
        raise DeepSeekAPIError("DeepSeek API response did not include assistant content.")

    return content
