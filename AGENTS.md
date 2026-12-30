# pre-commit-hooks

- `mise run check` runs everything CI runs. It tries each hook on `tests/fixture`, so a new hook needs a file there.
- Pin a tool in `additional_dependencies` as a PyPI wheel that ships the binary, or else as a Go module with the same `language_version` as the other Go hooks. No Docker hooks.
- CI tags every commit on `main`. Never move or delete a tag: prek and pre-commit cache this repository per tag.
- Never rename or remove a hook ID, add a new one: other repositories use them.
- Renovate does not propose Go major versions, because the module path changes (`/v2` to `/v3`). Update those by hand.
