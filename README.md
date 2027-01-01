<div align="center">

<img src=".github/assets/galapagos-logo.svg" width="112" height="112" alt="GalapagOS logo">

# GalapagOS

**What apps built for macOS and iOS stand on, put together again on XNU.**

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/OpenGalapagOS/GalapagOS/blob/main/LICENSE)

**English** · [한국어](docs/locales/README_ko.md)

</div>

> GalapagOS is an independent implementation. It is not affiliated with, endorsed by or
> sponsored by Apple Inc. See [Trademarks](#trademarks).

## What it is

GalapagOS is the user space that apps built for macOS and iOS call: the frameworks, the system
services, the server of windows and the desktop. It runs on XNU, the kernel that Apple publishes.
What is published as source is taken from there, and the rest is written anew.
[DSX](https://github.com/thisisthepy/desktop-subsystem-for-everything) is to run it on Windows and
Linux, as the part of DSG above the kernel. On a Mac, DSG uses the Mac's own frameworks instead.

This repository is where the parts come together. It pins the version of every source, and fetches
and checks them. Each framework has a repository of its own.

## Status

No app runs yet. The pins and the scripts below are implemented. Everything that is built from them
is planned. The lowest layer (`dyld`, `libSystem`, `libobjc`) builds to the end in
[Libsystem](https://github.com/OpenGalapagOS/Libsystem), and has not been started yet.

## Architecture

<p align="center">
  <img src=".github/assets/galapagos-architecture.svg" alt="GalapagOS architecture: unchanged apps call the frameworks, which draw through the WindowServer into host windows of DSX, on top of XNU" width="860">
</p>

- **Apps are not changed.** What is written anew has to match Apple's in its binary form, not only in
  its interface, because an app is bound to the symbols and the layout of classes.
- **Nothing in it calls the host.** Windows, sound, the network and the GPU of the host are DSX's part,
  so the same GalapagOS runs on every host.
- **Nothing of macOS is in it.** No file of macOS, no SDK and no font of Apple's is used.

## Version support

GalapagOS is made for one version of XNU at a time, which macOS, iPadOS and iOS share. Today that is
`xnu-12377.121.6`, the kernel of macOS 26.5. The goal is macOS 27, whose kernel is not published yet.

## Use

It needs [uv](https://docs.astral.sh/uv/), git and patch.

```sh
uv run --no-project python scripts/sources.py fetch      # the pinned sources, into .scratch/sources/
uv run --no-project python scripts/sources.py verify     # are they what is pinned?
uv run --no-project python scripts/sources.py evidence   # is each pin on Apple's list for macOS 26.5?
uv run --no-project python scripts/sources.py prepare    # copies into build/src/, ready to build from
uv run --no-project python systems/build.py              # the parts there are, put where they are in the system
bash scripts/test.sh                                     # the tests, without a network
```

`systems/build.py` needs what [Libsystem](https://github.com/OpenGalapagOS/Libsystem#building) needs, and takes
ten minutes or more the first time. The system is then in `build/system/<processor>/root`. It does not start
by itself: that needs DSX.

`prepare` leaves out the files that may not be handed on (Apple's corecrypto in XNU's repository) and
applies the patches in `patches/<name>/`, when there are any. No SDK of Apple's is needed, and none is
used.

| Path | What it is |
|---|---|
| `systems/` | the operating system, one folder per layer. `systems/<layer>/<part>/part.toml` says how a part is built |
| `systems/build.py` | builds the parts at their pinned commits and puts the files where they are in the system |
| `systems/versions.toml` | the pinned version of every source and every part of ours, and the one place that names it |
| `scripts/sources.py` | fetches, verifies and patches the sources |
| `scripts/test.sh` | runs the tests in `scripts/tests/` |

## Contributing

Work happens on the `develop` branch; releases are prepared on `preview`, and `main` shows the
published code. Open a pull request against `develop`, with one logical change per commit and a test
for every behaviour change. Please do not use em dashes in text: a test rejects them.

## License

[Apache-2.0](https://github.com/OpenGalapagOS/GalapagOS/blob/main/LICENSE) for what is written here.
Apple's sources are not in this repository: they are fetched, and each keeps its own licence.
`systems/versions.toml` names it for each.

## Trademarks

Apple, macOS, iOS and iPadOS are trademarks of Apple Inc., registered in the U.S. and other
countries. iOS is a trademark or registered trademark of Cisco in the U.S. and other countries and is
used under license. They are used here only to say what GalapagOS is compatible with.
