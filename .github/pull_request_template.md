## What
<!-- What does this change do, and why? -->

## How I tested it
- [ ] `pytest -v` passes locally
- [ ] Tested the change by hand in the browser
- [ ] Added or updated tests for new behaviour

## Review checklist
- [ ] Every query is scoped to the logged-in user (404, not 403, for other users' data)
- [ ] No secrets, `.env`, `scratch.py` or `node_modules` in the diff
- [ ] Files staged by name (no `git add .`)
- [ ] No leftover `print` / `console.log` debugging
- [ ] Screenshots attached for UI changes