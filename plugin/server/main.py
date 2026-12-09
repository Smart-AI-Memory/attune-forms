"""Start the Forms server from the plugin's frozen environment."""

import os
from pathlib import Path

from attune_forms.mcp_server import main

if __name__ == "__main__":
    # uv starts in the plugin directory. Forms reads project-local preferences.
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    if project and Path(project).is_absolute():
        os.chdir(project)
    main()
