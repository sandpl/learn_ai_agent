import unittest

from src.agent.llm import ChatMessage, DeepSeekAPIError, DeepSeekClient


class DeepSeekClientTests(unittest.TestCase):
    def test_chat_posts_openai_compatible_payload_and_returns_content(self):
        captured = {}

        def fake_post_json(url, headers, payload, timeout):
            captured["url"] = url
            captured["headers"] = headers
            captured["payload"] = payload
            captured["timeout"] = timeout
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "你好，我是 DeepSeek 助手。",
                        }
                    }
                ]
            }

        client = DeepSeekClient(
            api_key="test-key",
            base_url="https://api.deepseek.com/",
            model="deepseek-chat",
            post_json=fake_post_json,
            timeout=15,
        )

        result = client.chat(
            [
                ChatMessage(role="system", content="You are helpful."),
                ChatMessage(role="user", content="你好"),
            ]
        )

        self.assertEqual(result, "你好，我是 DeepSeek 助手。")
        self.assertEqual(captured["url"], "https://api.deepseek.com/chat/completions")
        self.assertEqual(captured["headers"]["Authorization"], "Bearer test-key")
        self.assertEqual(captured["headers"]["Content-Type"], "application/json")
        self.assertEqual(captured["payload"]["model"], "deepseek-chat")
        self.assertEqual(
            captured["payload"]["messages"],
            [
                {"role": "system", "content": "You are helpful."},
                {"role": "user", "content": "你好"},
            ],
        )
        self.assertEqual(captured["timeout"], 15)

    def test_chat_raises_clear_error_for_missing_assistant_content(self):
        def fake_post_json(url, headers, payload, timeout):
            return {"choices": []}

        client = DeepSeekClient(
            api_key="test-key",
            post_json=fake_post_json,
        )

        with self.assertRaisesRegex(DeepSeekAPIError, "assistant content"):
            client.chat([ChatMessage(role="user", content="hello")])


if __name__ == "__main__":
    unittest.main()
