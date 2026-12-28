# Setup Guide

Do this once, before Week 1. It takes about 30–60 minutes. If anything goes wrong, check **Troubleshooting** at the bottom, then ask on the group.

You can work on **your laptop** (recommended) or on **Google Colab** (if your laptop is slow or you can't install things). Everything in Week 1 runs fine on a normal laptop CPU; no GPU is needed.

---

## Option A: Your laptop (recommended)

### Step 1: Install the basics

You need **Python 3.10 or newer** and **git**.

- Check what you have: open a terminal and run `python --version` (or `python3 --version`) and `git --version`.
- Python: https://www.python.org/downloads/ (on Windows, tick **"Add Python to PATH"** during install).
- git: https://git-scm.com/downloads
- A code editor: [VS Code](https://code.visualstudio.com/) with the **Python** extension is a good choice.

> 💡 **What's a terminal?** It's the window where you type commands (Terminal on Mac/Linux, PowerShell or "Git Bash" on Windows). New to it? Watch the first 15 minutes of any "command line for beginners" video; you only need `cd`, `ls`/`dir` and running `python`.

### Step 2: Fork and clone the repo

1. On GitHub, click **Fork** (top right of this repo). This makes your own copy.
2. Clone **your fork** (replace `YOUR-USERNAME`):

```bash
git clone https://github.com/YOUR-USERNAME/WiDS-DSA-Tutor.git
cd WiDS-DSA-Tutor
```

### Step 3: Create a virtual environment

A **virtual environment** is a private box of Python packages just for this project, so it can't break other projects on your computer.

```bash
python -m venv .venv
# Activate it (do this every time you open a new terminal):
source .venv/bin/activate        # Mac / Linux
.venv\Scripts\activate           # Windows
```

You'll see `(.venv)` at the start of your terminal line when it's active.

### Step 4: Install the packages

```bash
pip install -r setup/requirements.txt
```

This downloads PyTorch for `sentence-transformers`, so it can take a few minutes.

### Step 5: Get a free LLM API key

An **API key** is a password that lets your code use an LLM service. Pick **one**:

| Provider | Cost | Where to get a key | Notes |
|---|---|---|---|
| **Groq** (default) | Free tier | https://console.groq.com/keys | Very fast. Free tier has rate limits. |
| **Google Gemini** | Free tier | https://aistudio.google.com/apikey | Generous free tier. |
| **Ollama** | Free, runs locally | https://ollama.com | No key and no internet needed, but needs ~8 GB RAM and is slower. |

Then:

```bash
cp .env.example .env        # Windows (PowerShell): copy .env.example .env
```

Open `.env` in your editor and fill in the block for your provider.

> ⚠️ **Never commit `.env` or paste your key anywhere public.** The `.gitignore` already keeps `.env` out of git. If a key ever leaks, delete it on the provider's website and make a new one.

### Step 6: Check everything

```bash
python setup/verify_setup.py
```

You should see ✅ on every line. You can also check that the embedding model downloads and works:

```bash
python setup/verify_setup.py --embed
```

(`--llm` checks the LLM connection, but that needs Task 0 done first.)

### Step 7: Download the knowledge base

```bash
python scripts/fetch_corpus.py
```

You should see something like `OK: 164 articles`.

---

## Option B: Google Colab

1. Open https://colab.research.google.com and create a new notebook.
2. Run in a cell:

```python
!git clone https://github.com/YOUR-USERNAME/WiDS-DSA-Tutor.git
%cd WiDS-DSA-Tutor
!pip install -q -r setup/requirements.txt
!cp .env.example .env
```

3. Edit `.env`: open the **Files** panel on the left, double-click `.env`, paste your key, save. (Or keep the key in Colab's 🔑 **Secrets** panel and write it into `.env` from code.)
4. Run scripts with `!python ...`, e.g. `!python setup/verify_setup.py`.
5. To edit code, double-click files in the Files panel.
6. ⚠️ Colab deletes everything when the session ends. **Commit and push your work** before closing:

```python
!git add -A && git commit -m "week 1 progress" && git push
```

(Pushing from Colab needs a GitHub personal access token; ask a mentor if you get stuck. Working on your laptop avoids this.)

---

## Week 2: C++ and Windows

In Week 2 the tutor also runs C++ code, using g++ with sanitizers (checks that turn silent C++ bugs into clear errors). Do this once, at the start of Week 2. It takes about 15 minutes.

### Install g++

- **Ubuntu or WSL:** `sudo apt update && sudo apt install -y g++`
- **macOS:** `xcode-select --install`. This installs Apple's compiler, which answers to the name `g++` and supports the sanitizers we use.
- **Windows:** use **WSL**. The MinGW version of g++ for Windows does not include sanitizers, so the C++ tests would fail. To set up WSL, run `wsl --install` in PowerShell as administrator, restart, open "Ubuntu" from the Start menu, then clone your fork and redo Steps 3 to 6 **inside** Ubuntu. VS Code's "WSL" extension lets you edit those files normally. Microsoft's guide: https://learn.microsoft.com/en-us/windows/wsl/install
- **Google Colab:** g++ is already installed. Option B works as is.

### Check that the sanitizers work

Save this as `overflow.cpp`:

```cpp
#include <iostream>
int main() {
    int big = 2147483647;
    int x = big + 1;
    std::cout << x << "\n";
}
```

Then run:

```bash
g++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all overflow.cpp -o overflow
./overflow
```

You should see a line with **"runtime error: signed integer overflow"**. If you do, you are ready. If the compile fails with "cannot find -lasan" or similar, your g++ has no sanitizers: use WSL (Windows) or ask on the group.

If your compiler has a different name, set it before running the tests, for example `export CXX=g++-13`.

### Windows and the memory and output limits

The sandbox's memory and output limits use Linux and macOS features that Windows does not have. On Windows without WSL, those tests are **skipped**, not failed. With WSL everything works.

Docker is reading only this week, so you do not need to install it.

### Ollama: a model on your own laptop (for Task 5)

The tutor's brain runs locally with Ollama, so no API key and no internet are needed once the model is downloaded.

1. Install Ollama from https://ollama.com/download (Windows, macOS and Linux). On WSL, install it **inside Ubuntu** with `sudo apt install -y zstd` and then `curl -fsSL https://ollama.com/install.sh | sh`, so the tutor finds it at `localhost:11434`. (The Windows app is not reachable from WSL at `localhost` unless WSL's mirrored networking is on: https://learn.microsoft.com/windows/wsl/networking)
2. Pick a model by your laptop's RAM and download it (the download sizes are approximate; check the model's page):

| Your RAM | Model | Command | Download |
|---|---|---|---|
| 8 GB | Qwen2.5-Coder 3B (or 1.5B if 3B is slow) | `ollama pull qwen2.5-coder:3b` | about 2 GB |
| 8 to 16 GB | Qwen3.5 4B (the default we test with) | `ollama pull qwen3.5:4b` | about 3.5 GB |
| 16 GB or more | Qwen3.5 9B | `ollama pull qwen3.5:9b` | about 7 GB |
| 32 GB or more | Qwen3-Coder 30B | `ollama pull qwen3-coder:30b` | about 19 GB |

Model pages: https://ollama.com/library/qwen3.5 , https://ollama.com/library/qwen2.5-coder , https://ollama.com/library/qwen3-coder

3. Check it works: `ollama run qwen3.5:4b "Reply with the word ready"`.
4. Put these lines in your `.env` (use the model you pulled):

```
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=
LLM_MODEL=qwen3.5:4b
```

5. Try the tutor: `python scripts/agent.py --bug mentors-01 --show-steps`.

**Less than 8 GB of RAM, or every reply takes minutes?** Use `--no-model` with `scripts/agent.py`. The tutor then uses a fixed plan instead of the model. You lose no marks for this.

---

## Troubleshooting

**`python` not found / opens the Microsoft Store (Windows)**
Reinstall Python and tick "Add Python to PATH", or use `py` instead of `python`.

**`pip install` fails on `torch`**
Make sure you're on Python 3.10–3.12 (very new Python versions sometimes don't have PyTorch builds yet). Upgrade pip: `python -m pip install --upgrade pip`, then retry.

**`ModuleNotFoundError: No module named 'tutor'`**
Run commands from the repo's top folder (the one with `README.md`), e.g. `python scripts/search.py ...`, not from inside `scripts/`.

**Rate limit / 429 errors from the LLM**
Free tiers allow only a few requests per minute. Wait a minute and retry; `chat()` will retry automatically once you've done the Task 0 bonus.

**Model not found / 404 from the LLM**
Model names change often. Open your provider's model list (links are in `.env.example`) and copy a current model name into `LLM_MODEL`.

**Still stuck?** Post the **full error message** (copy-paste text, not a photo) and the command you ran on the group.

---

**Done?** → [Week 1](../week1/README.md)
