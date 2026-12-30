# PROJECT

GalapagOS의 로드맵이다. 앞으로 할 일과 아직 정하지 않은 것만 적는다.

- 왜 이렇게 만드는지와 결정: [docs/INTENT.md](docs/INTENT.md)
- 무엇을 약속하는지(요구사항과 수용 기준): [docs/SPEC.md](docs/SPEC.md)
- 조사와 측정: [docs/RESEARCH.md](docs/RESEARCH.md)
- 층과 레포의 모양: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 이 문서를 고치는 때

1. 릴리스할 때마다 고친다. 그 릴리스로 끝난 항목은 지우고 CHANGELOG에 남긴다.
2. 소유자가 답한 질문은 지우고, 답은 INTENT와 SPEC에 결정으로 적는다.
3. 새로 미루는 일이나 새로 생긴 질문은 생긴 그 변경에서 여기에 더한다. 다른 문서에는 이 문서의 항목을 가리키기만 한다.

## 공개

실제 macOS 앱 하나가 창을 띄우고 입력을 받을 때 공개한다(INTENT D12). 그 전에 할 일:

- 이름과 상표에 대한 전문가의 확인(INTENT D11)
- 라이선스에 대한 전문가의 확인. 첫 항목은 xnu의 APSL 머리말에 더 있는 문장이다(RESEARCH R4)
- `main` 브랜치 보호. DSX처럼 PR로만 바뀌게 한다. 비공개인 동안은 GitHub의 요금제가 막아 걸지 못했다(2026-12-30)

## 구현 방향

DSX의 작업 계획 G2~G10을 그대로 따른다. 단계 번호는 DSX의 `PROJECT.md`의 것이다. G1(XNU를 호스트 프로그램으로 켜기)과 G11(macOS 호스트)은 DSX의 일이다.

| 단계 | 할 일 | 레포 | 요구사항 | 상태 또는 기다리는 것 |
|---|---|---|---|---|
| G2 | 바탕을 Apple의 SDK 없이 짓는다 | GalapagOS, Libsystem | O-FR-3, O-FR-6, O-FR-7 | 진행 중. Libsystem 레포에서 x86_64용이 끝까지 지어진다(RESEARCH R5). 남은 것은 Swift 런타임, 해시, ARM용이다 |
| G3 | Metal | Indium | O-FR-15 | DSX의 `subsystems/dsg/metal`에 첫 부분이 있다 |
| G4 | 첫 프로그램을 XNU 위에서 돌리기, launchd | launchd, GalapagOS(이미지) | O-FR-4, O-FR-8 | G2와 DSX의 G1 |
| G5 | CoreFoundation, Foundation, Combine | Foundation | O-FR-10 | G2(Swift 런타임 포함) |
| G6 | CoreGraphics, CoreText, Core Animation, WindowServer | AppKit, WindowServer, CoreServices(IOKit) | O-FR-11 | G3, G5 |
| G7 | AppKit과 macOS 앱의 창 | AppKit, CoreServices, Foundation(CFNetwork), CoreImage(ImageIO), AVFoundation(CoreAudio, AudioToolbox) | O-FR-9, O-FR-11, O-FR-12 | G6, Q1 |
| G8 | UIKit, SwiftUI, iOS 앱 | UIKit, OpenSwiftUI | O-FR-13, O-FR-14 | G7, Q2 |
| G9 | x86 호스트에서 ARM 코드 번역 | Q5 | O-FR-14 | G4 |
| G10 | 소리와 영상 | AVFoundation | O-FR-16 | G5. 앱이 요구하는 것부터 |
| 마지막 | 데스크톱 환경 | Desktop | O-FR-17 | G7 |

### 지금 할 일

| 작업 | 요구사항 | 상태 |
|---|---|---|
| `systems/`의 층을 채운다. 첫 폴더는 Libsystem 레포를 불러 짓는 `systems/base/Libsystem/`이다. 자리는 ARCHITECTURE §6에 있다 | O-FR-4, O-FR-6 | 할 수 있다 |
| 해시와 대칭 암호를 공개된 암호 라이브러리로 만든다. 어느 라이브러리를 쓸지 먼저 고른다 | O-FR-7 | ARM용 바탕이 이것을 기다린다 |
| 바탕을 ARM(arm64)용으로 짓는다 | O-FR-6 | 해시가 먼저다 |
| Swift 런타임을 짓는다 | O-FR-6 | 시작하지 않았다 |
| AppKit, OpenSwiftUI, Indium을 fork하고 `sync` 브랜치를 둔다 | O-FR-5 | 소유자가 시켰다(2026-12-30) |

