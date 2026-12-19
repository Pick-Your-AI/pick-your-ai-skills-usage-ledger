# Vocabulary Glossary (`ai-usage-ledger-skill`)

Source-checked domain terms for `ai-usage-ledger-skill`, each mapped to one upper-ontology class from Pick Your AI `Knowledge-Base/dictionary/upper.json`.
These glossary terms are draft until `Knowledge-Base` freezes them.
Each concept uses a compound label where common words (`provider`, `model`, `tool`, `source`, `cost`, `status`) have distinct meanings in this repository.

## Core Store and Execution Concepts

| Term ID | Label | Upper Class | Definition | Cite | Not to confuse with |
|---|---|---|---|---|---|
| `term.ledger.usage_ledger` | usage ledger | `upper.Artifact` | Durable, append-only store of de-duplicated per-call AI coding-agent usage records stored as SQLite, JSONL, or CSV. | `SKILL.md:24`; `scripts/ledger_store.py:3-9` | `term.ledger.raw_log_archive` |
| `term.ledger.usage_event` | usage event | `upper.Activity` | One recorded model API call normalized into `EVENT_COLUMNS` (`id`, `seq`, `tool`, `host`, `ts`, `date`, `session`, `model`, token counts, cost, `src`). | `scripts/ledger_store.py:35-37` | `term.ledger.agent_session`, `term.ledger.ledger_run` |
| `term.ledger.agent_session` | agent session | `upper.Activity` | One conversation or thread keyed by `tool`, `host`, `session`, and source `file` in `SESSION_COLUMNS`. | `scripts/ledger_store.py:38-39` | `term.ledger.usage_event` |
| `term.ledger.captured_prompt` | captured prompt | `upper.Document` | Operator's typed prompt text stored in `PROMPT_COLUMNS` only when `prompts.capture` is explicitly enabled (`y`). | `scripts/ledger_store.py:40`; `SKILL.md:36,302` | — |
| `term.ledger.ledger_run` | ledger run | `upper.Activity` | One execution of `ledger.py run` (scan, append, rebuild) recorded in the `runs` table with start/finish timestamps and counts. | `scripts/ledger_store.py:316`; `SKILL.md:64` | `term.ledger.log_scan` |
| `term.ledger.log_scan` | log scan | `upper.Activity` | Reading local or operator-named harness log trees and emitting normalized events and inventory counts. | `references/log-formats.md:86`; `SKILL.md:64` | `term.ledger.ledger_run` |
| `term.ledger.agent_harness` | agent harness | `upper.Artifact` | AI coding agent, IDE assistant, gateway, or runtime whose local logs are scanned (e.g., Claude Code, Codex, Gemini CLI, Goose, Plandex). | `references/harness-catalog.md:11-39` | `term.ledger.tool_call_count` |
| `term.ledger.scan_host` | scan host | `upper.Artifact` | Local machine, user profile, WSL distro, or operator-named SSH target holding harness logs; pseudonymized as `host-<6 hex>`. | `SKILL.md:40-42,224`; `examples/manifest.fixtures.json:10-12` | — |
| `term.ledger.scan_root` | scan root | `upper.Scope` | Directory path configured for a specific harness scanner (such as `claude_roots` or `codex_roots`). | `examples/manifest.fixtures.json:14-23` | `term.ledger.scan_host` |
| `term.ledger.ledger_manifest` | ledger manifest | `upper.Document` | Executable configuration file (`manifest.json`) naming hosts, scan roots, pricing snapshot, accounts file, and workdir; must be owner-writable only. | `SKILL.md:105`; `examples/manifest.fixtures.json:1-10` | — |

## Model, Provider, and Attribution Roles

