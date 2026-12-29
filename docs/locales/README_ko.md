# GalapagOS

> GalapagOS는 독립 구현입니다. Apple Inc.와 제휴하거나 그 보증, 후원을 받지 않습니다.
> [상표](#상표)를 참고하십시오.

[English](../../README.md) · **한국어**

GalapagOS는 Apple이 공개한 커널 XNU 위에, macOS용 앱이 부르는 사용자 영역을 다시 조립합니다.
소스가 공개된 것은 가져다 쓰고, 나머지는 새로 씁니다. Windows와 Linux에서는
[DSX](https://github.com/thisisthepy/desktop-subsystem-for-everything)가 이것을 돌릴 예정입니다.

이 레포는 부품을 모으는 곳입니다. 모든 소스의 판을 고정하고, 받아서 확인합니다.

## 상태

아직 앱을 돌리지 못합니다. 판 고정과 아래의 스크립트는 구현되어 있습니다. 그것으로 짓는 것은 모두
계획입니다. 가장 아래층(`dyld`, `libSystem`, `libobjc`)은 지금 DSX의 `subsystems/dsg/userland` 에서
짓습니다.

## 쓰는 법

[uv](https://docs.astral.sh/uv/), git, patch가 필요합니다.

```sh
uv run --no-project python scripts/sources.py fetch      # 고정한 소스를 .scratch/sources/ 에 받습니다
uv run --no-project python scripts/sources.py verify     # 고정한 것과 같은지 확인합니다
uv run --no-project python scripts/sources.py evidence   # Apple의 macOS 26.5 목록에 있는지 확인합니다
uv run --no-project python scripts/sources.py prepare    # 지을 수 있게 build/src/ 에 복사합니다
bash scripts/test.sh                                     # 네트워크 없이 도는 시험입니다
```

`prepare` 는 넘겨줄 수 없는 파일(XNU 저장소에 든 Apple의 corecrypto)을 빼고, `patches/<이름>/` 에
패치가 있으면 적용합니다. Apple의 SDK는 필요하지 않고 쓰지도 않습니다.

| 자리 | 하는 일 |
|---|---|
| `versions.toml` | 모든 소스의 고정된 판. 판을 적는 곳은 여기 하나입니다 |
| `scripts/sources.py` | 소스를 받고, 확인하고, 패치합니다 |
| `scripts/test.sh` | `scripts/tests/` 의 시험을 돌립니다 |

## 라이선스

여기서 쓴 것은 [Apache License 2.0](../../LICENSE)입니다. Apple의 소스는 이 레포에 없습니다. 받아서
쓰고, 저마다의 라이선스를 그대로 지킵니다. 소스마다의 라이선스는 `versions.toml` 에 적혀 있습니다.

## 상표

Apple, macOS, iOS, iPadOS는 미국과 그 밖의 나라에 등록된 Apple Inc.의 상표입니다. iOS는 미국과 그 밖의
나라에서 Cisco의 상표이거나 등록 상표이며, 라이선스를 받아 쓰입니다. 여기서는
GalapagOS가 무엇과 호환되는지 말할 때만 씁니다.
