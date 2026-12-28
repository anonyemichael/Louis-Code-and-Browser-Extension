"""Safely test Ollama Cloud credentials supplied through environment variables.

Set OLLAMA_API_KEYS (comma-separated) or OLLAMA_API_KEY before running.
Never place API credentials directly in this file.
"""
import os
import requests

def load_local_env():
    """Read this repository's .env without adding a dotenv dependency."""
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.isfile(env_file):
        return
    with open(env_file, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            os.environ.setdefault(name.strip(), value.strip().strip("\\"'"))


load_local_env()

BASE_URL = "https://ollama.com"
MODEL = os.getenv("OLLAMA_TEST_MODEL", "qwen3-coder:30b")
KEYS = [
    value.strip()
    for value in (os.getenv("OLLAMA_API_KEYS") or os.getenv("OLLAMA_API_KEY") or "").split(",")
    if value.strip()
]


def check_key(key, number):
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    messages = [{"role": "user", "content": "Reply with OK."}]

    tests = [
        ("/api/chat", {"model": MODEL, "messages": messages, "stream": False}),
        ("/v1/chat/completions", {"model": MODEL, "messages": messages, "stream": False}),
    ]

    for endpoint, payload in tests:
        print(f"Key #{number}: testing {endpoint} ...", end=" ", flush=True)
        try:
            response = requests.post(
                BASE_URL + endpoint, json=payload, headers=headers, timeout=30
            )
            if response.ok:
                print(f"accepted (HTTP {response.status_code})")
            elif response.status_code in (401, 403):
                print(f"authentication/permission rejected (HTTP {response.status_code})")
            else:
                print(f"request returned HTTP {response.status_code}")
        except requests.RequestException as exc:
            print(f"network error ({type(exc).__name__})")


def main():
    if not KEYS:
        print("No Ollama key configured. Set OLLAMA_API_KEYS or OLLAMA_API_KEY.")
        return 2

    for index, key in enumerate(KEYS, start=1):
        check_key(key, index)

    print("Finished. Credentials were not printed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
