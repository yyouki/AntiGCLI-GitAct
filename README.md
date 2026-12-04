# AntiGCLI-GitAct

Run the official Google Antigravity CLI (`agy`) from GitHub Actions with a terminal-style streaming log.

## Important limitation

GitHub-hosted Actions runners do not provide an attached interactive terminal to the workflow page. This project therefore uses Antigravity CLI's official headless streaming mode: prompts are supplied through the **Run workflow** form, and live agent events, tool activity, and responses appear in the Actions log. It is not a persistent browser terminal or a live TUI.

## Setup

1. Open **Settings → Secrets and variables → Actions** in this repository.
2. Add a repository secret named `GEMINI_API_KEY` containing a Gemini API key.
3. Open **Actions → AntiGCLI Terminal → Run workflow**.
4. Enter one prompt per line in **Prompts**. Each non-empty line becomes a turn in the same Antigravity session.
5. Start the workflow and open the running job to watch the streamed output.

The workflow configures `modelProvider: gemini` as required by the official Antigravity CLI documentation for API-key authentication. The secret is passed only through the process environment and is never written to the repository.

## What it does

- Installs the official `agy` CLI on an Ubuntu GitHub-hosted runner.
- Runs a multi-turn headless session using `--input-format stream-json` and `--output-format stream-json`.
- Prints response chunks and tool activity as the CLI emits them.
- Uploads the session log and a binary-capable patch of workspace changes as workflow artifacts.
- Does not automatically commit or push agent changes.

## Security

The agent runs against the checked-out repository workspace. Treat prompts as code-execution requests and review generated changes before using them. The workflow grants only read access to repository contents. Do not put secrets or private credentials in prompts.

## References

- [Antigravity CLI quickstart](https://antigravity.google/docs/getting-started?tab=cli)
- [Antigravity CLI headless mode](https://antigravity.google/docs/cli/headless/)
- [Antigravity authentication](https://antigravity.google/docs/install?tab=cli)
