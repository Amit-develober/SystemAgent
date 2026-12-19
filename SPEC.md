# Gemini Desktop Agent Specification

## Goal

Build a terminal-based desktop AI agent in Python. A user enters a request,
Gemini decides which local tool to call, Python executes the tool, and the
tool result is returned to Gemini.

## Architecture

- **Brain:** Google Gemini, accessed through the `google-genai` SDK.
- **Tools:** Python functions for sandboxed file operations, notes, browser
  actions, and opening allowlisted applications or workspace files.
- **Loop:** The terminal collects user input, sends it to a chat session,
  lets Gemini call tools automatically, and prints the assistant response.
- **Guardrails:** Workspace path containment, confirmation before deletion,
  allowlisted app names, URL scheme checks, no shell execution, and logging
  without API key values.

## Files

- `SPEC.md`: This specification.
- `README.md`: Setup, run, safety, tool, and example instructions.
- `requirements.txt`: The single dependency manifest.
- `.env.example`: Example environment variable name.
- `.gitignore`: Local secrets, virtual environment, workspace contents, and
  generated files.
- `config.py`: Model name, workspace path, and log path.
- `safety.py`: Workspace path resolution and user confirmation.
- `agent.py`: Gemini chat loop and tool registration.
- `logging_utils.py`: Tool-call logging decorator.
- `tools/files.py`: Sandbox file tools and confirmed deletion.
- `tools/notes.py`: Timestamped note appending.
- `tools/browser.py`: URL opening and Google web search.
- `tools/system.py`: Safe workspace-file and allowlisted-app opening.
- `tests/`: Pytest coverage for all tool and safety behavior.
- `workspace/`: Runtime-only sandbox directory.

## Rules

- Use Python 3.10 or newer.
- Keep one dependency file: `requirements.txt`.
- Required packages: `google-genai`, `python-dotenv`, `send2trash`, `pytest`.
- Read the API key only from the `GEMINI_API_KEY` environment variable loaded
  from `.env`. Never hardcode it.
- Keep the model name in one place: `config.py`.
- Restrict every file tool to `./workspace`. Reject paths that resolve outside
  the workspace, including `..`, absolute paths, and symlink escapes.
- Delete through `send2trash`, never permanent deletion, and require the user
  to type `y`.
- Every tool has type hints and a clear docstring and returns a string.
- Tool failures return `Error: ...` instead of raising.
- Never add a shell command execution tool.
- Build in small steps. Do not add features not requested in a step.
- Do not refactor earlier-step files unless explicitly requested.

## Build phases

- [x] Phase 0: Understand the architecture and requirements.
- [x] Phase 1: Lock this specification.
- [x] Phase 2: Create the project skeleton.
- [x] Phase 3: Create sandbox path and confirmation helpers.
- [x] Phase 4: Create tested file tools.
- [x] Phase 5: Add confirmed trash deletion.
- [x] Phase 6: Connect the Gemini chat loop.
- [x] Phase 7: Add notes and URL opening.
- [x] Phase 8: Add web search.
- [x] Phase 9: Add safe app and file opening.
- [x] Phase 10: Add tool-call logging and hardening.
- [x] Phase 11: Complete security review and fixes.
- [x] Phase 12: Finish README and manual test checklist.
