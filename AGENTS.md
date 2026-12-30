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

- `systems/`: the operating system, one folder per layer. `systems/versions.toml` has the pinned
  version of every source.
- `apps/`: the programs that come with it.
- `patches/`: changes to sources that are fetched and not forked.
- `scripts/`: what fetches and checks them. `scripts/test.sh` runs the tests in `scripts/tests/`.
- `docs/INTENT.md`: why the project exists, its conditions (C1 onward) and decisions (D1 onward).
- `docs/SPEC.md`: requirements with acceptance criteria, `O-FR-*` and `O-NFR-*`. `G-*` and `X-*` are
  DSX's. A test is named after its requirement: `o_fr3_...`.
- `docs/ARCHITECTURE.md`: the layers, what each starts from, and which repository has it.
- `docs/RESEARCH.md`: what was checked, how, and what was found.
- `PROJECT.md`: what comes next, and the questions that are not decided.

These documents are for every repository of GalapagOS. The others have no copies of them.

## Branches

**This repository** has the same four as DSX: work happens on `develop`, the next release is prepared
on `preview`, and `release` and `main` are made from `preview` without the planning documents by
`.github/scripts/release/sync-release.sh`. `main` is the default branch.

After `preview` moved, `.github/workflows/release-sync.yml` runs that script and opens the pull request
from `release` into `main`, which the owner merges.

**Every other repository of GalapagOS** has only `main` and `develop` (owner, 2026-12-30). Work happens
on `develop`, and `main` gets it through a pull request. They have no `preview`, no `release` and no
release script.

A repository that is a fork has one more, `sync`: the upstream branch as it is, with none of our
commits. Upstream's changes come in there and go from there into `develop` through a pull request.
None of upstream's other branches is kept.

**A merged work branch is deleted by itself**, in every repository of GalapagOS and in no other project's
(owner, 2026-12-30): `.github/workflows/delete-merged-branch.yml`, the same file in each. It leaves
`main`, `develop`, `preview`, `release`, `sync` and the default branch, a branch with commits that were
not in the pull request, and one that another pull request goes into. GitHub's own setting for this
stays off, because it would delete `develop` and `release` after they are merged into `main`. GitHub
starts no workflow for a merge that a workflow makes with its own token, so a workflow does not merge.

## Where a test runs

For every repository of GalapagOS (owner, 2026-12-30):

- What our own machine can run is run there: the tests before a pull request, and a build for Linux on
  x86_64.
- A workflow is for what our own machine cannot run, such as another processor or another system, and
  is started by hand for that. It uses GitHub's standard machines, which cost nothing for a public
  repository, and no larger one. Those that keep the branches in order start by themselves:
  `delete-merged-branch.yml` everywhere, `release-sync.yml` here, and `upstream-sync.yml` in the forks.
- A workflow needs no secret: whoever copies the repository can run it.

## Where a rule names a folder of DSA or DSX

GalapagOS is an operating system, so its root has the parts of one and not DSX's folders (owner,
2026-12-30). The approved root entries are:

- folders: `.github/`, `apps/`, `docs/`, `patches/`, `scripts/`, `systems/`. No `dsa/`, `dsx/` or
  `subsystems/`.
- files: `.gitignore`, `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `PROJECT.md`, `README.md`.

Where things go:

- `systems/<layer>/` is a layer: `base`, `services`, `graphics`, `media`, `frameworks`, `desktop`.
  ARCHITECTURE section 6 says what each one has.
- `systems/<layer>/<name>/` is a part of the layer: how it is built and put into the image, and the
  tests of it that need other parts. The code of a part that has a repository of its own is there.
- `systems/image/` puts the parts together into the image that DSG starts, and tests it as a whole.
- `systems/versions.toml` pins every version: the published sources, and the commit of each of our own
  repositories. Versions are pinned nowhere else.
- `apps/<name>/` is a program that people open. The desktop itself is `systems/desktop/`.
- `patches/<name>/` has the patches to one fetched source, where `<name>` is its name in
  `systems/versions.toml`. A part of ours is not patched here but changed in its repository, and the
  patches of the base are in the Libsystem repository, which builds it.
- A folder is made with the change that brings its first file.
