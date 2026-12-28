#!/usr/bin/env python3
"""Fast, interactive Louis installer with API-key verification (Python 3.10+)."""
import os
from pathlib import Path
import subprocess
import sys
import urllib.error
import urllib.request
import venv

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".env"
VENV = ROOT / ".venv"
WINDOWS = os.name == "nt"
PY = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


def run(*args):
    subprocess.run([str(a) for a in args], check=True)


def clean_api_key(key):
    """Normalize pasted credentials without displaying them."""
    key = key.strip().strip("'\\\"")
    if key.lower().startswith("bearer "):
        key = key[7:].strip()
    return key


def test_api_key(provider, key):
    """Fast auth-only check. Never print or return the secret."""
    key = clean_api_key(key)
    if not key:
        return False, "Empty key"
    if provider == "Ollama Cloud":
        url = "https://ollama.com/api/tags"
    else:
        url = "https://openrouter.ai/api/v1/auth/key"
    request = urllib.request.Request(
        url,
        headers={"Authorization": "Bearer " + key, "User-Agent": "Louis-CLI"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            if 200 <= response.status < 300:
                return True, "Connected"
            return False, "Provider returned HTTP " + str(response.status)
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            return False, "Key rejected (HTTP " + str(exc.code) + ")"
        if exc.code == 429:
            return False, "Provider rate-limited the check; try again shortly"
        return False, "Provider returned HTTP " + str(exc.code)
    except Exception as exc:
        if isinstance(exc, (TimeoutError,)):
            return False, "Connection timed out"
        return False, "Network check failed (" + type(exc).__name__ + ")"


def read_env():
    values = {}
    if ENV.exists():
        for line in ENV.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip("'\\\"")
    return values


def configure():
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from prompt_toolkit import prompt as terminal_prompt

    console = Console()

    def ask_secret(label, default=""):
        """Hidden input with terminal paste support (Windows Terminal: Ctrl+Shift+V)."""
        try:
            return terminal_prompt(label + ": ", is_password=True, default=default).strip()
        except (EOFError, KeyboardInterrupt):
            raise
        except Exception:
            import getpass
            return getpass.getpass(label + ": ").strip()
    values = read_env()
    console.print()
    console.print(Panel.fit(
        "[bold bright_cyan]LOUIS[/bold bright_cyan]  [bold white]QUICK CONNECT[/bold white]\n"
        "[white]Connect your AI providers[/white]\n"
        "[dim]Keys stay on this device in .env. They are hidden while you type or paste.[/dim]",
        border_style="bright_cyan",
        padding=(1, 3),
        title="[bold]SETUP[/bold]",
    ))
    console.print("[dim]Paste tip: Windows Terminal uses Ctrl+Shift+V (or right-click). "
                  "In other terminals, use that terminal's Paste command.[/dim]")

    results = Table(box=box.SIMPLE, show_header=True, header_style="bold")
    results.add_column("Provider", style="white")
    results.add_column("Connection status")

    for env_name, provider, legacy_name in [
        ("OLLAMA_API_KEYS", "Ollama Cloud", "OLLAMA_API_KEY"),
        ("OPENROUTER_API_KEYS", "OpenRouter", "OPENROUTER_API_KEY"),
    ]:
        old_value = values.get(env_name) or values.get(legacy_name, "")
        console.print()
        console.print(Panel(
            "[bold]" + provider + "[/bold]\n"
            "[dim]Paste one key. For key rotation, separate keys with commas.\n"
            "Press Enter to keep the saved key, or leave blank to skip.[/dim]",
            border_style="grey50",
            padding=(0, 2),
        ))
        try:
            entered = ask_secret("  API key", default="")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]Setup cancelled at key entry.[/yellow]")
            raise SystemExit(1)
        candidate = entered or old_value
        if not candidate:
            results.add_row(provider, "[yellow]Skipped — can add later[/yellow]")
            continue

        keys = [clean_api_key(item) for item in candidate.split(",")]
        keys = [item for item in keys if item]
        valid = []
        statuses = []
        for index, key in enumerate(keys, start=1):
            with console.status("[cyan]Checking " + provider + " key " + str(index) + "...[/cyan]", spinner="dots"):
                ok, message = test_api_key(provider, key)
            if ok:
                valid.append(key)
                statuses.append("key " + str(index) + ": valid")
            else:
                statuses.append("key " + str(index) + ": " + message)
        if valid:
            values[env_name] = ",".join(valid)
            values.pop(legacy_name, None)
            results.add_row(provider, "[green]Key accepted[/green]  " + "; ".join(statuses))
        else:
            results.add_row(provider, "[red]Not verified[/red]  " + "; ".join(statuses))
            console.print("[yellow]The previous saved value, if any, was left unchanged.[/yellow]")

    console.print()
    console.print("[bold]Optional search services[/bold] [dim](not required for chat)[/dim]")
    for key, label in [
        ("TAVILY_API_KEY", "Tavily search key"),
        ("GOOGLE_API_KEY", "Google Custom Search API key"),
        ("GOOGLE_CSE_ID", "Google Search engine ID"),
    ]:
        try:
            if key.endswith("API_KEY"):
                value = ask_secret("  " + label, default="")
            else:
                value = terminal_prompt("  " + label + ": ", default="").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]Optional settings skipped.[/yellow]")
            break
        if value:
            values[key] = value

    free_first = bool(values.get("OPENROUTER_API_KEYS") or values.get("OPENROUTER_API_KEY"))
    auto_model = "openrouter/free" if free_first else "qwen3-coder:480b-cloud"
    defaults = {
        "OLLAMA_MODEL": "qwen3-coder:480b-cloud",
        "CODER_MODEL": auto_model,
        "PLANNER_MODEL": auto_model,
        "GENERAL_MODEL": auto_model,
        "VISION_MODEL": auto_model,
        "LOUIS_WS_PORT": "7865",
    }
    old_defaults = {
        "OLLAMA_MODEL": {"qwen3-coder:480b"},
        "CODER_MODEL": {"qwen3-coder:480b", "qwen3-coder:480b-cloud"},
        "PLANNER_MODEL": {"nemotron-3-super", "deepseek-v4.1-flash:1214-cloud"},
        "GENERAL_MODEL": {"gemma4:31b", "deepseek-v4.1-flash:1214-cloud"},
        "VISION_MODEL": {"meta-llama/llama-3.2-11b-vision-instruct:free", "deepseek-v4.1-flash:1214-cloud"},
    }
    for key, value in defaults.items():
        if key not in values or values[key] in old_defaults.get(key, set()):
            values[key] = value

    fd = os.open(ENV, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as env_file:
        for key, value in values.items():
            env_file.write(key + "=" + value + "\n")

    console.print()
    console.print(results)
    has_provider = bool(
        values.get("OLLAMA_API_KEYS") or values.get("OLLAMA_API_KEY")
        or values.get("OPENROUTER_API_KEYS") or values.get("OPENROUTER_API_KEY")
    )
    if has_provider:
        console.print(Panel("[bold green]Provider configuration saved.[/bold green]\n"
                            "[dim]You can start Louis. Keys were not printed or logged. This quick check verifies authentication, not model access or account credits.[/dim]",
                            border_style="green"))
    else:
        console.print(Panel("[yellow]No provider key configured yet.[/yellow]\n"
                            "[dim]Louis installs successfully, but hosted AI requests need a valid provider key.[/dim]",
                            border_style="yellow"))


def main():
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")

    # The setup script may start this file with system Python. Install packages
    # into the app venv, then relaunch this file with that venv's interpreter
    # before importing Rich or running the interactive key wizard.
    configure_only = "--configure-only" in sys.argv
    if "--venv-run" not in sys.argv:
        if not PY.exists():
            venv.EnvBuilder(with_pip=True).create(VENV)
        if not configure_only:
            run(PY, "-m", "pip", "install", "rich", "websockets", "prompt-toolkit")
        run(PY, Path(__file__).resolve(), "--venv-run",
            *(["--configure-only"] if configure_only else []))
        return

    configure()
    if configure_only:
        print("Provider settings updated. Start Louis with: louis")
        return
    if WINDOWS:
        print("Windows launcher is registered by setup_windows.ps1.")
    else:
        bindir = Path.home() / ".local/bin"
        bindir.mkdir(parents=True, exist_ok=True)
        import shlex
        wrapper = bindir / "louis"
        wrapper.write_text(
            "#!/usr/bin/env bash\nexec " + shlex.quote(str(PY)) + " "
            + shlex.quote(str(ROOT / "louis.py")) + ' "$@"\n',
            encoding="utf-8",
        )
        wrapper.chmod(0o755)
        setup_wrapper = bindir / "louis-setup"
        setup_wrapper.write_text(
            "#!/usr/bin/env bash\nexec " + shlex.quote(str(PY)) + " "
            + shlex.quote(str(ROOT / "install.py")) + ' --venv-run --configure-only "$@"\n',
            encoding="utf-8",
        )
        setup_wrapper.chmod(0o755)
        print("Commands installed:", wrapper, "and", setup_wrapper)
    print("Core installation complete. Browser extension: load louis-chrome-extension as unpacked.")


if __name__ == "__main__":
    main()
