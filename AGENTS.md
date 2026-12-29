# AGENTS.md

Guidance for working in this repository.

The rules are those of DSX: read
[`AGENTS.md` on the `develop` branch of `thisisthepy/desktop-subsystem-for-everything`](https://github.com/thisisthepy/desktop-subsystem-for-everything/blob/develop/AGENTS.md)
first, all of it (owner, 2026-12-30). They are not copied here, because a copy goes stale. This file
has only what is different here.

## Branches

The same four as in DSX: work happens on `develop`, the next release is prepared on `preview`, and
`release` and `main` are made from `preview` without the planning documents by
`.github/scripts/release/sync-release.sh`. `main` is the default branch.

## Requirements

The requirements are DSX's (`docs/SPEC.md` on its `develop`): `G-*` and `X-*`. This repository has no
SPEC, INTENT or PROJECT of its own. `docs/RESEARCH.md` has what was found here.

## Where a rule names a folder of DSA or DSX

- `dsa/`, `dsx/`, `subsystems/` and `apps/` have no counterpart here. The code of a layer is in the
  repository of that layer, not here.
- Versions are pinned in `versions.toml` and nowhere else.
- A patch to a fetched source goes in `patches/<name>/`, where `<name>` is the source's name in
  `versions.toml`. The folder is made with the first patch.
