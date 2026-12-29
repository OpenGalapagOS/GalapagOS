# GalapagOS

> GalapagOS is an independent implementation. It is not affiliated with, endorsed by or
> sponsored by Apple Inc. See [Trademarks](#trademarks).

**English** · [한국어](docs/locales/README_ko.md)

GalapagOS puts together the user space that apps built for macOS call, on top of XNU, the kernel
that Apple publishes. What is published as source is taken from there, and the rest is written anew.
[DSX](https://github.com/thisisthepy/desktop-subsystem-for-everything) is to run it on Windows and
Linux.

This repository is where the parts come together: it pins the version of every source, and fetches
and checks them.

## Status

No app runs yet. The pins and the scripts below are implemented. Everything that is built from them
is planned. The lowest layer (`dyld`, `libSystem`, `libobjc`) is built in DSX today, in
`subsystems/dsg/userland`.

## Use

It needs [uv](https://docs.astral.sh/uv/), git and patch.

```sh
uv run --no-project python scripts/sources.py fetch      # the pinned sources, into .scratch/sources/
uv run --no-project python scripts/sources.py verify     # are they what is pinned?
uv run --no-project python scripts/sources.py evidence   # is each pin on Apple's list for macOS 26.5?
uv run --no-project python scripts/sources.py prepare    # copies into build/src/, ready to build from
bash scripts/test.sh                                     # the tests, without a network
```

`prepare` leaves out the files that may not be handed on (Apple's corecrypto in XNU's repository) and
applies the patches in `patches/<name>/`, when there are any. No SDK of Apple's is needed, and none is
used.

| Path | What it is |
|---|---|
| `versions.toml` | the pinned version of every source, and the one place that names it |
| `scripts/sources.py` | fetches, verifies and patches the sources |
| `scripts/test.sh` | runs the tests in `scripts/tests/` |

## Licence

What is written here is under the [Apache License 2.0](LICENSE). Apple's sources are not in this
repository: they are fetched, and each keeps its own licence. `versions.toml` names it for each.

## Trademarks

Apple, macOS, iOS and iPadOS are trademarks of Apple Inc., registered in the U.S. and other
countries. iOS is a trademark or registered trademark of Cisco in the U.S. and other countries and is
used under license. They are used here only to say what GalapagOS is compatible with.
