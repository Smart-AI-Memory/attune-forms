# Attune Forms

Use Attune Forms in Claude Code to collect related decisions in a single
form and validate the answers. For example, ask Claude to prepare a
release review with a choice of release channel, a verification checklist,
and an optional note. You can also use a decision card to compare
options or a progress report to choose which blocker to address.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and
make its `uvx` command available on the path that Claude Code uses. Add
the marketplace and install the plugin:

```sh
claude plugin marketplace add Smart-AI-Memory/attune-forms
claude plugin install attune-forms@attune-forms
```

The plugin starts a local MCP server at the Forms version declared in
its manifest. Your configured Python package index must provide the
matching release and its dependencies. The MCP initialization response
reports the running Forms version in `serverInfo.version`.

Hosts with MCP Apps support can display an interactive widget. Other
hosts can use native questions for forms they can represent, or present
the questions in Markdown. See the
[Forms documentation](https://github.com/Smart-AI-Memory/attune-forms)
for the supported fields and rendering options.
