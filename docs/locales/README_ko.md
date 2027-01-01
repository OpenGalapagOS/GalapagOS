<div align="center">

<img src="../../.github/assets/galapagos-logo.svg" width="112" height="112" alt="GalapagOS 로고">

# GalapagOS

**macOS용과 iOS용 앱이 딛는 것을 XNU 위에 다시 조립합니다.**

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/OpenGalapagOS/GalapagOS/blob/main/LICENSE)

[English](../../README.md) · **한국어**

</div>

> GalapagOS는 독립 구현입니다. Apple Inc.와 제휴하거나 그 보증, 후원을 받지 않습니다.
> [상표](#상표)를 참고하십시오.

## 무엇인가

GalapagOS는 macOS용과 iOS용 앱이 부르는 사용자 영역입니다. 프레임워크, 시스템 서비스, 창 서버,
데스크톱이 여기에 듭니다. Apple이 공개한 커널 XNU 위에서 돕니다. 소스가 공개된 것은 가져다 쓰고,
나머지는 새로 씁니다. Windows와 Linux에서는
[DSX](https://github.com/thisisthepy/desktop-subsystem-for-everything)가 이것을 DSG의 커널 위쪽으로
돌릴 예정입니다. Mac에서는 DSG가 그 Mac의 프레임워크를 대신 씁니다.

이 레포는 부품을 모으는 곳입니다. 모든 소스의 판을 고정하고, 받아서 확인합니다. 프레임워크마다
레포가 따로 있습니다.

## 상태

아직 앱을 돌리지 못합니다. 판 고정과 아래의 스크립트는 구현되어 있습니다. 그것으로 짓는 것은 모두
계획입니다. 가장 아래층(`dyld`, `libSystem`, `libobjc`)은
[Libsystem](https://github.com/OpenGalapagOS/Libsystem)에서 끝까지 지어지고, 아직 실행해 보지는
않았습니다.

## 구조

<p align="center">
  <img src="../../.github/assets/galapagos-architecture.svg" alt="GalapagOS 구조: 고치지 않은 앱이 프레임워크를 부르고, 프레임워크는 WindowServer를 거쳐 DSX의 호스트 창에 그립니다. 그 아래에 XNU가 있습니다" width="860">
</p>

- **앱을 고치지 않습니다.** 앱은 기호와 클래스 배치에 묶여 있으므로, 새로 쓴 것은 인터페이스뿐 아니라
  바이너리 형태까지 Apple의 것과 맞아야 합니다.
- **호스트를 부르는 코드가 없습니다.** 호스트의 창, 소리, 네트워크, GPU는 DSX가 맡으므로, 어느
  호스트에서나 같은 GalapagOS가 돕니다.
- **macOS의 것이 들어 있지 않습니다.** macOS의 파일, Apple의 SDK와 글꼴을 쓰지 않습니다.

## 지원하는 판

GalapagOS는 한 번에 XNU 한 판에 맞추고, macOS, iPadOS, iOS가 그것을 함께 씁니다. 지금은 macOS 26.5의
커널인 `xnu-12377.121.6` 입니다. 목표는 macOS 27이고, 그 커널은 아직 공개되지 않았습니다.

## 쓰는 법

[uv](https://docs.astral.sh/uv/), git, patch가 필요합니다.

```sh
uv run --no-project python scripts/sources.py fetch      # 고정한 소스를 .scratch/sources/ 에 받습니다
uv run --no-project python scripts/sources.py verify     # 고정한 것과 같은지 확인합니다
uv run --no-project python scripts/sources.py evidence   # Apple의 macOS 26.5 목록에 있는지 확인합니다
uv run --no-project python scripts/sources.py prepare    # 지을 수 있게 build/src/ 에 복사합니다
uv run --no-project python systems/build.py              # 지금 있는 부분을 짓고 시스템의 자리에 놓습니다
bash scripts/test.sh                                     # 네트워크 없이 도는 시험입니다
```

`prepare` 는 넘겨줄 수 없는 파일(XNU 저장소에 든 Apple의 corecrypto)을 빼고, `patches/<이름>/` 에
패치가 있으면 적용합니다. Apple의 SDK는 필요하지 않고 쓰지도 않습니다.

| 자리 | 하는 일 |
|---|---|
| `systems/` | 운영체제. 층마다 폴더 하나입니다. 부분을 짓는 법은 `systems/<층>/<부분>/part.toml` 에 있습니다 |
| `systems/build.py` | 고정한 commit으로 부분을 짓고 파일을 시스템의 자리에 놓습니다 |
| `systems/versions.toml` | 모든 소스와 우리 부분의 고정된 판. 판을 적는 곳은 여기 하나입니다 |
| `scripts/sources.py` | 소스를 받고, 확인하고, 패치합니다 |
| `scripts/test.sh` | `scripts/tests/` 의 시험을 돌립니다 |

## 기여

일은 `develop` 브랜치에서 합니다. 릴리스는 `preview` 에서 준비하고, `main` 은 공개된 코드를 보여
줍니다. PR은 `develop` 으로 보내 주십시오. 커밋 하나에는 한 가지 변경만 담고, 동작을 바꾸면 시험을
함께 넣어 주십시오. 글에는 em dash를 쓰지 않습니다. 시험이 거절합니다.

## 라이선스

여기서 쓴 것은 [Apache-2.0](https://github.com/OpenGalapagOS/GalapagOS/blob/main/LICENSE)입니다.
Apple의 소스는 이 레포에 없습니다. 받아서 쓰고, 저마다의 라이선스를 그대로 지킵니다. 소스마다의
라이선스는 `systems/versions.toml` 에 적혀 있습니다.

## 상표

Apple, macOS, iOS, iPadOS는 미국과 그 밖의 나라에 등록된 Apple Inc.의 상표입니다. iOS는 미국과 그 밖의
나라에서 Cisco의 상표이거나 등록 상표이며, 라이선스를 받아 쓰입니다. 여기서는
GalapagOS가 무엇과 호환되는지 말할 때만 씁니다.