| Term ID | Label | Upper Class | Definition | Cite | Not to confuse with |
|---|---|---|---|---|---|
| `term.ledger.configured_model` | configured model | `upper.Artifact` | Model identifier requested by the operator or client before provider resolution in a Muse usage envelope. | `integrations/muse-mesh/usage.schema.json:14-18` | `term.ledger.returned_model`, `term.ledger.priced_as_model` |
| `term.ledger.returned_model` | returned model | `upper.Artifact` | Model identifier actually recorded as serving the call on an event or Muse envelope. | `scripts/ledger_store.py:35`; `integrations/muse-mesh/usage.schema.json:19-23` | `term.ledger.configured_model`, `term.ledger.priced_as_model` |
| `term.ledger.priced_as_model` | priced-as model | `upper.Artifact` | Model whose list-price row is applied to price an event; may be an explicit sibling model when marked `assumed`. | `references/log-formats.md:88`; `SKILL.md:103` | `term.ledger.configured_model`, `term.ledger.returned_model` |
| `term.ledger.model_provider` | model provider | `upper.Agent` | Upstream AI model vendor or gateway provider string recorded on an account or Muse envelope (e.g., `openai`, `anthropic`, `google`). | `examples/accounts.fixtures.json:4-7`; `integrations/muse-mesh/usage.schema.json:10-13` | `term.ledger.billing_account` |
| `term.ledger.billing_account` | billing account | `upper.Agent` | Billable subscription or API-key identity (`codex:example`, `other:usage-based`) to which calls are attributed; pseudonymized as `<tool>:acct-<6 hex>`. | `examples/accounts.fixtures.json:4-7`; `SKILL.md:224` | `term.ledger.model_provider`, `term.ledger.scan_host` |
| `term.ledger.attribution_rule` | attribution rule | `upper.Rule` | `when` / `account` / `billing` / `confidence` / `why` rule mapping normalized calls to a billing account; unmatched calls land in `unattributed`. | `examples/accounts.fixtures.json:10-14` | — |
| `term.ledger.subscription_plan` | subscription plan | `upper.Offering` | Subscription tier stamped on an account or Codex call (`pro`, `plus`, `self_serve_business_usage_based`, `Claude Max 20x`). | `SKILL.md:86`; `examples/accounts.fixtures.json:4-5` | `term.ledger.billing_mode` |
| `term.ledger.billing_mode` | billing mode | `upper.Classification` | Account payment basis: `subscription` (fixed monthly fee) vs `usage-based` (metered spend). | `examples/accounts.fixtures.json:10-13` | `term.ledger.subscription_plan` |
| `term.ledger.invocation_kind` | invocation kind | `upper.Classification` | Execution role of a recorded event, either `main` (primary session) or `subagent` (spawned child agent). | `references/log-formats.md:88`; `SKILL.md:264` | — |

## Token Measurements and Cost Semantics

| Term ID | Label | Upper Class | Definition | Cite | Not to confuse with |
|---|---|---|---|---|---|
| `term.ledger.input_uncached_tokens` | input uncached tokens | `upper.Measurement` | Fresh non-cached prompt tokens (`0` to `9007199254740991`), normalized from tool-specific inclusive or exclusive input counts. | `SKILL.md:302`; `scripts/ledger_store.py:35` | `term.ledger.input_token_semantics` |
| `term.ledger.cache_read_tokens` | cache read tokens | `upper.Measurement` | Prompt tokens served from provider prompt cache in `tokens`. | `SKILL.md:302`; `integrations/muse-mesh/usage.schema.json:161-168` | `term.ledger.cache_write_tokens` |
| `term.ledger.cache_write_tokens` | cache write tokens | `upper.Measurement` | Prompt tokens written to provider prompt cache in `tokens`, split into `cache_write_5m` and `cache_write_1h` by cache TTL where recorded. | `SKILL.md:302`; `scripts/ledger_store.py:35-36` | `term.ledger.cache_read_tokens` |
| `term.ledger.output_tokens` | output tokens | `upper.Measurement` | Generated completion tokens in `tokens`; normalized ledger `output` includes `reasoning` tokens. | `SKILL.md:302`; `scripts/ledger_store.py:36` | `term.ledger.reasoning_tokens` |
| `term.ledger.reasoning_tokens` | reasoning tokens | `upper.Measurement` | Thinking/reasoning tokens in `tokens`, tracked as a subset of output in normalized events. | `scripts/ledger_store.py:36`; `integrations/muse-mesh/usage.schema.json:177-184` | `term.ledger.output_tokens` |
| `term.ledger.total_tokens` | total tokens | `upper.Measurement` | Sum of normalized token categories (`input_uncached + cache_read + cache_write + output`) in `tokens`. | `SKILL.md:302`; `scripts/ledger_store.py:36` | — |
| `term.ledger.tool_call_count` | tool call count | `upper.Measurement` | Count of model tool invocations recorded within a session (`SESSION_COLUMNS.tool_calls`). | `scripts/ledger_store.py:38-39` | `term.ledger.agent_harness` |
| `term.ledger.api_equivalent_cost_usd` | API-equivalent cost USD | `upper.Measurement` | Estimated USD cost (`api_cost_usd`) computed by `report` from token counts and the pricing snapshot's list rates; explicitly not an invoice. | `SKILL.md:53,302`; `references/log-formats.md:88`; `scripts/compile_ai_logs.py:1419` | `term.ledger.logged_cost_usd`, `term.ledger.reported_charge_usd`, `term.ledger.cache_savings_usd` |
| `term.ledger.logged_cost_usd` | logged cost USD | `upper.Measurement` | Cost the harness log itself recorded for a call or session (`cost_usd`); null when the log has none; not a list-price estimate. | `scripts/ledger_store.py:37`; `scripts/compile_ai_logs.py:1141` | `term.ledger.api_equivalent_cost_usd`, `term.ledger.reported_charge_usd` |
| `term.ledger.reported_charge_usd` | reported charge USD | `upper.Measurement` | Actual USD charge reported by a gateway (`charge_source: gateway_usage_cost`), kept separate from list-price estimates. | `integrations/muse-mesh/usage.schema.json:123-136` | `term.ledger.api_equivalent_cost_usd`, `term.ledger.logged_cost_usd` |
| `term.ledger.cache_savings_usd` | cache savings USD | `upper.Measurement` | `cost_if_uncached_usd` (all prompt tokens priced uncached) minus `api_cost_usd` in USD. | `references/log-formats.md:88`; `SKILL.md:302` | `term.ledger.api_equivalent_cost_usd` |
| `term.ledger.pricing_snapshot` | pricing snapshot | `upper.Document` | Dated list-price table (`pricing.json` with `snapshot_date`) used to compute API-equivalent estimates. | `examples/manifest.fixtures.json:4,7`; `SKILL.md:77` | — |
| `term.ledger.input_token_semantics` | input token semantics | `upper.Rule` | Convention tag (`openai-chat` vs `inclusive-cache`) stating whether reported `input_tokens` includes `cache_read_tokens`. | `integrations/muse-mesh/usage.schema.json:114-119` | `term.ledger.input_uncached_tokens` |

