#!/usr/bin/env bash
# Tries every hook with prek and pre-commit on a repository made of tests/fixture.
set -euo pipefail

cd "$(dirname "$0")/.."
repo=$PWD
prek validate-manifest .pre-commit-hooks.yaml
python3 tests/check_manifest.py

fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
cp -R tests/fixture/. "$fixture"
cd "$fixture"
git init -q
git add -A

prek try-repo "$repo" --all-files | tee "$fixture/.git/output"
if grep Skipped "$fixture/.git/output"; then
	echo "tests/fixture has no file for these hooks" >&2
	exit 1
fi

pre_commit=(pipx run pre-commit)
if command -v uvx >/dev/null; then pre_commit=(uvx pre-commit); fi
"${pre_commit[@]}" try-repo "$repo" --all-files

# A module may need a newer Go patch version than the one that built golangci-lint.
# Version .99 never exists, so the attempt to download it shows that the hook allows this.
newer=$(sed -n 's/^  language_version: \(1\.[0-9]*\)\..*/\1.99/p' "$repo/.pre-commit-hooks.yaml" | tail -1)
sed -i.old "s/^go .*/go $newer/" go.mod
git add go.mod
prek try-repo "$repo" --all-files golangci-lint >"$fixture/.git/output" || true
if ! grep -q "download go$newer" "$fixture/.git/output"; then
	cat "$fixture/.git/output"
	echo "golangci-lint does not load the Go version that a module asks for" >&2
	exit 1
fi
