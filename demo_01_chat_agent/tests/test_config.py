import os
import tempfile
import unittest
from pathlib import Path

from src.agent.config import load_config


class ConfigTests(unittest.TestCase):
    def test_loads_deepseek_settings_from_env_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text(
                "\n".join(
                    [
                        "DEEPSEEK_API_KEY=test-key",
                        "DEEPSEEK_BASE_URL=https://api.deepseek.com/",
                        "DEEPSEEK_MODEL=deepseek-v4-flash",
                    ]
                ),
                encoding="utf-8",
            )

            config = load_config(env_file=env_file, environ={})

        self.assertEqual(config.api_key, "test-key")
        self.assertEqual(config.base_url, "https://api.deepseek.com")
        self.assertEqual(config.model, "deepseek-v4-flash")

    def test_environment_variables_override_env_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("DEEPSEEK_API_KEY=file-key\n", encoding="utf-8")

            config = load_config(
                env_file=env_file,
                environ={
                    "DEEPSEEK_API_KEY": "env-key",
                    "DEEPSEEK_MODEL": "deepseek-v4-flash",
                },
            )

        self.assertEqual(config.api_key, "env-key")

    def test_raises_clear_error_when_api_key_is_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text("", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "DEEPSEEK_API_KEY"):
                load_config(env_file=env_file, environ={})


if __name__ == "__main__":
    unittest.main()
