"""Check what prek cannot know about .pre-commit-hooks.yaml."""

import json
import re
import subprocess
import sys
from pathlib import Path


def ids(manifest):
    return re.findall(r"^- id: (\S+)$", manifest, re.MULTILINE)


def git(*args):
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout.strip()


manifest = Path(".pre-commit-hooks.yaml").read_text()
managers = json.loads(Path(".github/renovate.json").read_text())["customManagers"]
patterns = {
    manager["datasourceTemplate"]: manager["matchStrings"][0].replace("(?<", "(?P<")
    for manager in managers
}
needed = {"python": ["pypi"], "golang": ["go", "golang-version"]}
errors = []

for hook in re.split(r"^(?=- id: )", manifest, flags=re.MULTILINE)[1:]:
    name = ids(hook)[0]
    language = re.search(r"^  language: (\S+)$", hook, re.MULTILINE)[1]
    if language not in needed:
        errors.append(f"{name}: use a PyPI wheel or a Go module, not {language}")
    for source in needed.get(language, []):
        if not re.search(patterns[source], hook):
            errors.append(f"{name}: Renovate finds no {source} version to update")

rows = re.findall(r"^\| `([\w-]+)` \|", Path("README.md").read_text(), re.MULTILINE)
if rows != ids(manifest):
    errors.append(f"README.md lists {rows}, the manifest {ids(manifest)}")

tag = git("describe", "--tags", "--abbrev=0", "--match", "v*")
gone = set(ids(git("show", f"{tag}:.pre-commit-hooks.yaml"))) - set(ids(manifest))
if gone:
    errors.append(f"{sorted(gone)} from {tag} are gone, but other repositories use them")

sys.exit("\n".join(errors) or None)