## Evidence, Provenance, Consent, and Safety

| Term ID | Label | Upper Class | Definition | Cite | Not to confuse with |
|---|---|---|---|---|---|
| `term.ledger.evidence_class` | evidence class | `upper.Evidence` | Three-tier separation in ledger tables: Class A (per-call records), Class B (tool counters), and Class C (priced estimates). | `SKILL.md:101` | — |
| `term.ledger.provider_request_id` | provider request id | `upper.Identifier` | Native provider request identifier (`request_id`) used for primary append-only event de-duplication. | `scripts/ledger_store.py:37,57-58`; `SKILL.md:213` | `term.ledger.ledger_identity` |
| `term.ledger.ledger_identity` | ledger identity | `upper.Identifier` | Private versioned SHA-256 fallback identity (`claude-ledger-v1`) derived from message ID/UUID or producer path and line number when `requestId` is absent. | `scripts/ledger_store.py:59-89`; `SKILL.md:213` | `term.ledger.provider_request_id` |
| `term.ledger.event_granularity` | event granularity | `upper.Classification` | Record resolution tag (`generic`, `session`) distinguishing sniffed or session-level rows that require cross-checking from native per-call rows. | `references/log-formats.md:72,84`; `SKILL.md:87` | — |
| `term.ledger.assumed_pricing_status` | assumed pricing status | `upper.Status` | Marker indicating an unpublished model was priced using a stated sibling model row in the pricing snapshot. | `SKILL.md:77,103` | — |
| `term.ledger.muse_usage_envelope` | Muse usage envelope | `upper.Document` | Versioned per-invocation JSON record (`schema: mu-usage/1`) emitted by Muse Mesh gateways with `invocation_id`, `operation`, `status`, and `usage_source`. | `integrations/muse-mesh/usage.schema.json:52-107` | `term.ledger.usage_event` |
| `term.ledger.muse_call_status` | Muse call status | `upper.Status` | Closed invocation outcome enum on `mu-usage/1`: `completed`, `failed`, `cancelled`, or `interrupted`. | `integrations/muse-mesh/usage.schema.json:85-92` | — |
| `term.ledger.opt_in_consent_gate` | opt-in consent gate | `upper.Rule` | Default-off switches (`prompts.capture`, `accounts.from_credentials`, `accounts.identifiable`, `archive.raw_logs`, `detect.all_profiles`, `detect.wsl`) requiring explicit operator approval. | `SKILL.md:36-43` | `term.ledger.schedule_consent` |
| `term.ledger.schedule_consent` | schedule consent | `upper.Rule` | Typed operator `yes` (and `yes, I understand` for high-impact runs) bound to a hash of the exact consented manifest and schedule. | `SKILL.md:294-296`; `scripts/schedule.py` | `term.ledger.opt_in_consent_gate` |
| `term.ledger.raw_log_archive` | raw-log archive | `upper.Artifact` | Append-only, gzip-compressed local backup of scanned source log files and tool counters under `~/.ai-usage-ledger/archive/`. | `SKILL.md:39,229-239` | `term.ledger.usage_ledger` |
| `term.ledger.codex_replay` | Codex replay | `upper.Activity` | Repeated parent events emitted when a forked Codex subagent session starts; skipped during de-duplication (`codex_replay_skipped`). | `SKILL.md:84`; `tests/make_fixtures.py:45-49` | — |
