"""Check configured Ollama Cloud and OpenRouter keys without embedding secrets.

Set OLLAMA_API_KEYS and/or OPENROUTER_API_KEYS in your environment.
Each variable accepts comma-separated credentials. Do not commit .env files.
"""
import json
import os
import urllib.error
import urllib.request

def load_local_env():
    """Read the repository-root .env without adding a dotenv dependency."""
    env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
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

OLLAMA_KEYS = [
    item.strip() for item in os.getenv("OLLAMA_API_KEYS", "").split(",") if item.strip()
]
OPENROUTER_KEYS = [
    item.strip() for item in os.getenv("OPENROUTER_API_KEYS", "").split(",") if item.strip()
]

OLLAMA_URL = "https://ollama.com/api/chat"
OLLAMA_MODEL = os.getenv("OLLAMA_TEST_MODEL", "qwen3-coder:30b")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = os.getenv("OPENROUTER_TEST_MODEL", "google/gemma-4-31b-it:free")
MESSAGES = [{"role": "user", "content": "Reply with OK."}]


def post(url, headers, payload, timeout=30):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, None
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except Exception as exc:
        return None, type(exc).__name__


def check(provider, key, index, url, model):
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    if provider == "OpenRouter":
        headers.update({
            "HTTP-Referer": "https://github.com/anonyemichael/Louis-Code-and-Browser-Extension",
            "X-Title": "Louis CLI credential check",
        })

    payload = {"model": model, "messages": MESSAGES, "stream": False}
    print(f"{provider} key #{index}: ", end="", flush=True)
    status, error = post(url, headers, payload)
    if status is not None and 200 <= status < 300:
        print(f"accepted (HTTP {status})")
    elif status in (401, 403):
        print(f"authentication/permission rejected (HTTP {status})")
    elif status is not None:
        print(f"request returned HTTP {status}; check model availability and account limits")
    else:
        print(f"network error ({error})")


def main():
    total = len(OLLAMA_KEYS) + len(OPENROUTER_KEYS)
    if not total:
        print("No credentials configured. Set OLLAMA_API_KEYS and/or OPENROUTER_API_KEYS.")
        return 2

    for index, key in enumerate(OLLAMA_KEYS, start=1):
        check("Ollama", key, index, OLLAMA_URL, OLLAMA_MODEL)
    for index, key in enumerate(OPENROUTER_KEYS, start=1):
        check("OpenRouter", key, index, OPENROUTER_URL, OPENROUTER_MODEL)

    print("Finished. Credentials and response bodies were not printed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
