# AntiGCLI-GitAct

Run the **official Google Antigravity CLI** locally, with Google Account sign-in and its real interactive terminal UI. Use Antigravity Remote Control to continue the same session from a browser.

This repository is a launcher/installer. **It does not run Antigravity on GitHub Actions.** Your device is the host, so starting a session does not consume GitHub Actions minutes.

## How it works

- **Host:** Debian ARM64 inside Termux `proot-distro` (or a supported Linux machine).
- **Terminal:** the official `agy` TUI, running in the host shell.
- **Authentication:** the CLI's normal Google OAuth sign-in. No `GEMINI_API_KEY` secret is required.
- **Browser:** official Antigravity Remote Control, signed in with the same Google Account.
- **Execution:** files, shell commands, and agent tools run on the host device.

Remote Control synchronizes prompts, agent activity, tool approvals, questions, and diffs between the CLI session and the browser UI. The browser interface is Antigravity's own remote UI; it is not a raw browser-based terminal emulator.

## Termux + Debian setup

Termux itself uses Android's native runtime. Run the Linux CLI inside Debian's GNU/Linux userspace instead.

### 1. Prepare Termux

In Termux:

```bash
pkg update
pkg install proot-distro git
```

Install Debian only if it is not already installed:

```bash
proot-distro install debian
```

Enter Debian:

```bash
proot-distro login debian
```

### 2. Install the launcher in Debian

Inside Debian:

```bash
apt update
apt install -y ca-certificates curl git
git clone https://github.com/yyouki/AntiGCLI-GitAct.git
cd AntiGCLI-GitAct
bash scripts/install-antigravity.sh
```

The installer uses Google's official Linux CLI installer and checks that the environment is 64-bit Linux. It does not configure an API key or change Antigravity authentication settings.

### 3. Sign in with Google

Run the official CLI once:

```bash
agy
```

Choose Google OAuth for a personal Google Account and complete the browser sign-in. The CLI stores its own local authentication profile. Do not copy credential files into this repository or share them.

After sign-in, exit the initial session if you want to use the remote browser flow next.

### 4. Start the interactive session

Move into the project directory you want the agent to work on, then start the launcher:

```bash
cd /path/to/your/project
bash /path/to/AntiGCLI-GitAct/scripts/start-antigravity.sh
```

The launcher starts:

```bash
agy --remote-control
```

The CLI prints the Remote Control session link. Open it in a browser signed in to the **same Google Account**. You can also open [antigravity.google.com](https://antigravity.google.com) and select the connected CLI instance.

The local terminal remains a normal Antigravity CLI TUI. You can interact from Termux or the browser, and both surfaces stay synchronized.

## Useful checks

```bash
bash scripts/check-environment.sh
agy --version
```

To stop the session, exit the CLI normally with `/exit`, `Ctrl+C`, or `Ctrl+D`. The interactive Remote Control connection ends with that CLI process.

## Important Android/Termux notes

- Google documents Linux CLI installation and supports ARM64 Linux in its remote-host requirements, but Android/Termux is **not listed as an officially supported Antigravity CLI platform**. Debian under PRoot is a compatibility route that must be tested on the actual device.
- The normal interactive `agy --remote-control` mode is used here. The persistent `agy remote-control start` daemon expects an operating-system service manager such as systemd; that is not the right default for a typical PRoot session.
- Keep Termux and the Debian session alive while using Remote Control. If Android kills Termux, the CLI process and its browser connection stop.
- The browser dashboard is not the exact terminal screen. It is Google's synchronized Antigravity UI for the running CLI session.
- No GitHub Actions runner is used. Network data, device battery/CPU/RAM, and any usage limits on the signed-in Google Antigravity account still apply.
- Do not expose a local terminal server or your device to the public internet. Remote Control uses Google's own connection flow.

## Repository scripts

| Script | Purpose |
|---|---|
| `scripts/install-antigravity.sh` | Install the official Antigravity CLI on Linux |
| `scripts/check-environment.sh` | Check architecture, libc, and CLI availability |
| `scripts/start-antigravity.sh` | Start an interactive CLI session with Remote Control |

## Official documentation

- [Antigravity CLI authentication](https://antigravity.google/docs/install?tab=cli)
- [Antigravity Remote Control](https://antigravity.google/docs/remote-control/)
- [Antigravity CLI download](https://antigravity.google/download)
