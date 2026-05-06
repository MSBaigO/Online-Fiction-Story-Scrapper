---
applyTo: "**"
---

# GitHub Copilot Workspace Instructions

## README must stay current on every PR to `main`

Whenever a pull request targets the `main` branch, verify that `README.md` reflects **all changes introduced by the PR** before approving or completing the merge. Specifically:

### Architecture / module changes
- If a new file is added under `api/`, `parsers/`, `scraper/`, `tts/`, or `utils/`, add it to the **Architecture** tree in the README.
- If a file is removed or renamed, update the tree accordingly.
- If a new API endpoint is added to `api/routes.py`, add it to the **Request flow** diagram.

### Configuration changes
- If a new environment variable is introduced in `config.py`, add a row to the **Configuration reference** table with a realistic example value and a plain-English description.
- If a variable is removed or renamed, update or remove its row.

### Test suite changes
- If a new test file is added to `tests/`, add a row to the **Test suite layout** table in the **Tests** section with the module it covers and a brief description of what is tested.
- If a test file is removed, remove its row.
- If new dependencies are required to run the tests, update the **Dependencies** block under **Tests**.

### Dependency / install changes
- If `pyproject.toml` or `requirements*.txt` change in a way that affects the install command, update the **Install dependencies** step under **How to Run**.

### Output structure changes
- If the folder layout produced at runtime changes (e.g., new subfolders or file types), update the **Output structure** block.

## Style rules
- Keep all tables aligned and use the existing pipe-table format.
- Do not add emoji or decorative characters.
- Write descriptions in plain imperative or noun-phrase style — match the existing tone.
- Do not add sections not already present unless the PR introduces a genuinely new top-level concept.
