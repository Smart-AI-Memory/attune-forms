# Changelog

All notable changes to attune-forms are documented here. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions
follow [SemVer](https://semver.org/).

## [Unreleased]

### Fixed

- The Claude Code plugin now starts its bundled Python entry point with
  a uv lockfile that pins Forms and its dependencies. Install Python
  3.10 or later and uv, and allow access to the locked PyPI wheels or
  prepopulate an approved uv cache.

## [1.0.0] — 2026-12-04

### Changed

- Adopted the [1.x stability policy](docs/stability.md). The signatures
  and documented behavior of the 46 stable exports are covered throughout
  1.x. The 91 provisional exports can change in a minor release with a
  changelog entry.
- Extended compatibility for `form_to_askuserquestion`, `is_trivial_form`,
  and the `batches` field of `elicitation_render_form` through 1.x.
  Existing callers can keep their imports and response handling. For new
  host integrations, use the profile-aware question renderer and surface
  selector. The earliest possible removal is 2.0.0.

## [0.18.0] — 2026-12-04

### Added

- `attune-forms-rsi start` saves reference images and a baseline preview of
  the stored templates and the all-controls form. Use `attune-forms-rsi
  iterate` to record a subsequent preview and review notes alongside it.

- **Two more claim-drift gates** (`tests/test_docs_drift.py`). The README's
  test-count claim is checked against pytest's COLLECTED total — it had
  rotted to "950+" while the suite passed 1,400 and nothing noticed,
  because the existing gates covered names and construct counts, not
  free-standing numbers. And no version block may repeat a `###` section
  heading: rebasing two branches that both appended to `[Unreleased]`
  produces a duplicate with no conflict markers and no failing test, which
  happened twice on 2026-09-08. The heading gate immediately found a real
  one in `[0.9.0]`, from #63 in August; it is merged here.

### Fixed

- **The README described the wrong mechanism for plugin pinning.** It said
  a plugin update *replaces* `.mcp.json`. The cache is version-keyed
  (`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/.mcp.json`),
  so an update installs a new version alongside and an edit is **orphaned**
  in the old directory, never overwritten — a stale file that still looks
  live. The conclusion is unchanged (the plugin cannot be pinned durably)
  but the reason, and therefore the remedy, is now accurate. Verified
  against the installed cache, where an untouched 2026-08-09 file survives
  five later versions.

### Changed

- Form panels, fields, and selected cards share updated styles. Explicit
  host themes take precedence over system appearance, and visible labels
  and help text identify the controls they describe.

- **`docs/stability.md` records that a `<1.0` upper bound is not
  protection.** Pre-1.0 minors may change provisional surface and remove
  deprecated names, so `>=0.15.0,<1.0` resolves a breaking 0.x release as
  happily as a safe one. Consumers needing protection pin exactly or to a
  patch range.


## [0.17.0] — 2026-09-08

One correction, measured rather than reasoned: the host-question profile
now declares the multi-select escaping its host actually performs, so a
consumer characterizing that codec has a truthful artifact to pin.


### Changed

- **`CLAUDE_ASKUSERQUESTION` declares the escaping it was measured to
  have, which is none.** The profile claimed
  `escaping="json_quote_when_delimiter_or_quote"` for its comma-delimited
  multi-select codec, and no host had ever demonstrated it — the
  2026-09-07 trial fixed the delimiter but exercised only comma-free,
  quote-free labels. A live trial on 2026-09-08 settled it: offering
  `red, green` and `blue` returned **`red, green,blue`**, a bare comma
  join that cannot be told from three atoms, and `say "hi"` /
  `back\slash` came back raw. So the claim was deleted rather than
  confirmed: the codec now declares `escaping="none"` with
  `escaping_verified=True` — verified as *none*, which is what the flag
  asserts.

  The practical effect is unchanged and finally explained. Delimiter- and
  quote-bearing multi-select labels remain inadmissible, but
  **permanently** rather than pending evidence, and the refusal now says
  which case it is: an unverified rule may become admissible once a host
  demonstrates it, `none` never will. Evidence, verbatim, in
  `docs/probes/host-question-escaping-2026-09-08.md`.

  The facet digest moves accordingly; `record_digest`, the stable-surface
  and behavior digests do not.


## [0.16.0] — 2026-09-08

The consuming half of the host-question line, reachable from the MCP
surface — and the release that starts saying what it promises. The public
surface is tiered, promised behavior is pinned by a checked-in record,
the first two deprecations warn, and a running server can finally report
its own version.

### Added

- **A documented way to hold a version.** attune-forms ships default-on
  and unpinned: every install line resolves the newest release and the
  package has no feature flags, so a change reaches every host at once.
  The README now documents the pin for each path — the constraint goes
  inside the `--from` spec, not after the entry point — and states the
  case it could not previously answer: **the Claude Code plugin cannot be
  pinned in place**, because its `.mcp.json` belongs to the plugin
  manager and is replaced on update. Holding a version there means taking
  the server and the skill separately instead of installing the plugin.

  A companion section answers "which version am I running?", including
  the diagnostic that a host reporting something like `1.30.0` under this
  package's name is on a release older than 0.16.0 — the releases whose
  handshake carried the MCP SDK's version instead of their own.

  `test_readme_pinned_examples_match_pyproject` keeps every pinned
  example on the current release. A pin is a hand-maintained claim, and a
  stale one teaches a reader to hold the wrong version.

- **A docs-versus-code gate for documented call SEQUENCES**
  (`tests/test_docs_flows.py`). `test_docs_drift.py` already gates the
  vocabulary — construct counts, real tool names, real function names —
  and it works. It is structurally blind to the defect class that
  actually shipped: on 2026-09-08 three defects reached `main` in one
  day, each passing a 1,433-test suite at 97% coverage, because every
  NAME in the instructions was real and only the SEQUENCE was wrong. The
  tests exercised the working path while the docs described a different
  one, so nothing failed.

  A `<!-- flow: slug -->` anchor in the skill now marks a call sequence a
  reader is told to follow, and a `@flow(slug)` test makes those calls
  exactly as written. Neither side moves alone: an anchor with no test,
  a test with no anchor, and an anchor set that drifts from the
  `.agents` mirror each fail. Ten flows are bound — the five
  surfaces plus host-question inadmissibility, collect, retry and
  cancel, and the offending-fields re-ask.

  Coverage is a completeness rule, not a floor. Every numbered surface
  in the skill's "Choosing a surface" list must carry its own anchor —
  the list is numbered, so the rule is exact rather than heuristic, and
  describing a sixth way to ask now fails until it comes with a flow
  that proves it works. That closed the two real gaps a count check had
  hidden: the MCP Apps surface and the native-elicitation fallback were
  documented and unexercised.

  Verified against the pre-fix code rather than asserted: replayed at
  `6fb61e1` the retry and cancellation flows both fail; at `8c5e9d4` the
  cancellation flow fails. The retry flow also pins the liveness
  property that the field the skill names is the one that ADVANCES the
  budget, which is the third defect — naming `attempt` instead of
  `next_attempt` left it at 1 forever and the bounded re-ask was not
  bounded.

- **The MCP surface reaches the route-active host-question target.**
  `form.host_question` was registered and ratified in 0.15.0 but not
  reachable: `elicitation_render_form` rendered through the
  compatibility-only projection, so the answer bindings AF-2 retains had
  no consumer on the wire. Both directions are now wired.

  `elicitation_render_form` returns `host_question` (the payload for the
  host's own question control), `host_question_admissible`, `profile_id`
  and `response_correlation`. A form the profile cannot carry returns
  `host_question_admissible: false` with `host_question_problems` naming
  what it cannot carry — the same rule as the renderer: a named problem,
  never a silent truncation. The profile is read from the registry's
  route-active target rather than hardcoded, so the server renders
  against the profile the registry ratifies.

  `elicitation_collect_response` accepts `host_response`, a raw reply
  from the host's question control, and decodes it to typed answers.
  **The bindings are re-derived by rendering the same form again, not
  round-tripped through the host**: the renderer is pure, so the
  bindings are identical, and a binding the host could edit would not be
  a binding. `freeform` carries Other text; `attempt` carries the
  profile's validation budget across stateless calls; `cancelled: true`
  says the user dismissed the prompt, which is not the same as a reply
  of the wrong shape — and it stands alone, since a dismissed prompt
  has no reply to send with it. A validation failure returns
  `next_host_question`, `next_attempt` and `answered_so_far` — a bounded
  re-ask of just the offending questions, plus the reply so far. All
  three go back on the next call — with the result's `next_attempt`
  sent as `attempt`, since `attempt` is the turn that just finished
  and resending it never advances the budget. Decoding is
  fail-closed, so without the carry a narrowed reply cannot decode
  against the full form and every question not re-asked reads as a
  missing key.

  Additive throughout. `batches` is still returned — the tool
  description and the skill both promise it, so it retires with
  `form_to_askuserquestion` no earlier than 0.18.0 — and the typed
  `answers` path is unchanged. `answers` is no longer schema-required,
  since requiring it would force a `host_response` caller to send both;
  the handler names the one-of rule instead, and refuses both or neither.

- **`attune_forms.host_question_adapter`** — the consuming half of the
  host-question line (attune-ai host-surface-parity AF-2, Task 2). AF-2
  shipped the renderer and its retained `QuestionAnswerBinding`s; this is
  the return path they exist for, and the only place a raw host response
  is touched.
  - **`decode_host_question_response(form, batch, profile, raw)`**
    correlates a raw response back to typed answers through the bindings
    and the profile's declared codec alone. Every value is reached
    through a binding or named as a problem: an atom matching no emitted
    option, a key matching no binding, a missing key, keys colliding
    under the declared normalization, a repeated selection, a response
    that does not re-encode to itself under `canonical_reencode`, and
    quoting the host has not demonstrated (`escaping_verified` false) are
    all named failures, never partial answers. The unanswered marker
    omits its question rather than guessing it. The reserved Other is
    recorded in `other_selected` with any separately-delivered text in
    `freeform`, and is deliberately never laundered into `answers` — it
    is the host user rejecting every offered option. `raw=None` is
    cancellation when the profile declares it. The form is a parameter
    because one source question can emit several host questions and
    multi-select is a property of the emitted question; re-deriving the
    flat controls is deterministic and spared the shipped binding a
    field it would carry for one consumer.
  - **`host_question_turn(...)`** decodes, validates through the form's
    own `collect_form_response`, and licenses a bounded re-ask under the
    profile's `validation_feedback` and `max_validation_attempts`. It is
    stateless — the caller carries `attempt` — so the budget is auditable
    from the receipts alone. A re-ask narrows to the offending questions
    only when every problem names one, and falls back to the whole form
    otherwise. An undecodable response is terminal rather than retried:
    a response that will not correlate does not correlate on a retry.
  - **`HostQuestionReceipt`** binds each turn to the digest of the facet
    it decoded against, so a receipt cannot be silently re-read against a
    profile that has since changed.

### Changed

- **`registry_digest` moved** (`bc7ebe8a…`). The sweep allowlist is a
  digest input, and it gained `_form_to_askuserquestion` — the body
  behind the registered `form.askuserquestion` target. A deprecation
  shim's private implementation has not escaped the registry, since the
  projection is still registered under its public name;
  `AllowlistEntry`'s docstring now says so rather than describing only
  the not-really-a-projection case. Wiring `handle_render_form` to the
  route-active target did NOT remove the caller or this entry, contrary
  to what this entry first claimed: `batches` is a documented key and
  retires with `form_to_askuserquestion` at 0.18.0, so the private alias
  still has a caller until then.

- **The workspace vocabulary is now stable surface** — 17 names
  (`WorkspaceView`, `WorkspaceAction`, the binding and response types,
  `collect_workspace_action`, `workspace_from_dict`,
  `workspace_action_contract`, and the two projections). Promoted by
  chair ruling on 7 releases with no removal, rename or `### Changed`
  entry since v0.9.1, a canonical fixture, and an external consumer in
  attune-ai.

  This **waives the drafted 30-day soak** (10 days elapsed), recorded
  here as `docs/stability.md` requires rather than waived quietly. The
  30-day figure was drafted the same day and was a proxy for "has it
  stopped moving", which 7 unchanged releases answers directly.
  `workspace_to_headless` (v0.14.0) stays provisional: the promotion
  covered the vocabulary, not every projection.
- **`FormValidationError` carries structured attribution.** A new
  `field_problems` pairs each problem with the question id at fault, or
  `None` where it belongs to no single question; `fields` and
  `fully_attributed` derive from it. `problems` is unchanged, and a
  raiser that passes only `problems` attributes nothing and reports
  `fully_attributed` false — so every existing caller, including the
  attune-ai mirror, behaves exactly as before. Without this a re-ask
  could only regex ids out of prose.

### Deprecated

- **`form_to_askuserquestion`** and **`is_trivial_form`**, both scheduled
  for removal no earlier than 0.18.0 with replacements named in
  `attune_forms.stability.DEPRECATED`. The first is the
  compatibility-only projection superseded by `form_to_host_question`;
  the second is vestigial, since 0.15.0 stopped routing on triviality.
  Both still work. This is the changelog's first `### Deprecated`
  section — no deprecation cycle had ever been run.

  Both now emit `DeprecationWarning` naming the replacement, so the
  policy's requirement is met in the release that declares them and the
  due-date gate passes at 0.16.0. Behavior is unchanged — a deprecation
  is a schedule, not a change.

  `form_to_askuserquestion` needed the care its registry target implies.
  The projection moved to a private `_form_to_askuserquestion`; the
  public name is now a shim that warns and delegates. The registry still
  targets the public name, so `record_digest` and the compatibility
  contract are untouched. `handle_render_form` — this package's one
  remaining caller, still on the compatibility projection because AF-2's
  route-active target is not wired to the MCP surface yet — uses the
  private alias, since a warning about our own internal choice is noise
  a consumer cannot act on.

- **This package's own deprecations are pytest errors.** A new internal
  or accidental use of deprecated surface fails rather than scrolling
  past in a warning summary; third-party `DeprecationWarning`s are
  untouched. `tests/conftest.py` carries the one reviewable list of
  modules that exercise the deprecated surface deliberately, and a test
  fails on a stale entry so the list shrinks as the calls go.

### Fixed

- **The MCP handshake reports this package's version, not the SDK's.**
  `Server("attune-forms")` passed no version, and the SDK's signature is
  `Server(name, version=None, ...)` — with `version=None` it fills
  `serverInfo.version` with its own, so a host asking which attune-forms
  it was talking to was told `1.30.0`. The package also had no
  `__version__`, so there was no answer available from Python either.
  `attune_forms._version` now resolves it and `mcp_server` passes it
  through. Resolution prefers a sibling `pyproject.toml` that declares
  this project over installed metadata: in a source checkout a
  *different* attune-forms may be pip-installed in the same interpreter,
  and reporting that one is exactly the version skew this exists to
  expose. `__version__` is not part of the tiered public surface and
  stays out of `__all__`.

  This matters because attune-forms ships default-on and unpinned —
  every documented install path is
  `uvx --from 'attune-forms[mcp]' attune-forms-mcp` with no version
  constraint — so hosts resolve whatever is newest and several versions
  can sit on one machine at once. Hosts and consumers that recorded the
  old `serverInfo.version` were recording the MCP SDK's number.

## [0.15.0] — 2026-09-07

The host-question line (attune-ai host-surface-parity AF-2): a host's
built-in question control described as an installed profile facet, a pure
admissibility predicate and renderer with retained answer bindings, one
route-active host-native registry target, and the router's default flipped
to the host's own control (attune-ai D15/D16).

### Added

- **`HostQuestionProfile` facet on `InteractionProfile`** (`host_question`,
  optional). Declares question/option/header limits, multi-select, the
  reserved Other label and where free text arrives, cancellation,
  validation-feedback delivery with a finite attempt cap and response
  deadline, closed text-normalization algorithms, the raw multi-select
  response encoding (`MultiSelectEncoding`), the recommended-label suffix,
  the host's unanswered marker, and profile-declared inadmissible types.
  The containing profile `id` is the sole identity. `serialize()` is the
  digest input; every field changes it.
- **`CLAUDE_ASKUSERQUESTION`**, the installed profile for Claude Code's
  built-in `AskUserQuestion`, from the 2026-09-07 desktop live trial: four
  questions, two to four options, a 12-character header, multi-select
  returned as labels joined by a bare comma, Escape cancels, a skipped
  question returns `[No preference]`, ranking inadmissible by ruling.
  `INTERACTION_PROFILES` and `installed_profile()` look profiles up by id.
- **`host_question_admissibility(form, profile)`** and
  **`form_to_host_question(form, profile)`** in `attune_forms.host_question`:
  the pure pre-render predicate and the renderer returning a frozen
  `HostQuestionBatch` (host-visible `payload` plus immutable
  `QuestionAnswerBinding`s: stable question id, emitted ordinal, exact
  emitted text, ordered emitted-label/response-atom/option-id triples).
  Recommended options partition first with the suffix as part of the
  bound atom; help text and inference provenance fold into the emitted
  question text; headers derive from ids and fall back to `Q<n>` rather
  than truncate; within-question and reserved-Other collisions, duplicate
  emitted text under emitted-text correlation, controls with no host
  equivalent, and over-cap forms are named problems, never truncations.
  A direct call on an inadmissible form returns `None`. No raw-host
  decoder ships; correlation, Other/cancellation decoding, feedback,
  retries and receipts belong to the consuming server adapter.
- **Registry**: the route-active `form.host_question` target
  (`route_roundtrip`, profile `claude-askuserquestion`) beside the
  unchanged compatibility-only `form.askuserquestion`; `HostQuestionBatch`
  joins the closed projection-output vocabulary; a route-active target
  must resolve to an installed profile carrying the facet; `RendererTarget`
  gains an optional per-target `fixture`; `render_fixture()` executes a
  target on its fixture the way a clean-wheel probe does.
- **Canonical fixtures**: `canonical_host_question_form()`,
  `canonical_host_question_answers()` and
  `canonical_host_question_response()` (a raw host response built only
  from the bindings and the declared codec), all bound by `fixture_digest`.

### Changed

- **`select_form_surface` default is now the host's own control.** After
  the capability floor, the no-portable-control rule and keyboard mode,
  a form the installed host-question profile admits routes to `"ask"`
  (reason `host_native_default`); a form it cannot carry (over the
  question or option caps, a ranking, an uncorrelatable duplicate
  question, a free-text field) routes to `"widget"` (reason
  `host_inadmissible`). Triviality no longer routes; `is_trivial_form`
  stays exported. `needs_widget` is unchanged.

## [0.14.0] — 2026-09-06

The renderer-registry line (attune-ai host-surface-parity AF-1): every
production projection inventoried, a no-escape sweep, a production HEADLESS
workspace projection, digests for a consuming gate, and non-Claude host
install paths.

### Added

- **Renderer registry, no-escape sweep and production HEADLESS
  workspace projection** (attune-ai host-surface-parity AF-1, D10/D12).
  `RENDERER_REGISTRY` is the public, non-empty inventory of every
  production projection: the standalone-form record (RICH
  `form_to_widget_html`, PORTABLE `form_to_markdown`, HEADLESS
  `form_to_elicitation_schema`, and the legacy `form_to_askuserquestion`
  as a compatibility-only host-native target bound to a fixed contract id
  and shape digest) and the generic-workspace record (RICH, PORTABLE, and
  the new `workspace_to_headless` — one deterministic JSON-safe mapping
  carrying the complete view, the full form schema when present, the
  binding, and the response contract; never an action-id list).
  `sweep_production_renderers` scans the package for every callable that
  accepts a form or workspace view and returns one of the closed
  `projection_output_types`, plus every `form_to_*` / `workspace_to_*`
  name, and requires each to be exactly one registry target, exported,
  or on the small rationale-bearing allowlist; unresolved annotations
  and stale allowlist entries fail closed. `record_digest`,
  `registry_digest` and `implementation_digest` (cycle-safe closure of
  package-local symbols) let the consuming gate lock a released
  artifact. `canonical_fixtures` ships the fixtures in the wheel, with a
  closed one-rule normalization set (the widget's per-render telemetry
  token). AF-1 exposes no route-active host-native target. Version
  advanced to 0.14.0; publishing remains a separate release action.
- **Non-Claude host install paths** (attune-ai host-surface-parity D10,
  2026-09-06). The README documents `codex mcp add …` plus the Codex
  skill install and the generic MCP-client JSON (the plugin's own
  `.mcp.json`, verbatim). `.agents/skills/forms/SKILL.md` mirrors the
  plugin skill byte-for-byte for agents that read the `.agents/`
  convention (Antigravity, Codex inside a checkout); the mirror and the
  README's install lines are drift-guarded by
  `tests/test_agents_skill_mirror.py`.

## [0.13.0] — 2026-09-05

Template-bound forms (attune-ai attune-forms-plugin spec, Phase 5): stored
templates cast server-side through every form-taking MCP tool, an authoring
preview over the production renderer, and a cast-every-template gate.

### Added

- **Authoring preview for stored templates (spec R5.4).**
  `python -m attune_forms.preview --open` (or the `attune-forms-preview`
  console script) casts every stored template with its `example_slots`
  and renders each through the PRODUCTION `form_to_widget_html` into one
  standalone page — host design tokens for light and dark, a theme
  toggle, and a `sendPrompt` stub that shows the payload the widget posts
  — so a template edit is seen as users will see it. Preview casts
  suppress form telemetry, so they never count toward the
  `form_build.source` adoption meter.
- **Fused template path on every form-taking MCP tool (spec R5.2).**
  `elicitation_render_form`, `elicitation_render_widget`,
  `elicitation_collect_response` and `elicitation_ask` accept
  `template: <name>` + `slots: {...}` in place of `form`: the server loads
  the stored template, casts the slots, validates and renders in ONE call,
  so neither the form schema nor the HTML transits the agent's context.
  Exactly one of `form` / `template` is accepted — both, neither, or
  `slots` without `template` come back as listed problems, never a raise —
  and a template-cast collection carries the name as
  `FormResponse.template_id`. The `form_build.source = template:<name>`
  stamp `form_from_template` already emits makes adoption measurable.
  Schema and behaviour mirror attune-ai's server (D3).
- **`example_slots` on stored templates (spec R5.3).** Stored templates carry `example_slots` — one representative value per
  declared slot — and `template_example_slots(name)` exposes them, so a
  drift test can CAST every shipped template with `form_from_template` and
  validate the form the substitution actually produces. A template without
  them fails that test rather than shipping uncastable. (attune-ai
  attune-forms-plugin spec R5.3, D7.)

## [0.12.3] — 2026-09-04

Correct display correlation and expose acceptance events for host latency
measurement while preserving legacy submissions.

### Fixed

- Form render/submission telemetry now joins a unique display instance instead
  of matching repeated displays by form definition. Duplicate submissions and
  legacy events without an instance token cannot create misleading wait samples.
- Optional workspace instance metadata and separate render/accepted events let
  host adapters report successful transitions without recording answers or
  using telemetry metadata to authorize actions.

## [0.12.2] — 2026-09-02

### Fixed

- Consequential form and action-response submits now use an inline, visible
  two-click confirmation instead of `window.confirm`, which can stall or remain
  hidden in sandboxed MCP App hosts. Editing a response disarms the pending
  confirmation before a payload can be submitted.

## [0.12.1] — 2026-09-02

### Fixed

- The PyPI project overview now presents the 0.12 action-scoped workspace
  responses, atomic multi-item decisions, and interaction conformance harness
  instead of the stale 0.11 project-path highlights.

## [0.12.0] — 2026-09-02

### Added

- Workspace actions can declare action-scoped response fields that reuse the
  existing form grammar and validator. Widget, Markdown, headless, and MCP
  stdio surfaces return the same normalized response mapping, while action-only
  rendering remains byte-compatible with 0.11.1.
- `workspace_action_contract` exports the complete immutable action and field
  projection for revision-bound host digests. This enables atomic multi-item
  decisions such as Roundtable's `3 + 3 + 1` ruling batches without moving
  command authority into the renderer.
- A capability-based workspace conformance harness now checks structural DOM,
  keyboard traversal, constrained viewports, projection parity, submitted-view
  retention, and separately attributed cold/warm latency phases. Reports retain
  raw samples plus p50/p95/p99 aggregates; missing or unavailable evidence can
  never produce a passing result.
- `attune_forms.bridge.form_to_widget_html` now resolves lazily from the
  bridge namespace alongside `form_to_askuserquestion`. The package root
  remains the preferred import path; lazy resolution preserves the existing
  bridge-to-widget dependency direction and avoids a circular import.

## [0.11.1] — 2026-08-31

### Fixed
- Consequential workspace actions now use an inline two-click confirmation
  instead of `window.confirm`, which is unavailable in sandboxed MCP App
  hosts. Choosing another action disarms and restores the pending action.

## [0.11.0] — 2026-08-30

Project path selection becomes a reusable form capability while preserving
manual entry and portable fallbacks.

### Added
- **Path-aware text fields** — `path_kind` selects file, directory, or either,
  while `path_options` carries host-validated project-relative choices.
- **Searchable Browse modal** — widget forms render a polished, accessible path
  picker with Safari/Chrome-compatible overlay behavior, filtering, Escape and
  backdrop closing, focus management, and escaped option labels.
- **Template support** — `FieldSlot.path_kind` lets intake templates request
  the same picker without post-build mutation or form-id drift.

### Changed
- `FORM_THEME_CSS` budget raised 12 KB → 16 KB for the isolated path-picker
  family (chair-ratified 2026-08-30); forms without path fields do not emit it.

## [0.10.0] — 2026-08-30

### Added
- **Portable MCP Apps transport** — capability-aware tool metadata links
  form and workspace renderers to one self-contained `ui://` resource.
  User actions post back through the existing validation tools, and only
  validated results are offered to host model context. Non-supporting and
  partially supporting hosts retain the meaningful structured/text result
  and name the manual fallback visibly.

## [0.9.1] — 2026-08-29

### Added
- **Bound workspace action round trips** — optional workspace id,
  revision, contract hash, and one-render nonce context is preserved by
  widget and Markdown renderers. The strict collector accepts only an
  action defined by the rendered view, requires explicit confirmation
  where declared, and rejects stale or fabricated context without
  authorizing or executing the action.
- **Workspace dictionary and MCP boundaries** —
  `workspace_from_dict` rejects unknown keys throughout the closed view
  grammar. `elicitation_render_workspace` and
  `elicitation_collect_workspace_action` expose the same render/collect
  pattern as forms, with a non-mocked stdio round-trip receipt.

## [0.9.0] — 2026-08-29

### Added

- **Fix-first command workspace grammar** — four portable state views
  (`intake`, `preview`, `execution`, `receipt`) compose the existing
  validated `FormSchema` with a closed display-block vocabulary and stable,
  host-dispatched actions. Widget and Markdown renderers preserve the same
  view/action return contract without accepting executable callbacks or
  arbitrary HTML.
- **Provider-neutral semantic token artifact** — versioned light/dark color
  roles, typography, spacing, radius, motion, and control targets are loaded
  from packaged JSON and exposed as a recursively immutable mapping. Shared
  form CSS and separately-budgeted workspace CSS project from that source.
- **Workspace showcase and hostile-boundary receipts** — all four views,
  every form construct, and every display block are exercised. Tests parse
  emitted action JavaScript with Node, reject script-context action values,
  calculate WCAG AA dark-action contrast, pin explicit confirmation parity,
  and enforce independent form/workspace CSS budgets.

### Changed

- Form widget and portable Markdown renderers accept optional stable action
  and view context, action-specific labels, workspace-owned titles, and
  explicit-action consequences while retaining their existing defaults for
  standalone callers.
- `FORM_THEME_CSS` budget raised 10 KB → 12 KB (chair-ruled
  2026-08-28) for the shared `ae-detail-block` rule in `CSS_BASE`; a
  trim to fit under 10 KB was offered and declined. Current size
  10,263 B. The cap remains a design decision, not a ratchet.

### Fixed

- Display-action widgets now emit valid JavaScript, disable actions after
  dispatch, announce success through a live region, and send the same fenced
  sentinel grammar as form-backed views.
- Dark workspace tokens retain host-variable fallbacks, embedded forms inherit
  the workspace profile, and primary-action foregrounds meet WCAG AA.
- Runtime enum guards, Markdown structural escaping, code-language validation,
  evidence-table scopes, stable instance ids, and recursive token freezing
  close the contract and accessibility gaps found by cross-review and the
  three-seat release-readiness roundtable.
- **Multi-line item `detail` kept its shape on both rendering surfaces**
  (round table `q-forms-hunk-review-001`, 2026-08-28). A `detail`
  carrying more than one line — a diff hunk, a log excerpt — was
  corrupted on the way out:
  - **Widget**: it rendered as an inline `<span>` inside a flex row with
    no `white-space` rule, so HTML folded its newlines and leading
    indentation into single spaces and a diff arrived as one run-on
    line. A multi-line detail now renders as an `ae-detail-block` —
    full-width, `white-space:pre-wrap`, monospace. Fixed across
    `triage`, `assumption_review`, `progress` and `confirm` through one
    shared `widget._detail_html` helper and one `CSS_BASE` rule. A
    single-line detail still renders as the same inline span it always
    did (output byte-identical).
  - **Markdown**: it was interpolated into the item's bullet line, so
    every line the detail started with `-` — every removed line of a
    diff — parsed as a NEW bullet, and a `suggested` suffix landed on
    the detail's last line. A multi-line detail now renders as an
    indented code block under the bullet, with the suffix left on the
    bullet. The block is INDENTED rather than fenced because
    `_defuse_fences` breaks every three-backtick run in author text to
    keep the reply skeleton's boundaries; for the same reason an
    author's own ` ```lang ` wrapper is stripped rather than rendered
    as defused noise. Fixed for `triage`, `assumption_review` and
    `confirm` consequences.

## [0.8.0] — 2026-08-24

Per-stage form telemetry: the lifecycle is now measurable end to end
(chair-approved 2026-08-24, route "measure first" — the prior log had
only `form_surface` and a bare `form_submitted`, so per-stage latency
was not computable).

### Added
- **`FormSchema.form_id`** — a telemetry join key on every parsed
  form. An explicit top-level `"form_id"` in the definition wins
  (short `[A-Za-z0-9._-]` token, validated); otherwise
  `form_from_dict` derives a deterministic content hash, so the
  render call and the collect call — which each re-parse the same
  dict — land on the same id without the agent threading anything.
- **Stage events** in `~/.attune/telemetry/form_events.jsonl` (same
  append-only JSONL, consent gates, and 5 MB rotation):
  - `form_build` (`form_id`, `source`: `"dict"` or
    `"template:<name>"` — the V7 template-adoption signal,
    `question_count`) — emitted by `form_from_dict` /
    `form_from_template` on every successful cast.
  - `form_rendered` (`form_id`, `duration_ms`, `html_bytes`) —
    emitted by `form_to_widget_html`.
  - `form_submitted` now carries `form_id` (the MCP collect handler
    passes it; the zero-arg form stays valid for older callers).
  - `form_surface` records also carry `form_id`.
- **`stage_latency()`** — reads the log back as per-stage p50/p95:
  render cost from each `form_rendered`'s own `duration_ms`, and the
  user-facing wait as first `form_rendered` → first `form_submitted`
  per `form_id`; plus build/render/submission counts and the
  cast-source mix.
- `log_form_build` / `log_form_rendered` log helpers (same
  never-raises contract), shared `_append` write path.

### Changed
- `form_from_dict` accepts a keyword-only `source` (default
  `"dict"`); `form_from_template` passes `template:<name>`.

## [0.7.0] — 2026-08-20

The output of a four-stage library review (checkpoint-1 sweep, a
bridge.py pilot, two adversarial confirmation passes) plus a
dynamic-forms architecture review — 23 confirmed correctness fixes,
policy single-sourcing, and drift catchers so the grammar cannot
silently rot again.

### ⚠️ Breaking
- **Stricter input validation now REJECTS input earlier versions
  silently accepted.** Three tightenings can surface as a
  `FormValidationError` where 0.6.0 returned clean:
  - An unknown **definition** key — a typo'd or unrecognized field- or
    top-level key in a form dict (`{"type": "number", "maximun": 10}`)
    — is now a named problem, and the mirrored MCP `inputSchema`
    carries `additionalProperties: false`. Previously the stray key was
    dropped and the field built without the intended constraint.
  - An unknown **answer** key against an optional-with-default field is
    named instead of silently collecting the default.
  - Supplying an expanding question's answer both canonically and as
    dotted keys is a named contradiction instead of the canonical value
    silently winning.
  Migration: remove stray keys from form definitions and answer maps;
  every rejection names the exact offending key. **Downstream mirror:**
  attune-ai hand-maintains its own copy of these MCP tool schemas and
  must re-sync `additionalProperties` (tracked as a fast-follow).

### Added
- Widget gate parity pin (architecture review finding F2, 2026-08-20):
  the submit script's client-side required-field gate (incomplete
  rulings boards, unfilled ranking slots, blank `edit` text, the
  optional partial-ranking block) is now ported rule-for-rule into the
  round-trip simulator and asserted equivalent to the server
  validators — for every construct × fill state, the gate blocks the
  post exactly when `collect_form_response` would reject the payload.
  A structural anchor check also pins the DOM attributes the gate
  queries (`data-required`, `[data-item]`, `data-rank-n`) to what the
  renderer emits. Tests only — no behavior change; the previously
  untested drift class (gate lets an invalid answer post, or blocks a
  valid one, after the widget is dead) now fails red in CI
- Drift guards batch (architecture review findings F1/F6/F9,
  2026-08-20):
  - `tests/test_grammar_completeness.py` — the F1 pin: every
    `QuestionType` member must carry a row in the completeness tables
    (widget collect mode + a wrong-shaped answer), and each of the
    four surfaces must emit construct-specific output for it — a
    construct wired into only three surfaces, or a new type added
    without updating the tables, fails red instead of silently falling
    through a default branch
  - `tests/test_docs_drift.py` — the grammar's hand-maintained docs
    tracked mechanically: README's spelled-out construct count and
    per-construct coverage, SKILL.md's coverage of every question
    type, and every MCP tool / `x_to_y` library function the skill
    names must actually exist (the count had already rotted by hand
    once, commit 543a7a0)
  - `docs/adding-a-construct.md` — the ~19-touchpoint checklist for a
    new construct, with the review's accept-and-pin ruling and the
    rejected registry/base-class alternatives recorded
  - Surface-decision authority stated where it was only implicit
    (F9): `select_form_surface` docstring and README now say the
    router is advisory in the shipped plugin — the agent's MCP tool
    choice is the effective decision and the router runs after the
    fact for telemetry agreement; binding only for library consumers
    routing their own calls

### Changed
- 0.6.x cleanup batch (architecture review findings F4/F5/F7,
  2026-08-20) — single-sourcing and schema hygiene, output
  byte-identical (pinned by the characterization suite):
  - The last policy duplications moved into `models`:
    `BOOLEAN_OPTIONS` (was defined independently in bridge and
    widget), `recommended_first()` (was implemented three times —
    widget, markdown surface, and inline in `to_ask_user_format`),
    `RATIONALE_HEADERS` and `PROGRESS_STATUS_ICONS` (each surface
    carried its own copy with a "matches the widget" comment nothing
    enforced). New `tests/test_single_sourcing.py` pins the
    single-sourcing per surface
  - `bridge._CONFIRM_DEFAULT_OPTIONS` deleted — the bridge now
    consumes `models.CONFIRM_DEFAULT_OPTIONS`, making the 0.5.0
    changelog's single-sourcing claim true
  - The MCP `_field_schema` types its object-array extras
    (`progress_items`, `triage_items`, `consequences`, `assumptions`)
    and gains a drift test: every `QuestionType` value must appear in
    the schema's type enum and every `FormQuestion` field in its
    properties (the prose description stays hand-written on purpose)
  - Stale docstrings corrected: `keyboard_mode_enabled` and the
    package overview now document `ATTUNE_FORMS_KEYBOARD_MODE` as the
    preferred override with `ATTUNE_KEYBOARD_MODE` as the legacy
    fallback, matching what the code reads
- `collect_form_response` rejects unknown top-level answer keys,
  naming them — a typo'd key against an optional-with-default field
  used to silently collect the default. Keys inside an expanding
  question's dotted namespace (`"<id>.<key>"`) remain exempt
- A directly-built CONFIRM (constructed in Python rather than through
  `form_from_dict`) now defaults its options to the two-way gate
  (`Approve` / `Abort`) like every other construction path — before,
  it rendered a gate nothing could approve (0.5.0 review, queued with
  the cleanup batch); `CONFIRM_DEFAULT_OPTIONS` is single-sourced in
  `models`
- A directly-built item-keyed construct carrying the wrong `suggested`
  shape (a list where a mapping belongs) degrades to "no suggestion"
  on every surface instead of crashing the elicitation schema
- Widget submit script reworked from a per-ftype if/else reader into a
  `data-collect` attribute switch (0.5.0 cleanup batch): each rendered
  field now carries `data-collect`
  (`value` / `checked-one` / `checked-many` / `rulings` / `ranked` /
  `rulings-with-text`), emitted at render time from a per-type map, and
  the script switches on that attribute — so a new construct type that
  answers like an existing one registers its mode in `_COLLECT_MODES`
  and needs NO script edit. The round-trip simulator mirrors the same
  switch; the drift catcher now pins the emitted modes against the
  script's cases. Posted payloads are unchanged
- Item-keyed expansion unified (0.5.0 cleanup batch): every surface —
  AskUserQuestion payloads, the elicitation schema, markdown rows and
  skeleton, the widget rows, and the validators — iterates TRIAGE and
  ASSUMPTION_REVIEW rows through one set of shared helpers
  (`expansion_items` / `suggested_pick` / `item_context` in `models`),
  so the item set, its keys, the suggested lookup, and the context
  line can never differ between surfaces. Rendering output is
  byte-identical; presentation stays per-surface

### Fixed
- Unknown DEFINITION keys are now named problems instead of silently
  ignored (confirmation-pass-1 chair ruling, 2026-08-20): a typo'd
  field key (`"maximun": 10`) built a bound-less field that validated
  any answer clean. `form_from_dict` rejects every unrecognized
  top-level and field-level key (`unknown definition key '...'`,
  mirroring #37's answer-side wording; the `label`/`questions` aliases
  stay accepted), and the MCP `inputSchema` declares
  `additionalProperties: false` on both the form and field objects so
  the SDK gate agrees with the parser. The schema is D3-mirrored to
  attune-ai — the mirror must pick up `additionalProperties` at the
  next release-gated re-sync
- Supplying an expanding question's answer both canonically and as
  dotted keys (`{"t": {...}}` plus `"t.i2": "skip"`) is a named
  validation problem instead of the canonical answer silently winning —
  the contradicting dotted value used to vanish, the same silent-drop
  class #39/#40 named for rank slots (chair ruling on
  confirmation-pass-1, 2026-08-20)
