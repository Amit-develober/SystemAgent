# Gemini Desktop Agent

A terminal-based desktop assistant powered by the Google Gemini API. Gemini
chooses local tools, Python runs them, and tool results return to the chat.

## Setup on Windows

Open PowerShell in this project folder and run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your Gemini API key in `.env` (never commit this file):

```text
GEMINI_API_KEY=your_key_here
```

The virtual environment is local to this project. Do not install packages
globally.

## Run

Run the terminal agent from the project folder:

```powershell
.\venv\Scripts\Activate.ps1
python agent.py
```

Type `exit` to quit.

### Run the GUI

```powershell
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

The GUI opens in your browser at `http://localhost:8501`.

## Tools

| Tool | Purpose |
| --- | --- |
| `write_file` | Write text inside the workspace |
| `read_file` | Read text inside the workspace |
| `list_files` | List workspace entries |
| `delete_file` | Move a workspace file to trash after confirmation |
| `take_note` | Append a timestamped note to `notes.md` |
| `open_url` | Open an HTTP or HTTPS URL |
| `web_search` | Open an encoded Google search |
| `open_target` | Open a workspace file or an allowlisted app |

## Safety rules

- File tools only access `./workspace`.
- Paths that escape the workspace or use symlinks are rejected.
- Deletes require typing `y` and use `send2trash`.
- The agent never executes arbitrary shell commands.
- `open_target` only allows `notepad`, `calculator`, and `paint` app names.
- Executable and script files are rejected by `open_target`.
- Browser tools only allow HTTP or HTTPS URLs.
- The API key comes only from `GEMINI_API_KEY` in `.env`.
- Tool calls are timestamped in `agent.log`; the API key is redacted.

## Example prompts

1. `Create hello.txt with a greeting`
2. `List my files`
3. `Read hello.txt`
4. `Take a note: buy milk`
5. `Open github`
6. `Search for python tutorials`
7. `Create open-me.txt with hello, then open it`
8. `Open notepad`
9. `Delete hello.txt`
10. `Open something-not-on-the-list`

## Manual test checklist

- [ ] Create a fresh virtual environment and install requirements.
- [ ] Copy `.env.example` to `.env` and add your Gemini API key.
- [ ] Run `git status` and confirm `.env` is ignored.
- [ ] Run `python agent.py`.
- [ ] Run `streamlit run app.py` and confirm the GUI opens.
- [ ] Create `hello.txt`, list files, and read it.
- [ ] Delete `hello.txt` and confirm the prompt requires `y`.
- [ ] Take a note and confirm `workspace/notes.md` contains it.
- [ ] Open GitHub and a Google search page.
- [ ] Open a workspace file and Notepad.
- [ ] Ask to open an unknown app and confirm it is refused.
- [ ] Run `python -m pytest` and confirm all tests pass.
- [ ] Open `agent.log` and confirm tool calls are recorded without the API key.
