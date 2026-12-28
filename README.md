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
- Git installed and available in your terminal.
- Python **3.10 or newer**.
- Internet access for installation and hosted model/API use.
- A supported Chromium-based browser if you want browser automation.
- At least one supported model-provider API key for hosted AI inference.

The Windows setup script can install Python 3.12 through `winget` if a suitable Python version is not detected. The Linux setup script can install Python and virtual-environment support through `apt` on Debian-based systems. These system package steps may request administrator privileges.

## Installation

### Windows

Open **PowerShell** in any folder (even `C:\\Windows\\System32`) and paste this entire block. It always clones into your Windows user folder, never into the current protected/system directory:

```powershell
$ErrorActionPreference = "Stop"
$repo = Join-Path $HOME "Louis-Code-and-Browser-Extension"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git is missing. Install Git for Windows, reopen PowerShell, and paste this block again." }
if (-not (Test-Path (Join-Path $repo ".git"))) {
    if (Test-Path $repo) { throw "The folder $repo already exists but is not a Git repository. Rename or remove that folder, then rerun this block." }
    git clone https://github.com/anonyemichael/Louis-Code-and-Browser-Extension.git $repo
    if ($LASTEXITCODE -ne 0) { throw "Git clone failed. Fix the Git/network error and rerun this block." }
}
Set-Location $repo
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
& .\\setup_windows.ps1
if ($LASTEXITCODE -ne 0) { throw "Louis setup failed. Read the error above; your project files are in $repo." }
```

The execution-policy change applies only to this PowerShell window. It does not change your permanent Windows security policy. After setup completes, close and reopen PowerShell, then start Louis:

```powershell
louis
```

The setup script installs the Python environment and registers a `louis` function in your PowerShell profile. The project is stored at `$HOME\\Louis-Code-and-Browser-Extension`; do not move or delete that folder while using the command.

If PowerShell reports that script execution is blocked, inspect the script and follow your device administrator's approved execution policy. Do not blindly bypass organizational security settings.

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

To keep the PATH change after restarting the terminal, add the export line to your shell profile (for example, `~/.bashrc`) and open a new terminal.

### What the installer does

The setup process:

1. Clones the project into your home folder (using the copy-and-paste setup block above).
2. Checks for a supported Python version and installs it where the platform setup supports that.
3. Creates a project-local `.venv` virtual environment.
4. Installs the core Python dependencies (`rich` and `websockets`).
5. Prompts for provider and optional search API keys using hidden input.
6. Writes configuration to a local `.env` file.
7. Registers the `louis` command for your user.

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

Press **Enter** at a prompt to keep an existing value or leave an optional value unset. You can edit the generated `.env` file later.

### Default model assignments

The installer writes these initial hosted-model assignments:

| Role | Default model |
| --- | --- |
| Coding | `qwen3-coder:480b-cloud` |
| Planning | `deepseek-v4.1-flash:1214-cloud` |
| General | `deepseek-v4.1-flash:1214-cloud` |
| Vision | `deepseek-v4.1-flash:1214-cloud` |

These are provider model identifiers, not local model downloads. Availability and usage limits can change. Check the [Ollama model library](https://ollama.com/library) and your provider account before relying on a model.

You can change the model variables in `.env` or use `/model` inside Louis to choose a model. Use `/auto` to return to automatic routing.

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

Open a terminal in the cloned repository:

```bash
git pull
```

Then rerun the platform setup script:

- **Windows:** `./setup_windows.ps1` in PowerShell.
- **Linux:** `bash setup_kali.sh`.

The installer keeps existing API key values when you press Enter at the prompts. Back up your local `.env` file before making manual configuration changes.

### Uninstall

1. Remove the Louis function block from your PowerShell profile on Windows, or delete the `~/.local/bin/louis` launcher on Linux.
2. Delete the cloned `Louis-Code-and-Browser-Extension` folder when you no longer need it. This also removes its local virtual environment and local `.env` configuration.
3. Remove the unpacked Louis extension from your browser's extensions page.

Keep a secure copy of any configuration you want to retain before deleting the project folder.

## Troubleshooting

- **`louis` is not recognized (Windows):** Close and reopen PowerShell after setup. Confirm the project folder still exists and that the Louis block is present in your PowerShell profile.
- **`louis: command not found` (Linux):** Open a new Bash terminal so the installer-added `~/.local/bin` PATH entry is loaded. If you use another shell, add `export PATH="$HOME/.local/bin:$PATH"` to that shell's startup file.
- **Python version error:** Install Python 3.10 or newer, then rerun the setup script.
- **Virtual environment or pip error:** On Debian/Kali, ensure `python3-venv` and `python3-pip` are installed.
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
├── setup_windows.ps1           # Windows setup and PowerShell command registration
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
