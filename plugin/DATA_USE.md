# Claude plugin data and permissions

See the publisher’s [Privacy Policy](https://smartaimemory.com/privacy/) for
Smart AI Memory’s privacy practices. This guide describes the data the local
Forms plugin handles.

Attune Forms runs a local MCP server. The host sends form definitions and
responses to the server over standard input and output. The server returns
rendered forms and validated answers to that host. When Forms asks a question
through native MCP elicitation, the current host displays it and returns the
user's response. The Forms skill limits submissions to the displayed fields
and the user's intended answers. It tells the agent to exclude unrelated
private context, process settings, and credentials.

Forms requires no API key, account, or OAuth connection. The plugin manifest
lists the publisher's public contact email. The Forms tools do not use that
address to authenticate. Claude Code supplies `${CLAUDE_PLUGIN_ROOT}` to
locate the bundled server. On first launch, uv can download the locked
Python wheels from PyPI. The Forms tools do not send telemetry to a remote
service. If Claude Code supplies an absolute project path in
`CLAUDE_PROJECT_DIR`, the launcher changes to that directory so Forms can
read the project's keyboard preference.

## Local settings and files

| Purpose | Settings and effects |
| --- | --- |
| Keyboard mode | `ATTUNE_FORMS_KEYBOARD_MODE` or the legacy `ATTUNE_KEYBOARD_MODE` overrides the project preference. Otherwise Forms reads `keyboard_mode` from `attune-forms.config.json` or the legacy `attune.config.json` in its working directory. |
| Event journal | Local logging is on by default. Set `ATTUNE_FORMS_TELEMETRY=0` or `DO_NOT_TRACK=1` in the server process to disable it. Forms also recognizes the legacy `ATTUNE_FORM_TELEMETRY` setting. |
| State directory | Set `ATTUNE_FORMS_HOME` to choose the directory. Forms otherwise uses `ATTUNE_HOME`, an existing `~/.attune`, or `$XDG_STATE_HOME/attune-forms`, in that order. When `XDG_STATE_HOME` is unset, its default is `~/.local/state`. |

The journal at `telemetry/form_events.jsonl` records events such as rendering
and submission. Records can include timestamps, form and workspace IDs,
routing decisions, counts, durations, and workspace action names. Keep
sensitive information out of those identifiers. The form submission record
does not contain the user's answers. When the journal reaches 5 MiB, Forms
moves it to a dated sibling and starts a new journal. With logging enabled,
Forms can also write `telemetry/keyboard_hint_shown` when it first shows a
keyboard-mode hint.

## Retention and removal

Turning off logging stops new journal entries. It leaves the current log and
any rotated logs in place. Forms does not expire them on a timer. To remove
local records, stop the server and delete `telemetry/form_events.jsonl` and
its dated `form_events.YYYY-MM-DD.jsonl` or `form_events.YYYY-MM-DD.N.jsonl`
siblings from the state directory shown above. To reset the one-time keyboard
hint, also delete `telemetry/keyboard_hint_shown`. Leave other files in the
state directory intact. Restart with logging disabled if you want to keep it
off. These steps affect only Forms files on this machine. The current host
manages any separate conversation history.

## Directory icon

The 512 × 512 PNG uses the existing Attune mark from Smart AI Memory's
[public site](https://attune-ai.dev/favicon.svg). It is a PNG rendering of
the [original SVG](https://github.com/Smart-AI-Memory/attune-ai/blob/0a0d7fff568aa64743d984dadd28025a1f51d4eb/attune-ai-dev/favicon.svg)
in the organization's [Apache-2.0 source repository](https://github.com/Smart-AI-Memory/attune-ai/blob/0a0d7fff568aa64743d984dadd28025a1f51d4eb/LICENSE).
