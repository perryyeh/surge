# Surge maintenance notes

- When changing rules in a `.conf` file that already has `# Size:` / `# Last Updated:` headers, update both in the same commit; do not add those headers to files that do not already use them unless requested.
- Before pushing, run `python3 scripts/check_rules.py` and `git diff --check`, then commit and push to `perryyeh/surge`.
- Public repository: do not commit private infrastructure details, live addresses, credentials, or personal operational notes.