- A DELIBERATION whose `endorsements` is the empty mapping `{}` is a
  named definition problem — it satisfied the required check vacuously,
  yielding exactly the "just a decision, no endorsements" the field
  exists to prevent (chair ruling on confirmation-pass-1, 2026-08-20)
- Documented (chair ruling to keep, 2026-08-20): an explicit empty
  answer (`""`, `[]`, `{}`) on a field with a `default` collects the
  default — empty is the accept-the-default gesture, indistinguishable
  from an untouched prefill, so a surface needing a clearable field
  must not prefill it via `default`
- Author-supplied field text can no longer desync the markdown reply
  skeleton (confirmation-pass-2 needs-a-look, 2026-08-20 — the LOUD
  sibling of the pass-2 silent-injection fix). A literal triple-backtick
  fence inside a label, help text, or OPTION used to open a stray code
  fence in the rendered form, so the trailing `answers` skeleton was no
  longer cleanly delimited and paste-back failed loudly ("fenced code
  block is not valid JSON"). Every author/host line rendered by
  `form_to_markdown` and the `problems_to_markdown` re-ask is now defused
  — runs of three+ backticks get a woven zero-width break so no ```
  substring survives, while inline `` `code` `` (runs under three)
  renders untouched. A fence-bearing value that reaches the JSON skeleton
  itself (a default/recommended/suggested option carrying a fence) has
  each backtick emitted as the JSON unicode escape `\u0060`, which
  `json.loads` restores on ingestion, so the skeleton's own fence stays
  intact and exact option matching is unchanged. The widget surface
  HTML-escapes and was already immune
- **Directly-built D2 gate with a `default` can no longer pass
  unanswered** (checkpoint-2 promoted item, 2026-08-20 — empirically
  confirmed). The no-`default` rule for the two-way constructs (confirm,
  ranking, assumption_review) was enforced ONLY definition-side in
  `form_from_dict`. A `FormQuestion` built directly (dataclass
  constructor, bypassing `form_from_dict`) with `default="Approve"`
  slipped past it, and then `collect_form_response({})` auto-injected
  the default — so an UNANSWERED confirm gate collected as *approved*
  with no user act, defeating the gate CONFIRM exists to enforce. The
  prohibition now also lives on the collect/inject path
  (`collect_form_response`), where it can't be bypassed: a directly-built
  confirm / ranking / assumption_review carrying a `default` is rejected
  (`FormValidationError`, wording consistent with the definition-time
  message) instead of injected. Defense in depth: the elicitation schema
  no longer emits a `default` for those construct types either, so a
  bypassing question can't pre-select approval in the client dialog
  (this also stops a stray `default` from clobbering a ranking's
  legitimate `suggested`-derived schema default).
- Confirmation-pass-1 needs-a-look items (library review, 2026-08-20):
  - `submission_count()` and `inference_rate()` accept the same
    optional `home` argument as sibling `surface_mix()` — a
    configured-home reader (the ops dashboard) now reads the store it
    displays instead of the process-env one
  - `inference_rate()` skips a line with a FRACTIONAL count
    (`question_count: 2.7`) as malformed instead of silently
    truncating it — the same skip-whole-line class as negative and
    non-numeric counts; an integral float (`5.0`) still counts
  - MCP `handle_collect_response` called as an import (the attune-ai
    mirror path, which the SDK's stdio jsonschema gate does not cover)
    names a non-dict `answers` argument through the module's own
    `{success: false, problems: [...]}` contract instead of raising a
    raw `AttributeError`/`TypeError`
- A declared slot name outside the placeholder grammar (e.g. `Who`,
  `café`) is named as the real problem — "not a valid placeholder name
  (lowercase [a-z][a-z0-9_]*)" — instead of the factually-false
  "declares unused slot" it produced even when the literal `{Who}` text
  was present in a field (confirmation-pass-1 needs-a-look, 2026-08-20)
- Confirmation-pass-2 batch (library review, 2026-08-20 — all five
  findings empirically confirmed before fixing):
  - **Silent answer injection closed**: the markdown re-ask
    (`problems_to_markdown`) now ends in a trailing `answers` skeleton
    for the re-asked fields, restoring the last-block-wins invariant
    `form_to_markdown` relies on. A fenced `answers` block quoted
    inside an offending field's author-supplied text was the only JSON
    candidate, so a user quoting the re-ask back ingested answers they
    never typed with no problem named
  - A BOOLEAN field's elicitation schema is a `["Yes", "No"]` string
    enum, not `{"type": "boolean"}` — the validator accepts only
    Yes/No, so the boolean projection was unanswerable in both
    directions (a conformant client's `true`/`false` bounced at
    collect; the only collectable answers violated the schema)
  - Intake prefill: the "was the prefill applied?" check is by
    identity, not equality — a self-unequal prior answer (`nan != nan`)
    slipped past the `!=` guard and reopened the whole-build crash the
    prefill fold otherwise closes
  - `inference_rate` skips a record with more inferred fields than
    total fields, the same malformed-record class as negative counts —
    one such line had pushed `inferred_share` to 10.4
  - The markdown assumption merge applies the collect fold's
    `set(current) == {"edit"}` guard: a quoted non-edit dict ruling
    (`{"keep": true}`) beside a typed text lane is no longer silently
    laundered into a valid `{"edit": …}` that this surface alone
    accepted while the collect path names it
  - A display-only PROGRESS field (no blocked options) no longer
    projects to `{"type": "string", "enum": []}` in the elicitation
    schema — an empty enum is a property no value can satisfy (an
    unanswerable field, or a whole-schema rejection on a strict
    client). Such a report is narrated, not answered, so it is now
    skipped from `properties`/`required` entirely; a PROGRESS that
    carries blocked options is a real single-pick and still projects
- `form_from_template` now validates the `slots` argument type *before*
  the `values = slots or {}` coalesce (confirmation-pass-2 needs-a-look,
  2026-08-20). The pass-1 `isinstance(values, dict)` guard ran after the
  coalesce, so a falsy non-mapping (`[]`, `MappingProxyType({})`) folded
  to `{}` and slipped past the named `slot values must be a mapping`
  message — harmless today (it still failed via missing-slot problems)
  but a silent accept on a future zero-slot template. A non-`None`,
  non-`dict` `slots` is now named directly; `None` still coalesces to
  an empty mapping. `dict` stays strict so the "mapping" wording matches
  what is accepted — a `Mapping` that is not a `dict` is rejected too
- The widget's `::` radio-group namespace is now collision-guarded at
  definition time, symmetric with the existing dotted-key guard
  (confirmation-pass-2 needs-a-look, 2026-08-20). A TRIAGE or
  ASSUMPTION_REVIEW board with id `a` renders one radio group per item
  named `a::<idx>`; a sibling field whose id was literally `a::1` emitted
  a group sharing that `name`, so the browser fused the two into one
  mutually-exclusive group and one field became unanswerable in the
  widget. A field id colliding with a board's `a::<idx>` namespace is now
  rejected at `form_from_dict` time, so the colliding HTML is never
  rendered. Low realism (no author writes `::N` ids) but a genuine
  unguarded namespace analogous to the guarded dotted one
- Confirmation-pass-1 batch (library review, 2026-08-20 — all eight
  findings empirically confirmed before fixing):
  - An assumption-review text lane whose item has NO ruling (a
    nonexistent item, or a real one the answer never ruled) is a named
    problem from the collect-time fold and the markdown merge — typed
    replacement text no longer vanishes from a response that validates
    clean (text beside a non-edit ruling stays a documented drop)
  - `form_from_template` names a non-mapping `slots` argument through
    its normal problems seam instead of crashing with `AttributeError`
  - Telemetry: reserved record keys (`v`/`ts`/`event`/`surface`) can no
    longer be clobbered by caller kwargs (a forged `form_submitted`
    advanced the keyboard-hint counter); the "never raises" contract
    now covers more than `OSError` (a circular context raised
    `ValueError` through live surface routing); `inference_rate` skips
    NEGATIVE counts like any other malformed record instead of letting
    one corrupt line push `inferred_share` outside 0–1
  - Intake prefill fold: a prior answer is kept iff it validates for
    the built field — an invalid string (e.g. the `other` free-text
    lane's prior answer) no longer crashes the whole intake build, and
    faithful list/number prefills on multi-select/number slots are no
    longer blanket-dropped
  - MCP `inputSchema` types `default` to include `"object"` — a legal
    triage default (`{item id: disposition}`) no longer rejected by
    the SDK's schema gate before the tool's problems contract can run
- `inference_rate()` skips a telemetry line with non-numeric counts
  instead of raising `ValueError` — matching the skip-don't-raise
  contract of its sibling readers (discovery-sweep, 2026-08-20)
- An intake-template prefill that isn't a string (e.g. a prior
  multi-select answer) is no longer repr-coerced into the slot's
  default (`"['src/', 'tests/']"` presented as a settled value); the
  slot's own default survives instead
- `FormResponse.response_id` carries a uuid suffix — two responses in
  the same second no longer collide
- The MCP `inputSchema` types `default` as answer-shaped
  (string/number/boolean/array) instead of string-only, and declares
  `inferred_from` — the advertised schema no longer steers an agent
  into a definition-time validation failure on list/numeric defaults
- `plugin.json` description names all nine constructs shipped in 0.6.0
- A field `default` is now validated like the answer it pre-supplies
  (pilot review of bridge.py, 2026-08-19): `form_from_dict` rejects an
  out-of-vocabulary or wrongly-typed default at definition time, and
  `collect_form_response` refuses to inject one from a directly-built
  form — before, `default: "zzz"` on a select collected an
  out-of-option answer into a "validated" `FormResponse`. A
  MULTI_SELECT default is now a LIST (the answer's shape); the widget
  pre-checks by membership, so several boxes can be pre-checked — the
  old scalar form, which could only ever pre-check one and collected a
  non-list, is a definition problem
- A ranking answer supplying the same rank slot twice via dotted keys
  (`"r.01"` and `"r.1"` both fold to slot 1) is a named validation
  problem instead of an arbitrary winner validating clean
- The markdown surface's ranking fold applies the same rule: two typed
  shorthand lines claiming one rank slot (`prio.01:` and `prio.1:`)
  are a named problem from `markdown_to_answers` instead of a silent
  overwrite — the quoted (JSON-block) lane was already collision-proof,
  admitting only canonical slot keys
- A template slot declared in `"slots"` but used by no `{placeholder}`
  is a named definition problem from `form_from_template`
  (checkpoint-1 finding, 2026-08-20) — before, the loader demanded a
  caller value for it and then silently discarded it. Declaration and
  use now must match in both directions, mirroring the existing
  undeclared-placeholder check
- A PROGRESS with no options (display-only) auto-defaults to
  `required=False` when `required` is omitted, and an explicit
  `required: true` is a definition problem — before, the definition
  passed and collect failed both ways (no answer → required; any
  answer → not in options)

## [0.6.0] — 2026-08-16

The backlog-constructs release: the communication grammar grows from
six constructs to eight — `ranking` and `assumption_review`, the two
backlog candidates the chair ruled into this cut — each spec-driven
(D1 intake → D2 ratified forks → D3 execution → D4 live AC-4 receipt),
shipped on all four surfaces with validated round-trips, and hardened
by a five-lens adversarial review per construct BEFORE the cut, every
finding fixed with a pinned regression. 611 tests.

### Added
- `ranking` construct (spec `ranking-construct`, communication-grammar
  member #7 — roundtable `q-forms-grammar-expansion-001` backlog
  candidate, chair-ruled into 0.6.0 on 2026-08-15): the user orders the
  options, all of them or only the top `top_n`; the answer is the
  ordered list (distinct, exactly `top_n`/all long, every entry an
  option); a `suggested` order renders visibly as a proposal and is
  never the answer, and `default` is rejected (D2-c). Widget: a ranked
  list + unranked pool moved by buttons (no drag dependency); with no
  `suggested` order an untouched form posts nothing, and with one the
  proposal renders pre-ranked under the visible badge, so submitting
  untouched posts it — the submit IS the confirmation. Flat surfaces
  expand to one single-select per rank slot (`"<id>.<k>"`, D2-b) and
  fold back in `collect_form_response`; elicitation schema is a bounded
  unique array; markdown renders the rule + skeleton and ingests a
  comma list in order (a leading ordinal stripped only when the strip
  lands on an option) or one slot per line, typed slots overriding a
  pasted skeleton. `ranking_slot_count` exported — the one sizing rule
  every surface shares
- `assumption_review` construct (spec `assumption-review-construct`,
  communication-grammar member #8 — roundtable
  `q-forms-grammar-expansion-001` backlog candidate, "the
  inference-first discipline made a construct", chair-ruled into 0.6.0
  on 2026-08-15): the agent lists the assumptions it inferred
  (`assumptions`: `{label, id?, detail?, source?}`) and the user rules
  each from the FIXED vocabulary accept / edit / reject, an edit
  carrying replacement text; answer =
  `{item key: "accept" | "reject" | {"edit": text}}` (D2-c); `suggested`
  may pre-mark accept only (D2-b); `default` and `dispositions` are
  rejected (D2-a). Widget: triage-style rows with the source shown, an
  inline replacement-text box (pre-filled with the label) revealed only
  while edit is picked. Flat surfaces expand to one single-select per
  assumption PAIRED with an optional `"<id>.<key>.text"` question; the
  fold keeps the text only on edit and the validator requires it then;
  elicitation schema flattens the same way; markdown renders the rule +
  rows + skeleton and ingests `field.item: edit: <text>` (a bare `edit`
  shapes to `{"edit": ""}` and is named, never guessed into an accept),
  typed rows overriding a pasted skeleton. `ASSUMPTION_RULINGS` exported.
  The skill draws the boundary with "Infer first": settled dimensions
  are never reviewed; inferred ones about to be acted on are
- Reference form + example answers cover `ranking` and
  `assumption_review` (one edit ruling exercises the text lane); widget
  round-trip, CSS-family, needs-widget, markdown-conformance and
  ingestion guards extended

### Changed
- Form theme budget raised 8 KB → 10 KB (10,064 B measured with the
  RANK and ASSUME families; ratified 2026-08-15, ranking-construct
  D2-a — a CSS consolidation pass was offered and not chosen, so the
  cap is not a ratchet: the next raise needs its own ruling)
- The dotted answer namespace guard now covers every expanding type
  (triage items, ranking slots, assumption rows + text lanes); the
  markdown parser names a dotted key on a non-expanding field as such
- `form_response_summary` renders an assumption edit as
  `key: edit → <text>` rather than a raw dict
- `problems_to_markdown` attributes a problem to the FIRST quoted field
  id only (every collect-time problem opens with it) — a later quoted
  value or vocabulary word can no longer re-ask a sibling field that
  happens to share its name (five-lens review of the assumption-review
  construct, 2026-08-15; five findings pinned in
  `tests/test_assumption_review_construct.py::TestReviewFindings`:
  unquoted vocabulary hint, blank-edit widget gate, duplicate-label
  rejection, `edit: <text>` accepted on the JSON reply path, inline
  edit text beating the text lane on both paths)

### Fixed
- Docs state the construct count as six (decision, pushback, progress,
  deliberation, triage, confirm) — the plain batched form is the
  substrate the constructs sit on, not a construct; the "member #N"
  numbering in code comments follows the same count
- Seven ranking-ingestion findings from the five-lens review of the
  construct's diff (2026-08-16; four confirmed by two skeptics each,
  three reproduced from the unverified pool), every one pinned in
  `tests/test_ranking_construct.py::TestReviewFindings` and
  `tests/test_widget_roundtrip.py::TestReviewFindings`:
  - Ordinal stripping is now option-aware on both markdown paths: an
    option label that legitimately starts `<digits>.`/`<digits>)`
    ("3.12", "2) legacy") ingests exactly instead of being mangled into
    a membership failure no retry could fix; plain shaping noise
    ("1. billing") still strips
  - `decimal_key_number` (new, single-sourced, ASCII-only) parses every
    numeric answer key: a Unicode-digit slot suffix (`prio.²`) can no
    longer raise a raw `ValueError` out of `collect_form_response` and
    the MCP collect tool (`str.isdigit()` accepts 95 BMP characters
    `int()` rejects)
  - The bridge fold keeps EVERY decimal rank slot — zero and
    out-of-range included — so an over-long dotted ranking is named by
    the validator's length check instead of ranks being silently
    dropped
  - A pasted JSON block's dotted rank slots no longer override a TYPED
    list line (the typed-beats-quoted contract held everywhere else);
    quoted slots overlay only a quoted base
  - The widget submit gate blocks a partial OPTIONAL ranking
    (0 < ranked < slots) with "Rank every slot or none: …" — the
    validator is all-or-nothing whatever `required` says, so posting a
    partial list after the widget disabled itself dead-ended the form
  - The round-trip simulator reads rows pre-populated in the ranked
    list and respects the slot cap, modelling the real submit script
    instead of a fill no user could perform
  - Docstrings corrected to match behavior: the elicitation schema
    carries a ranking as ONE bounded array (only AskUserQuestion and
    markdown expand to dotted slots), and an untouched ranking with a
    `suggested` order posts the proposal — visibly badged — rather
    than "nothing"

## [0.5.0] — 2026-08-14

The grammar-expansion release: the communication grammar grows from
three constructs on three surfaces to six constructs on four — every
one with a validated round-trip — deliberated by the multi-LLM round
table (thread `q-forms-grammar-expansion-001`: 3/3 on the markdown
surface and triage, id-keying and strict-degradation amendments
applied as ruled), and hardened by a post-merge 8-angle review plus a
cloud ultrareview before this cut.

### Added
- Tolerant markdown ingestion (spec `markdown-ingestion`, the S4
  surface's return path — roundtable-ruled "spec next"):
  `markdown_to_answers` deterministically parses a typed reply (pasted
  JSON skeleton or line shorthand — `field_id: value`, `N: value`,
  dotted triage rows) with every unparseable line and unknown id a
  named problem, never a guess; `problems_to_markdown` renders
  validation failures as a markdown re-ask of only the offending
  fields. Validation truth stays `collect_form_response`; free-text
  replies remain the host agent's skill-taught lane
- `confirm` construct (spec `confirm-construct`, roundtable-ruled
  "spec next"): action preview with a structured `consequences` list
  (`{label, severity?, detail?}`) and a two-way approve/abort gate —
  exactly two options, and `default`/`recommended` are rejected by
  the validator (a pre-selected approval defeats the gate, D2). Flat
  surfaces render a two-option single-select with a compact "Will: …"
  receipt; the markdown skeleton never prefills the answer
- `deliberation` construct: multi-voice endorsements per option
  (`{option: [voice, ...]}`) rendered as chips, synthesis pick badged,
  chair picks one; flat fallback folds endorsements into a compact
  summary; answer validates as a single-select
- `triage` construct: per-item rulings over a reviewed list
  (`triage_items` + `dispositions` + optional `suggested`); answer is
  `{item id: disposition}` keyed on stable per-item ids (label
  fallback); expands to one single-select per item on flat surfaces
  via dotted ids that fold back in `collect_form_response`
- Portable markdown surface (`form_to_markdown`, S4): renders any form
  for text-only hosts (Codex CLI, Antigravity) and emits the widget's
  sentinel-marked JSON answer skeleton as the return path — one
  postback grammar across all four surfaces
- `triage_item_key` exported: the one keying rule every surface shares
- Reference form + example answers now cover the two new constructs;
  widget round-trip, CSS-family, and markdown conformance guards
  extended to them

### Fixed
- Twelve post-merge review findings, each with a pinned regression
  (#18, #19): typed shorthand now overrides a pasted JSON skeleton
  (including dotted triage rows merging into a quoted mapping, typed
  wins); the dotted triage namespace is guarded at definition time;
  code fences with any language tag are excluded from shorthand
  parsing; unknown JSON answer keys are named problems; non-finite
  numbers are rejected by the validator on every surface;
  label-keyed triage shorthand parses; triage answers render per-item
  in summaries; `to_ask_user_format` raises loudly for triage; falsy
  defaults survive into the reply skeleton
- CSS class-uniqueness guard: no class may be styled by two family
  blocks — the collision mode the coverage guard cannot see (#17)

### Changed
- Form theme budget raised 6 KB → 8 KB (8,158 B measured with the
  TRIAGE + CONFIRM families and deliberation seat chips; ratified
  with the #14 merge)
- MCP field schema documents the new types and extras (tool names and
  result shapes unchanged)

## [0.4.0] — 2026-08-14

The plugin release: attune-forms becomes installable as a Claude Code
plugin, and the communication-grammar article ships in-repo as its
verified master.

### Added
- Claude Code plugin wrapper: generic forms skill + marketplace scaffold, installable via `claude plugin marketplace add Smart-AI-Memory/attune-forms` (#4)
- "A Communication Grammar for AI Agents" — the article introducing the grammar, kept in `docs/` as its verified master (#6, #7, #8)
- Widget-preview dev lane: `.claude/launch.json` renders the reference form through the real widget pipeline (#9)
- Version-sync drift guard test: README install snippets can't silently diverge from `pyproject.toml` (#5)

### Fixed
- Test suite pins imports to the checkout's own `src/`, so a stale editable install can no longer swap in another worktree's code

## [0.3.0] — 2026-08-12

### Added
- Standalone MCP server (`attune-forms-mcp`): the four elicitation tools — ask, render form, render widget, collect response — mirrored from attune-ai, stdio transport, `[mcp]` extra (#3)

## [0.2.0] — 2026-08-12

### Added
- Collision-proof public names with legacy attune-ai names honored as shims (P1) (#2)
- Lint gate in CI: pre-commit (black/ruff, pinned to attune-ai's versions) on every push/PR (#1)

## [0.1.0] — 2026-08-12

### Added
- Initial extraction of the attune-ai elicitation subsystem: declarative `FormSchema`, build/collect validation, multi-surface renderers (widget HTML, AskUserQuestion batching, MCP elicitation), surface router, template layer with ask-time intake generation
- Trusted-publishing release workflow (tag-triggered, PyPI environment)

[Unreleased]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.12.3...HEAD
[0.12.3]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.12.2...v0.12.3
[0.12.2]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.12.1...v0.12.2
[0.12.1]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.11.1...v0.12.0
[0.11.1]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.9.1...v0.10.0
[0.9.1]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.6.0...v0.7.0
[0.6.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/Smart-AI-Memory/attune-forms/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/Smart-AI-Memory/attune-forms/releases/tag/v0.1.0
