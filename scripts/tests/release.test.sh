#!/usr/bin/env bash
# The published branch (.github/scripts/release/sync-release.sh): it has everything of preview but
# the planning documents, and main is always merged without a conflict.
set -euo pipefail
script="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/.github/scripts/release/sync-release.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

fail() {
    echo "release.test.sh: $*" >&2
    exit 1
}
files() { git ls-tree -r --name-only "$1" | paste -sd ' '; }

cd "$work"
git init -q -b develop .
git config user.name test
git config user.email test@example.invalid
mkdir -p docs/locales
for file in README.md AGENTS.md PROJECT.md docs/RESEARCH.md docs/locales/README_ko.md; do echo one > "$file"; done
git add . && git commit -qm "Docs: Start"
git branch preview

the_planning_documents_stay_out() {
    bash "$script" --write > /dev/null
    [[ "$(files release)" == "README.md docs/locales/README_ko.md" ]] || fail "release has: $(files release)"
    [[ "$(files preview)" == *AGENTS.md*docs/RESEARCH.md* ]] || fail "preview lost a document"
}

nothing_new_makes_no_commit() {
    local before
    before="$(git rev-parse release)"
    bash "$script" --write > /dev/null
    [[ "$(git rev-parse release)" == "$before" ]] || fail "a commit was made of nothing"
}

main_is_absorbed() {
    git branch main release
    git checkout -q main && git commit -q --allow-empty -m "Merge pull request"
    git checkout -q preview && echo two > README.md && git commit -qam "Docs: Say more"
    bash "$script" --write > /dev/null
    git merge-base --is-ancestor main release || fail "main is not in release"
    [[ "$(git show release:README.md)" == two ]] || fail "release does not have the change"
}

uncommitted_changes_are_refused() {
    echo three > README.md
    if bash "$script" --write > /dev/null 2>&1; then fail "it ran with uncommitted changes"; fi
}

the_planning_documents_stay_out
nothing_new_makes_no_commit
main_is_absorbed
uncommitted_changes_are_refused
echo "release.test.sh: ok"
