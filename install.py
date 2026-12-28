#!/usr/bin/env python3
"""Interactive per-user Louis installer (Python 3.10+)."""
import getpass
import os
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".env"
VENV = ROOT / ".venv"
WINDOWS = os.name == "nt"
PY = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")

def run(*args):
    subprocess.run([str(a) for a in args], check=True)

def configure():
    values = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                values[k.strip()] = v.strip()
    print("Paste API keys when prompted (hidden). Enter skips or keeps the existing value.")
    for key, label in [
        ("OLLAMA_API_KEYS", "Ollama Cloud key (primary)"),
        ("OPENROUTER_API_KEYS", "OpenRouter key(s), comma-separated (fallback)"),
        ("TAVILY_API_KEY", "Tavily search key (optional)"),
        ("GOOGLE_API_KEY", "Google Custom Search API key (optional)"),
        ("GOOGLE_CSE_ID", "Google Custom Search engine ID (optional)"),
    ]:
        value = getpass.getpass(label + ": ").strip()
        if value:
            values[key] = value
    for key, value in {
        "OLLAMA_MODEL": "qwen3-coder:480b-cloud",
        "CODER_MODEL": "qwen3-coder:480b-cloud",
        "PLANNER_MODEL": "deepseek-v4.1-flash:1214-cloud",
        "GENERAL_MODEL": "deepseek-v4.1-flash:1214-cloud",
        "VISION_MODEL": "deepseek-v4.1-flash:1214-cloud",
        "LOUIS_WS_PORT": "7865",
    }.items():
        old_defaults = {
            "OLLAMA_MODEL": {"qwen3-coder:480b"},
            "CODER_MODEL": {"qwen3-coder:480b"},
            "PLANNER_MODEL": {"nemotron-3-super"},
            "GENERAL_MODEL": {"gemma4:31b"},
            "VISION_MODEL": {"meta-llama/llama-3.2-11b-vision-instruct:free"},
        }
        if key not in values or values[key] in old_defaults.get(key, set()):
            values[key] = value
    fd = os.open(ENV, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        for key, value in values.items():
            f.write(key + "=" + value + "\n")
    if not values.get("OLLAMA_API_KEYS") and not values.get("OLLAMA_API_KEY") and not values.get("OPENROUTER_API_KEYS") and not values.get("OPENROUTER_API_KEY"):
        print("Warning: configure a provider key before using cloud models.")

def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    if not PY.exists():
        venv.EnvBuilder(with_pip=True).create(VENV)
    run(PY, "-m", "pip", "install", "rich", "websockets")
    configure()
    if WINDOWS:
        # Use the user's actual PowerShell profile, not a hard-coded username.
        print("Run setup_windows.ps1 to register the PowerShell command.")
    else:
        bindir = Path.home() / ".local/bin"
        bindir.mkdir(parents=True, exist_ok=True)
        import shlex
        wrapper = bindir / "louis"
        wrapper.write_text("#!/usr/bin/env bash\nexec " + shlex.quote(str(PY)) + " " + shlex.quote(str(ROOT / "louis.py")) + ' "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)
        print("Command installed at", wrapper, "(add ~/.local/bin to PATH if needed).")
    print("Core installation complete. Browser extension: load louis-chrome-extension as unpacked.")
if __name__ == "__main__":
    main()
