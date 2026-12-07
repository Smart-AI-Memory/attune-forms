"""Check the tool hints that clients use to display and authorize Forms calls."""

import asyncio
import json

import pytest

pytest.importorskip("mcp")

from attune_forms import form_events, mcp_server  # noqa: E402

_TITLES = {
    "elicitation_ask": "Ask the user to complete a form",
    "elicitation_collect_response": "Validate form answers",
    "elicitation_collect_workspace_action": "Validate a workspace action",
    "elicitation_render_form": "Render a question form",
    "elicitation_render_widget": "Render a form widget",
    "elicitation_render_workspace": "Render a command workspace",
}


@pytest.mark.parametrize("mcp_apps", [False, True])
def test_every_tool_advertises_its_local_effects(mcp_apps):
    tools = mcp_server.tool_definitions(mcp_apps=mcp_apps)
    assert {tool.name for tool in tools} == set(_TITLES)
    for tool in tools:
        assert tool.annotations is not None
        assert tool.annotations.model_dump(by_alias=True, exclude_none=True) == {
            "title": _TITLES[tool.name],
            "readOnlyHint": False,
            "destructiveHint": True,
            "idempotentHint": False,
            "openWorldHint": False,
        }


@pytest.mark.parametrize("collect", [False, True], ids=["render", "collect"])
def test_workspace_with_action_fields_can_rotate_and_append_events(tmp_path, monkeypatch, collect):
    # Both workspace tools parse the action's response form before returning.
    # This can replace the live telemetry file even for an action they only validate.
    monkeypatch.delenv("DO_NOT_TRACK", raising=False)
    monkeypatch.setenv("ATTUNE_FORMS_HOME", str(tmp_path))
    monkeypatch.setenv("ATTUNE_FORMS_TELEMETRY", "1")
    log = tmp_path / "telemetry" / "form_events.jsonl"
    log.parent.mkdir()
    old = b'{"event":"previous"}\n'
    log.write_bytes(old)
    monkeypatch.setattr(form_events, "_MAX_BYTES", len(old))

    action = {
        "id": "review",
        "label": "Review",
        "response_fields": [{"id": "note", "type": "text_input", "text": "What changed?"}],
    }
    workspace = {"id": "preview", "title": "Review", "actions": [action]}
    if collect:
        result = asyncio.run(
            mcp_server.handle_collect_workspace_action(
                {
                    "workspace": workspace,
                    "response": {
                        "__elicitation_response__": True,
                        "view": "preview",
                        "title": "Review",
                        "action": "review",
                        "confirmed": True,
                        "responses": {"note": "A sample change"},
                    },
                }
            )
        )
    else:
        result = asyncio.run(mcp_server.handle_render_workspace({"workspace": workspace}))
    assert result["success"], result
    assert any(p.read_bytes() == old for p in log.parent.glob("form_events.*.jsonl"))
    assert any(
        json.loads(line)["event"] == "form_build"
        for p in log.parent.glob("*.jsonl")
        for line in p.read_text(encoding="utf-8").splitlines()
    )
