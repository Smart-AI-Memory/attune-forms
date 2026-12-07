# Attune Forms

Use Attune Forms in Claude Code to collect related decisions in a single
form and validate the answers. For example, ask Claude to prepare a
release review with a choice of release channel, a verification checklist,
and an optional note. You can also use a decision card to compare
options or a progress report to choose which blocker to address.

Read the [Attune Forms documentation](https://github.com/Smart-AI-Memory/attune-forms/blob/main/README.md)
for supported fields, examples, and installation options.

Install Python 3.10 or later and
[uv](https://docs.astral.sh/uv/getting-started/installation/). Make
them available on the path that Claude Code uses. Add the marketplace
and install the plugin.

```sh
claude plugin marketplace add Smart-AI-Memory/attune-forms
claude plugin install attune-forms@attune-forms
```

At startup, `uv run --frozen` runs the bundled `server/main.py` entry
point in a temporary environment. The bundled `uv.lock` records
the exact Forms release, dependencies and SHA-256 wheel hashes. The
first launch needs the locked PyPI wheels. Later launches can reuse
the uv cache. The launcher ignores uv configuration files and disables
source builds and interpreter downloads. If your organization requires
a private mirror, use an approved, prepopulated cache or the standalone
MCP installation. An unavailable compatible wheel stops startup.
Forms reads project preferences from Claude Code's project directory. The MCP initialization
response reports the running Forms version in `serverInfo.version`.

Hosts with MCP Apps support can display an interactive widget. Other
hosts can use native questions for forms they can represent, or present
the questions in Markdown.

Read [Data and permissions](DATA_USE.md) to see which local settings the
server reads, where it keeps its event journal, and how to turn off logging
and remove past records. For help, [contact Smart AI Memory](https://smartaimemory.com/contact/).
