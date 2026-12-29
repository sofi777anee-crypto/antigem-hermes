# Ethos Agent

A build repository that takes the pinned upstream [AntiGem](https://github.com/antigem/antigem) v3.0.0-beta.9 source
(`978514d4f5c0c5f3a6d44c788909432c22770df0`), keeps three coding agents — **OpenCode**, **Hermes Agent**
([Nous Research](https://github.com/NousResearch/hermes-agent)) and **DeepSeek Harness** — and makes the system
prompt fully the user's own. The result is **Ethos Agent**: same package renamed (`app.ethos1`), own launcher icon
(a hand holding a sprout) and launcher label.

The build applies `hermes/hermes.patch` to the pinned upstream checkout, then the Ethos branding (`branding/`), and
builds the signed `Ethos-Agent-0.2.apk` with GitHub Actions (`.github/workflows/build.yml`). The workflow also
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
- **Hermes Agent**: the bridge writes a native Hermes plugin (`$HERMES_HOME/plugins/ethos-agent-prompt/`,
  also mirrored into the Ubuntu container's `/root/.hermes/plugins/`) and enables it through Hermes' own config
  helper so `plugins.disabled` cannot keep it off. Its `llm_request` middleware rewrites every chat, Anthropic,
  Bedrock and Codex request so the user's prompt is the only system/developer instruction (SOUL.md, memory, skills,
  instruction files and cached session prompts are dropped), also wrapping Hermes' auxiliary request builder and
  Codex preflight. A missing prompt file falls back to the default baked into the plugin; an empty file sends no
  system prompt.

The file is `~/.antigem_bridge/agent-prompt.txt`, served by the bridge at `GET/POST/PUT/DELETE /api/agent-prompt`.
All three read it fresh on every request; saving also stops the Hermes process so its next start is clean.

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

- `AGENTX_KEYSTORE_BASE64` — base64 of the persistent Ethos signing keystore (`app/release.jks`, alias `agentx`)
- `AGENTX_KEYSTORE_PASSWORD` — its password (`ETHOS_KEYSTORE_PASSWORD` in the build)

Outputs are uploaded as the `Ethos-Agent-0.2` workflow artifact (APK, source archive, mapping, signature and
manifest dumps, SHA256SUMS).

## Licenses

Upstream AntiGem is GPL-3.0-or-later. Hermes Agent is MIT. Their licenses are preserved in the pinned upstream
source and the built source archive.