## 열린 질문

| ID | 질문 |
|---|---|
| Q1 | 처음에 돌릴 macOS 앱 다섯 개. 이것이 AppKit에서 먼저 채울 부분을 정한다 |
| Q2 | UIKit을 WinObjC에서 시작할지. MIT이고 Objective-C이지만 2022년에 멈췄으므로 코드를 먼저 검토해야 한다 |
| Q3 | 배포할 블록 런타임. libclosure의 소스에는 사용을 허락하는 글이 없다(RESEARCH R4). 표시가 분명한 swift-corelibs-libdispatch의 것을 쓰자는 제안이 있다. ABI 차이를 먼저 보아야 한다 |
| Q4 | CFNetwork를 무엇에서 시작할지. darling-cfnetwork는 쓸 수 없다(RESEARCH R3). Apple이 공개한 CFNetwork-129.20과 새로 쓴 것을 합치자는 제안이 있다 |
| Q5 | ARM 코드 번역을 어느 레포가 맡는가. 격리 칸에 맞춰야 하므로 DSX의 일일 수 있다 |
| Q7 | launchd, `notifyd`, `logd`를 고정된 바탕에 둘 것인가. 짝인 라이브러리(libxpc 등)가 libSystem 안에 있어 그쪽을 제안한다(RESEARCH R6). DSX의 INTENT D14는 "시스템 서비스" 계층에 두었다 |
| Q8 | 계층을 나누는 자리(ARCHITECTURE §7)와, Apple의 것을 고르면 함께 바뀌는 묶음. 공개되지 않은 프레임워크 쪽은 추정이다 |
| Q9 | OpenGL을 어느 레포가 맡는가. 설계에 없었는데 AppKit의 원본이 OpenGL을 쓰고, 오래된 앱도 부른다. 첫 앱 다섯(Q1)이 쓰는지 보고 정한다 |

## DSX의 문서와 다른 것

설계 문서가 DSX의 INTENT D14와 SPEC G-FR-2보다 뒤에 나왔다. DSX의 문서를 고치는 일은 소유자가 정한다.

| 층 | DSX의 문서 | GalapagOS의 설계 |
|---|---|---|
| AppKit | GNUstep 라이브러리(LGPL)를 참고한다 | darling-cocotron(MIT)을 fork한다 |
| Core Animation, CoreGraphics, CoreText | 직접 만든다 | AppKit의 fork에 포함된다 |
| UIKit | 쓸 만한 공개 구현이 없다 | WinObjC를 먼저 검토한다 |
| SwiftUI | OpenSwiftUI에서 상태와 레이아웃을 쓰고 그리는 층은 만든다 | OpenSwiftUI를 fork하고 AppKit과 Core Animation 위에 그리는 부분을 쓴다 |

계층의 표(DSX INTENT D14)에서 다르게 본 것 넷은 RESEARCH R6에 있다.

DSX의 코드에서 고칠 만한 것도 찾았다. PR은 아직 보내지 않았다.

- `dsx/kernel/xnu/build.sh`는 헤더만 만들 때도 `www.bearssl.org`에서 BearSSL을 받는다. 그 주소가 막힌 곳에서는 사용자 영역을 지을 수 없다.
- `subsystems/dsg/userland/`의 코드는 Libsystem 레포로 옮겼다. DSX가 그것을 받아 쓰게 되면 지울 수 있다.
- `subsystems/dsg/userland/tools/licences.py`는 libclosure의 채워지지 않은 머리말을 라이선스 글로 센다(RESEARCH R4).

## 다시 확인할 것

- macOS 26.5에 든 Swift 런타임이 정확히 어느 태그인가. 지금은 `swift-6.3.2-RELEASE`로 추정한다(RESEARCH R1).
- cctools 1035.1.102가 macOS 26.5에 든 판인가(RESEARCH R1).
- 설계의 표에 있는 라이선스 가운데 파일 단위로 확인한 것은 RESEARCH R2~R4의 것뿐이다. 나머지는 가져올 때 확인한다.
