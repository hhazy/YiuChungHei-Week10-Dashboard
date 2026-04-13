import json
import os
from pathlib import Path
import requests


class SimpleLocalAgent:
    """A simple local agent module used by Streamlit."""

    MODE_TEMPERATURE_MAP = {
        "Balanced": 0.5,
        "Creative": 0.8,
        "Precise": 0.2,
    }

    def get_modes(self) -> list[str]:
        return list(self.MODE_TEMPERATURE_MAP.keys())

    def mode_to_temperature(self, mode: str) -> float:
        return self.MODE_TEMPERATURE_MAP.get(mode, 0.5)

    def process(self, query: str, mode: str, temperature: float) -> str:
        cleaned_query = query.strip()
        if not cleaned_query:
            raise ValueError("Query cannot be empty.")

        if not 0.0 <= temperature <= 1.0:
            raise ValueError("Temperature must be between 0.0 and 1.0.")

        api_key, api_base, model = self._get_deepseek_config()
        system_prompt = self._style_for_mode(mode)
        payload = {
            "model": model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": cleaned_query},
            ],
        }

        body = self._send_request(api_key, api_base, payload)

        try:
            parsed = json.loads(body)
            return parsed["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, json.JSONDecodeError) as parse_error:
            raise RuntimeError("DeepSeek API returned an unexpected response format.") from parse_error

    def _send_request(self, api_key: str, api_base: str, payload: dict) -> str:
        endpoint = f"{api_base.rstrip('/')}/v1/chat/completions"
        self._clear_proxy_env()

        session = requests.Session()
        session.trust_env = False

        try:
            response = session.post(
                endpoint,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                },
                data=json.dumps(payload),
                proxies={"http": None, "https": None},
                timeout=60,
            )
        except requests.RequestException as request_error:
            raise RuntimeError(
                f"Cannot reach DeepSeek API: {request_error}"
            ) from request_error

        if response.status_code >= 400:
            raise RuntimeError(
                f"DeepSeek API request failed ({response.status_code}): {response.text}"
            )

        return response.text

    def _clear_proxy_env(self) -> None:
        proxy_keys = [
            "HTTP_PROXY",
            "HTTPS_PROXY",
            "ALL_PROXY",
            "http_proxy",
            "https_proxy",
            "all_proxy",
            "GIT_HTTP_PROXY",
            "GIT_HTTPS_PROXY",
            "SOCKS_PROXY",
            "SOCKS5_PROXY",
            "socks_proxy",
            "socks5_proxy",
        ]
        for key in proxy_keys:
            os.environ.pop(key, None)

    def _style_for_mode(self, mode: str) -> str:
        if mode == "Creative":
            return "You are a creative assistant. Provide ideas and alternatives."
        if mode == "Precise":
            return "You are a precise assistant. Give direct and concise answers."
        if mode == "Custom":
            return "You are a helpful assistant. Follow user intent carefully."
        return "You are a balanced assistant. Be clear and practical."

    def _get_deepseek_config(self) -> tuple[str, str, str]:
        env_values = self._read_env_file()
        api_key = os.getenv("DEEPSEEK_API_KEY") or env_values.get("DEEPSEEK_API_KEY")
        api_base = os.getenv("DEEPSEEK_API_BASE") or env_values.get(
            "DEEPSEEK_API_BASE", "https://api.deepseek.com"
        )
        model = os.getenv("DEEPSEEK_MODEL") or env_values.get(
            "DEEPSEEK_MODEL", "deepseek-chat"
        )

        if not api_key:
            raise RuntimeError(
                "Missing DEEPSEEK_API_KEY. Add it to environment or .env file."
            )

        return api_key, api_base, model

    def _read_env_file(self) -> dict[str, str]:
        env_path = Path(__file__).with_name(".env")
        values = {}
        if not env_path.exists():
            return values

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
        return values
