# Ethos Agent

A build repository that takes the pinned upstream [AntiGem](https://github.com/antigem/antigem) v2.0.9 source
(`dad91faa838c408434369e6fe1abc728629ce736`), keeps three coding agents — **OpenCode**, **Hermes Agent**
([Nous Research](https://github.com/NousResearch/hermes-agent)) and **DeepSeek Harness** — and makes the system
prompt fully the user's own. The result is **Ethos Agent**: same package renamed (`app.ethos1`), own launcher icon
(a hand holding a sprout) and launcher label.

The build applies `hermes/hermes.patch` to the pinned upstream checkout, then the Ethos branding (`branding/`), and
builds the signed `Ethos-Agent-2.0.9.apk` with GitHub Actions (`.github/workflows/build.yml`). The workflow also
publishes the corresponding patched source archive.

## The one system prompt

Settings → Agents → **System prompt** holds one text that is the *only* system prompt every agent gets. It starts
as Ethos Agent's default and can be rewritten from scratch, emptied (no system prompt at all) or reset.

- **OpenCode**: the bridge generates a small plugin (`~/.antigem_bridge/opencode/antigem-ethos-prompt.mjs`), added
  to the generated `opencode.json`, whose `experimental.chat.system.transform` hook replaces the whole system
  list with the file's text. `instructions: []` and `OPENCODE_DISABLE_PROJECT_CONFIG` /
  `OPENCODE_DISABLE_CLAUDE_CODE*` keep AGENTS.md, CLAUDE.md and OpenCode's own prompt out.
- **DeepSeek Harness**: a generated profile plugin (`antigem-ethos-prompt.mjs`) registers one `complete` prompt
  section read from the file, so dsh's harness identity, persona and tool guidance are dropped; the instruction
  file (`AGENTS.md`) and time-context rows are turned off and the optional runtime context is suppressed.
- **Hermes Agent**: a shim (`agy_ethos_prompt_shim.py`) written into the Hermes source tree makes
  `agent.turn_context.build_api_messages` (and the compaction summary) return only the file's text as the system
  message, in new and resumed chats alike, ignoring SOUL.md, memory, skills and cached session prompts.

The file is `~/.antigem_bridge/agent-prompt.txt`, served by the bridge at `GET/POST/DELETE /api/agent-prompt`.
OpenCode and dsh read it on every request; Hermes is restarted when it changes.

## The agents offered

Only OpenCode, Hermes Agent and DeepSeek Harness appear in pickers, settings, onboarding, widgets and Teams.
`AgentKind.KEPT` is the single list (`app/src/main/java/ai/antigem/domain/model/AgentKind.kt`); the other backends
stay compiled but are never offered or enabled by default.

## Hermes Agent integration

- **Bridge (`agy_ide_bridge/pkg/hermes`)**: one `hermes acp` (Agent Client Protocol, JSON-RPC over stdio) process for
  all Hermes chats, with event replay, permission requests, `session/*` RPC proxy, `/api/hermes/*` endpoints and an
  install/update job.
- **Android runtime**: on Android, Hermes is installed and run inside the Ubuntu `proot-distro` container (the
  official Hermes Termux package needs Termux's own prefix, which a renamed app does not have). A native `hermes`
  on PATH also works.
- **App (`data/agent/hermes`, `ui/hermes`)**: `AgentKind.HERMES`, the chat backend, ACP transcript conversion,
  model picker, session list/load/new, permission approvals and settings pages.

## Building

GitHub Actions runs on push to `main` (or manually). Required repository secrets:

- `ETHOS_KEYSTORE_BASE64` — base64 of the persistent Ethos signing keystore (`app/release.jks`, alias `ethos`)
- `ETHOS_KEYSTORE_PASSWORD` — its password

Outputs are uploaded as the `Ethos-Agent-2.0.9` workflow artifact (APK, source archive, mapping, signature and
manifest dumps, SHA256SUMS).

## Licenses

Upstream AntiGem is GPL-3.0-or-later. Hermes Agent is MIT. Their licenses are preserved in the pinned upstream
source and the built source archive.
