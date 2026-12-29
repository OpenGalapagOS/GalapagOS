# AGENTS.md

Guidance for working in this repository.

## Rules

The rules are those of DSX: read
[`AGENTS.md` on the `develop` branch of `thisisthepy/desktop-subsystem-for-everything`](https://github.com/thisisthepy/desktop-subsystem-for-everything/blob/develop/AGENTS.md)
first, all of it (owner, 2026-12-30). They are not copied here, because a copy goes stale. This file
has only what is different here.

## Project

GalapagOS is the user space that DSG runs on XNU: the frameworks, the system services, the
WindowServer and the desktop environments that apps built for macOS and iOS call.

- `versions.toml`: the pinned version of every source.
- `scripts/`: what fetches and checks them. `scripts/test.sh` runs the tests in `scripts/tests/`.
- `docs/INTENT.md`: why the project exists, its conditions (C1 onward) and decisions (D1 onward).
- `docs/SPEC.md`: requirements with acceptance criteria, `O-FR-*` and `O-NFR-*`. `G-*` and `X-*` are
  DSX's. A test is named after its requirement: `o_fr3_...`.
- `docs/ARCHITECTURE.md`: the layers, what each starts from, and which repository has it.
- `docs/RESEARCH.md`: what was checked, how, and what was found.
- `PROJECT.md`: what comes next, and the questions that are not decided.

These documents are for every repository of GalapagOS. The others have no copies of them.

## Branches

The same four as in DSX: work happens on `develop`, the next release is prepared on `preview`, and
`release` and `main` are made from `preview` without the planning documents by
`.github/scripts/release/sync-release.sh`. `main` is the default branch.

A repository that is a fork has one more, `sync`: the upstream branch as it is, with none of our
commits. Upstream's changes come in there and go from there into `develop` through a pull request.

## Where a rule names a folder of DSA or DSX

- `dsa/`, `dsx/`, `subsystems/` and `apps/` have no counterpart here. The code of a layer is in the
  repository of that layer.
- Versions are pinned in `versions.toml` and nowhere else.
- A patch to a fetched source goes in `patches/<name>/`, where `<name>` is the source's name in
  `versions.toml`. The folder is made with the first patch.
