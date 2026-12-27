# Vocabulary Index (`ai-usage-ledger-skill`)

Files that define this repository's normalized schemas, enums, collectors, operational terms, and illustrative fixtures.
Each entry separates canonical contracts from operational documentation and synthetic examples.

## 1. Canonical Storage and Schema Contracts

| Path | What it defines |
|---|---|
| `scripts/ledger_store.py` | Normalized `EVENT_COLUMNS`, `SESSION_COLUMNS`, `PROMPT_COLUMNS`, SQLite tables (`events`, `sessions`, `prompts`, `prefs`, `runs`), `event_id`, and `_claude_local_identity`. |
| `integrations/muse-mesh/usage.schema.json` | JSON Schema (`mu-usage/1`) for Muse usage envelopes, including `operation`, `status`, `usage_source`, `timestamp_source`, `id_mode`, `input_semantics`, `charge_source`, and token fields. |
| `skill-package.json` | CompleteTech skill package contract metadata (`schema_version`, `family`, `skill_name`, `kind`, `entrypoints`, `example_inputs`, `network_mode`). |
| `references/template-index.json` | Machine-readable index of the 15 ledger document templates used by `scripts/render_ledger_doc.py`. |

## 2. Parsers, Collectors, and Boundary Scripts

| Path | What it defines |
|---|---|
| `scripts/compile_ai_logs.py` | 14 built-in log parsers, generic sniffer (`granularity: generic`), event merge, API-equivalent pricing, and account attribution rules. |
| `scripts/ledger.py` | CLI entry point for onboarding (`init`), ingestion (`run`), `status`, `export`, `reinit`, `query`, `report`, `doc`, `archive`, `schedule`, `conversation`, and `publish-check`. |
| `scripts/muse_usage.py` | Collection, authorization, and reporting boundary for Muse usage directories. |
| `scripts/ledger_mcp.py` | Local stdio MCP server exposing read-only `ledger_*` reporting tools and optional approved-source scanning. |
| `scripts/goose_usage.py` | Dedicated Goose native SQLite collector (session schema 17) and inventory gap reporting. |
| `scripts/collect_plandex.py` | Collector and normalization mapping for self-hosted Plandex usage logs. |
| `scripts/openhands_usage.py` | Collector and normalization mapping for OpenHands SDK usage events. |
| `scripts/mini_swe_usage.py` | Collector and normalization mapping for mini-swe-agent usage records. |
| `scripts/lifetime_reconciliation.py` | Codex lifetime counter reconciliation against approved prior-install roots. |
| `scripts/conversation_export.py` | Full-content private conversation exporter (`ai-conversation/1`) for explicitly selected local transcript files. |
| `scripts/ledger_query.py` | Read-only query presets, SQL execution over `events`/`sessions`/`prompts`, and archived raw-log grep. |
| `scripts/scoped_report.py` | Timezone-aware interval reporting (`report --since ... --tz ...`) with pricing provenance and freshness tracking. |
| `scripts/anonymize.py` | Salted SHA-256 pseudonymization rules for hosts, projects, sessions, and accounts. |
| `scripts/safety.py` | Strict path, SSH/WSL host grammar, and file-permission validation helpers. |
| `scripts/schedule.py` | Typed operator consent and hash-pinned scheduled refresh wrapper installer. |

## 3. Operational Definitions and Current Guidance

| Path | What it defines |
|---|---|
| `SKILL.md` | Authoritative skill contract: disclosure table, opt-in consent gates, evidence classes (A/B/C), anonymization, untrusted-data inoculation, and token definitions. |
| `agents/openai.yaml` | Agent interface metadata and the `default_prompt`, which tells the agent to follow onboarding disclosure, consent gates, and untrusted-data boundaries. It is guidance, not enforcement. |
| `AGENTS.md` | Maintainer instructions, required verification commands, and change boundaries. |
| `ONBOARDING.md` | Interactive onboarding flow and first-run configuration guidance. |
| `CLAW_HUB_PUBLISHING.md` | Text-only ClawHub bundle packaging and exclusion requirements. |
| `references/log-formats.md` | Parser field mappings, replay de-duplication, and normalized report columns (`api_cost_usd`, `cost_if_uncached_usd`, `cache_savings_usd`, `priced_as`). |
| `references/harness-catalog.md` | Supported AI coding harnesses, storage locations, token fields, and scanner support levels. |
| `references/discovery.md` | Host/profile/WSL/SSH discovery rules, credential-claim boundaries, and attribution rules. |
| `references/pitfalls.md` | Known accounting pitfalls, cache-write TTL multipliers, and input-token inclusiveness conventions. |
| `references/ledger-document-catalog.md` | Definitions and placeholders for the 15 rendered ledger document templates. |
| `references/conversation-export.md` | Formats, partial-history rules, and privacy boundaries for full-conversation exports. |
| `references/scoped-reports.md` | Timestamp cutoffs, timezone boundaries, and pricing snapshot provenance rules. |
| `references/lifetime-reconciliation.md` | Codex lifetime counter reconciliation workflow and scope limits. |
| `references/muse-mesh.md` | Muse Mesh usage envelope integration and MCP reporting guide. |
| `references/goose.md` | Goose native integration rules, schema 17 scope, and transient-copy disclosure. |
| `references/openhands-sdk.md` | OpenHands SDK integration and usage attribution guide. |
| `references/mini-swe-agent.md` | mini-swe-agent integration and identity attribution guide. |
| `references/plandex-self-hosted.md` | Self-hosted Plandex integration and source manifest guide. |
| `references/harnesses.md` | Install locations and notes for Claude Code, Codex, Cursor, SSH, WSL, and macOS. |

## 4. Illustrative Templates and Fixture Data (Not Canonical Contracts)

| Path | Role |
|---|---|
| `templates/pricing.json` | Bundled list-price snapshot template (per-model rates, some with a `verified_at` date). |
| `templates/manifest.example.json` | Example workstation manifest structure. |
| `templates/accounts.example.json` | Example account attribution rules template. |
| `templates/report_config.example.json` | Example neutral report configuration template. |
| `examples/manifest.fixtures.json` | Synthetic fixture manifest exercising all scanner roots. |
| `examples/accounts.fixtures.json` | Synthetic account rules exercising attribution and unattributed fallback. |
| `examples/report_config.completetech.json` | CompleteTech LLC brand preset configuration example. |
| `examples/config.example.json` | Example persistent ledger configuration file. |
| `examples/plandex.sources.example.json` | Example Plandex source configuration file. |

## 5. Non-Normative and Repository Automation Files

| Path | Note |
|---|---|
| `REFERENCE.md` | Preserved earlier README kept for historical context; not current normative authority. |
| `.github/workflows/pullfrog.yml` | GitHub Actions workflow for Pullfrog issue and PR runs; defines no domain schema. |
