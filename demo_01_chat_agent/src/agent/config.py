from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, MutableMapping


DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    base_url: str = DEFAULT_BASE_URL
    model: str = DEFAULT_MODEL


def load_config(
    env_file: str | Path = ".env",
    environ: Mapping[str, str] | None = None,
) -> AppConfig:
    values = _load_env_file(Path(env_file))
    env = os.environ if environ is None else environ

    api_key = _get_setting("DEEPSEEK_API_KEY", values, env)
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is required. Set it in .env or the environment.")

    base_url = _get_setting("DEEPSEEK_BASE_URL", values, env) or DEFAULT_BASE_URL
    model = _get_setting("DEEPSEEK_MODEL", values, env) or DEFAULT_MODEL

    return AppConfig(
        api_key=api_key,
        base_url=base_url.rstrip("/"),
        model=model,
    )


def _get_setting(
    key: str,
    file_values: Mapping[str, str],
    environ: Mapping[str, str],
) -> str | None:
    value = environ.get(key)
    if value:
        return value.strip()
    value = file_values.get(key)
    if value:
        return value.strip()
    return None


def _load_env_file(path: Path) -> MutableMapping[str, str]:
    values: MutableMapping[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
    return values
