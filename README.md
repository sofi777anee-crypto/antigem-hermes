# AgentX + Hermes Agent

A build repository that takes the pinned upstream [AntiGem](https://github.com/antigem/antigem)
v2.0.9 source (`dad91faa838c408434369e6fe1abc728629ce736`) and adds **Hermes Agent** by
[Nous Research](https://github.com/NousResearch/hermes-agent) as a built-in coding agent alongside
Antigravity, Claude Code, OpenCode, Codex and DeepSeek Harness.

The build applies `hermes/hermes.patch` to the pinned upstream checkout, applies the AgentX
branding (`branding/`), and builds the signed `AgentX-2.0.9.apk` with GitHub Actions
(`.github/workflows/build.yml`). The workflow also publishes the corresponding patched source
archive.

## What the Hermes integration adds

- **Bridge (`agy_ide_bridge/pkg/hermes`)**: manages one `hermes acp` (Agent Client Protocol,
  JSON-RPC over stdio) process for all Hermes chats, with event replay, permission requests,
  `session/*` RPC proxy, `/api/hermes/*` endpoints and an install/update job.
- **Android runtime**: on Android, Hermes is installed and run inside the Ubuntu 24.04
  `proot-distro` container (the official Hermes Termux APT package requires Termux's own package
  prefix, which renamed apps do not have). A native `hermes` on PATH also works.
- **App (`data/agent/hermes`, `ui/hermes`)**: adds `AgentKind.HERMES`, the Hermes chat backend,
  ACP transcript conversion (messages, thinking, tool cards, plans, slash commands, usage),
  model picker, session list/load/new, permission approval panel, sidebar entries and setup card.
  Provider setup is done with `hermes setup` (or by editing `~/.hermes` inside the Ubuntu
  container). Teams/Jarvis support for Hermes is intentionally not enabled in this first pass.

## Building

GitHub Actions runs on push to `main` (or manually with workflow_dispatch). Required repository
secrets:

- `AGENTX_KEYSTORE_BASE64` — base64 of the persistent AgentX signing keystore (`app/release.jks`)
- `AGENTX_KEYSTORE_PASSWORD` — its password

Outputs are uploaded as the `AgentX-2.0.9` workflow artifact (APK, source archive, mapping,
signature and manifest dumps, SHA256SUMS).

## Licenses

Upstream AntiGem is GPL-3.0-or-later. Hermes Agent is MIT. Their licenses are preserved in the
pinned upstream source and the built source archive.
