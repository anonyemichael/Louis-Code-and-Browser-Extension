# Louis Code & Browser Extension

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey)
![Browser](https://img.shields.io/badge/browser-Chromium%20extension-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

Louis is a local, terminal-based AI assistant with an optional Chromium browser extension. It combines model routing, local workspace tools, web research, and browser interaction through a WebSocket bridge.

The repository includes setup scripts for Windows PowerShell and Kali/Debian-based Linux. The installer creates an isolated Python environment, installs the core Python packages, and interactively configures provider credentials.

> **Important:** Louis can run commands and interact with browser pages when those tools are used. Review actions before approving them, use it only on systems and websites you are authorized to access, and never expose the local browser bridge to untrusted networks.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
  - [Windows](#windows)
  - [Kali Linux / Debian](#kali-linux--debian)
- [API keys and model configuration](#api-keys-and-model-configuration)
- [Browser extension setup](#browser-extension-setup)
- [Using Louis](#using-louis)
- [Updating and uninstalling](#updating-and-uninstalling)
- [Troubleshooting](#troubleshooting)
- [Project structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Model routing:** Separate model assignments for coding, planning, general questions, and vision.
- **Provider support:** Ollama-hosted models and OpenRouter fallback, with optional key rotation where configured.
- **Workspace tools:** Read and write files, list directories, and run local shell commands.
- **Web research:** Search and retrieve web content using the configured search providers.
- **Browser automation:** Optional Chrome/Chromium extension connected to the Python process over a local WebSocket.
- **Interactive terminal:** Rich terminal output, session history, model selection, and slash commands.
- **Meeting notes and slide capture:** Tools for capturing available meeting captions and presentation slides in supported browser sessions.
- **Cross-platform setup:** Windows PowerShell and Kali/Debian installation scripts.

Actual model availability, API limits, and optional provider features depend on the accounts and services you configure.

## How it works

Louis has two main parts:

1. **Python CLI:** Runs locally, routes requests to configured models, and provides the local tools.
2. **Browser extension (optional):** A Manifest V3 Chromium extension that communicates with the local WebSocket bridge. It can provide page context and perform supported page interactions after you explicitly load and enable it.

The default WebSocket port is `7865`. Keep the bridge local and do not forward or expose this port publicly.

## Requirements

- Windows 10/11 or a compatible Linux distribution.
- Git is needed for the Kali/Debian clone-and-update workflow; it is **not required** by the Windows one-command installer.
- Python **3.10 or newer**.
- Internet access for installation and hosted model/API use.
- A supported Chromium-based browser if you want browser automation.
- A supported model-provider API key for hosted AI inference. You can install Louis first and add a key later; hosted AI requests will not work until a valid provider key is configured.

The Windows setup script can install Python 3.12 through `winget` if a suitable Python version is not detected. The Linux setup script can install Python and virtual-environment support through `apt` on Debian-based systems. These system package steps may request administrator privileges.

## Installation

### Windows

**One-command installation — no Git, folder navigation, or administrator access required.**

Open PowerShell (it is fine if it starts in `C:\Windows\System32`) and paste this single line:

```powershell
irm https://raw.githubusercontent.com/anonyemichael/Louis-Code-and-Browser-Extension/main/setup_windows.ps1 | iex
```

The installer downloads the latest Louis source directly from GitHub, checks for Python 3.10+, installs Python 3.12 through `winget` if needed, creates an isolated environment, installs dependencies, and opens the API-key setup screen. It places the application in:

```text
%LOCALAPPDATA%\Louis
```

It also creates `louis` and `louis-setup` commands and adds their folder to your **Windows user PATH**, so both work from any directory in PowerShell or Command Prompt. No permanent execution-policy change is made. Open a new terminal after installation so other applications receive the updated PATH.

To update Louis later, paste the same one-line command again. Your existing `.env` configuration and virtual environment are retained.

### Kali Linux / Debian

Open a terminal in any directory and paste this block. It clones into your home folder and configures the `louis` command for future Bash terminals:

```bash
repo="$HOME/Louis-Code-and-Browser-Extension"
if [ ! -d "$repo/.git" ]; then
  if [ -e "$repo" ]; then echo "Folder already exists and is not a Git repository: $repo"; exit 1; fi
  git clone https://github.com/anonyemichael/Louis-Code-and-Browser-Extension.git "$repo" || exit 1
fi
cd "$repo" || exit 1
bash setup_kali.sh
```

Open a new terminal, then launch Louis:

```bash
louis
```

The installer adds `~/.local/bin` to `~/.bashrc` automatically; opening a new terminal loads it.

### What the installer does

The Windows installer downloads the latest source directly (Git is not required), installs into `%LOCALAPPDATA%\\Louis`, creates an isolated `.venv`, installs the core Python dependencies, prompts for provider keys, and registers a launcher in the Windows user PATH. The Kali/Debian installer uses the cloned project directory and creates a user-level launcher.

During setup, **Louis Quick Connect** accepts pasted provider keys in hidden, paste-enabled terminal inputs. In Windows Terminal, use **Ctrl+Shift+V** or right-click to paste; in other terminals, use that terminal's paste shortcut. The redesigned setup screen separates each provider, explains what Enter does, and shows connection results without revealing the key. The check confirms authentication only—it does not test model availability, inference, account credits, or billing. Optional search credentials can be skipped.

**Add or replace keys later:** open a new terminal and run `louis-setup` from any folder. This reopens Quick Connect without reinstalling Louis. Paste a replacement key at the relevant provider prompt, then press Enter. To keep an existing key, leave the field empty and press Enter. Keys are stored in the local `.env` file; never paste them into chat or commit that file.

The browser extension is **not silently installed**. You must load it yourself in your browser; see [Browser extension setup](#browser-extension-setup).

## API keys and model configuration

During installation, Louis prompts for the following values:

| Variable | Purpose | Required? |
| --- | --- | --- |
| `OLLAMA_API_KEYS` | Ollama Cloud key(s); comma-separated values can be used for key rotation | One provider key is required for hosted inference |
| `OPENROUTER_API_KEYS` | Optional OpenRouter fallback key(s) | Optional |
| `TAVILY_API_KEY` | Tavily web search | Optional |
| `GOOGLE_API_KEY` | Google Custom Search API key | Optional |
| `GOOGLE_CSE_ID` | Google Programmable Search Engine ID; used with the Google API key | Optional |

At the provider-key prompts, paste a key into the hidden input. Louis checks Ollama Cloud and OpenRouter authentication using a short timeout; it does not print the key. You can paste comma-separated keys for rotation. Only keys that pass the authentication check are saved. If none pass, an existing saved value is left unchanged. Press **Enter** to reuse and recheck an existing provider key, or skip when no saved key exists. Optional search credentials are saved when entered but are not verified by this setup screen. You can edit the generated `.env` file later.

### Default model assignments

**Free-first routing:** when an OpenRouter key is configured, Louis starts with role-specific OpenRouter free-model fallback chains. The chains contain only models marked `:free`; no paid model is appended. If that route is unavailable, Louis can try the configured Ollama provider. Without an OpenRouter key, Louis starts with Ollama.

| Role | Automatic route |
| --- | --- |
| Coding | OpenRouter free coding chain |
| Planning | OpenRouter free reasoning chain |
| General | OpenRouter free general chain |
| Vision | OpenRouter free vision chain |

Free-model availability and rate limits can change. See the [OpenRouter model catalogue](https://openrouter.ai/models) and [fallback documentation](https://openrouter.ai/docs/guides/routing/model-fallbacks).

Use `/model` to choose a model manually and `/auto` to restore automatic routing.

### Protect your credentials

- Keep `.env` private. It contains API credentials in plain text.
- Do not commit, upload, screenshot, or share your `.env` file.
- The repository's `.gitignore` excludes `.env` and the virtual environment.
- On Unix-like systems, the installer creates `.env` with owner-only file permissions.
- If a key is exposed, revoke it with its provider and create a replacement.

## Browser extension setup

After installing Louis:

1. Open `chrome://extensions` in Chrome, or the equivalent extensions page in your Chromium-based browser.
2. Turn on **Developer mode**.
3. Select **Load unpacked**.
4. Choose the repository's `louis-chrome-extension` folder.
5. Start Louis and enter `/browser` to start the local browser bridge.
6. Follow the connection instructions shown by Louis and approve browser permissions as required.

The extension requires manual browser approval by design. Do not install unpacked extensions from sources you do not trust. Browser interaction should be used only with pages and accounts you are authorized to access.

## Using Louis

Start the interactive assistant:

```bash
louis
```

You can also pass an initial request:

```bash
louis "summarize the Python files in this project"
```

To start the browser bridge from the Louis prompt:

```text
/browser
```

Example requests after the bridge is connected:

```text
Open the documentation page and summarize its main sections.
Read the visible page content in the active tab.
```

### Interactive commands

| Command | Description |
| --- | --- |
| `/model` | Select a model and set a specific model for the session |
| `/auto` | Re-enable automatic model routing |
| `/agents` | Show current agent model assignments |
| `/browser` | Start the local WebSocket browser bridge |
| `/history` | Browse previous sessions |
| `/resume` | Resume a previous session |
| `/save` | Save the current session |
| `/clear` | Start a fresh conversation |
| `/pwd` | Show the current working directory |
| `/exit`, `/quit` | Save and exit |

## Updating and uninstalling

### Update

**Windows:** Run the same one-line PowerShell command from the [Windows installation section](#windows). It downloads the latest version and keeps your existing `.env` configuration. To change keys only, run `louis-setup`.

**Kali Linux / Debian:** From the cloned repository, run:

```bash
git pull
bash setup_kali.sh
```

The setup prompts let you recheck existing provider keys or enter replacements. After installation, run `louis-setup` to reopen the key wizard without reinstalling. Back up your local `.env` file before making manual configuration changes.

### Uninstall

**Windows:** Remove `%LOCALAPPDATA%\\Louis` and remove its `bin` entry from your Windows user PATH.

**Linux:** Delete the `~/.local/bin/louis` launcher and the cloned project folder.

Remove the unpacked Louis extension from your browser's extensions page. Back up `.env` first if you want to keep your API settings.

Keep a secure copy of any configuration you want to retain before deleting the project folder.

## Troubleshooting

- **`louis` is not recognized (Windows):** Open a new terminal after installation. Confirm `%LOCALAPPDATA%\\Louis\\bin` is present in your Windows user PATH and that `louis.cmd` exists there.
- **`louis: command not found` (Linux):** Open a new Bash terminal so the installer-added `~/.local/bin` PATH entry is loaded. If you use another shell, add `export PATH="$HOME/.local/bin:$PATH"` to that shell's startup file.
- **Python version error:** Install Python 3.10 or newer, then rerun the setup script. On Windows, ensure `winget` is available if you want the installer to install Python automatically.
- **Virtual environment or pip error:** On Debian/Kali, ensure `python3-venv` and `python3-pip` are installed.
- **OpenRouter says “Missing Authentication header”:** Run `louis-setup`, re-enter the OpenRouter key without the word `Bearer`, and restart Louis. Both `OPENROUTER_API_KEYS` and legacy `OPENROUTER_API_KEY` are supported.
- **No model response:** Check that at least one provider key is configured in `.env`, that the key is valid, and that the selected model is available to your account.
- **Browser does not connect:** Confirm Louis is running, start `/browser`, check that the extension is enabled, and verify that the local bridge port is not being blocked.
- **Search provider unavailable:** Search integrations are optional. Check the corresponding key and provider account limits.

## Project structure

```text
Louis-Code-and-Browser-Extension/
├── louis.py                    # Main CLI, model routing, and agent tools
├── web_tools.py                # Web search and page-content extraction
├── browser_server.py           # Local WebSocket bridge
├── install.py                  # Cross-platform Python environment and key setup
├── setup_windows.ps1           # One-command Windows installer and user PATH registration
├── setup_kali.sh               # Kali/Debian setup
├── .env.template               # Example environment configuration
└── louis-chrome-extension/     # Chromium Manifest V3 extension
```

## Contributing

Contributions and bug reports are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes.
4. Document new configuration options or commands.
5. Open a pull request describing the change and how it was tested.

Do not include API keys, personal session data, or other secrets in commits or issue reports.

## License

This project is licensed under the [MIT License](LICENSE).

## Author

**Anonye Michael Ayinterima**

- GitHub: [@anonyemichael](https://github.com/anonyemichael)
- LinkedIn: [Anonye Michael](https://www.linkedin.com/in/anonye-michael-39112437b)
