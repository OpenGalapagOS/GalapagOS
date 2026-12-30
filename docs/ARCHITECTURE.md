# ARCHITECTURE

이 문서는 GalapagOS가 어떤 층으로 이루어지고, 층마다 무엇에서 시작하며, 어느 레포가 맡는지를 적는다. 왜 이렇게 만드는지는 [INTENT.md](INTENT.md)에, 무엇을 약속하는지는 [SPEC.md](SPEC.md)에 있다. 이 문서에는 결정된 것만 적고, 아직 정하지 않은 것은 `PROJECT.md`에 둔다.

이 문서는 만들 모양을 적는다. 지금 있는 것은 판 고정과 받기, 확인뿐이다. 층마다의 상태는 `PROJECT.md`에 있다.

## 1. 전체 그림

앱에서 호스트까지의 일을 셋이 나눠 맡는다(INTENT D3). GalapagOS에는 호스트의 API를 부르는 코드가 없다.

```mermaid
flowchart TB
  subgraph Guest["게스트 안: GalapagOS (macOS용 바이너리)"]
    App["앱 (고치지 않은 macOS, iOS 바이너리)"]
    FW["앱 프레임워크\nAppKit, UIKit, SwiftUI, Foundation"]
    GFX["그림\nCoreGraphics, CoreText, Core Animation, Metal"]
    SVC["시스템 서비스\nlaunchd, LaunchServices, Security ..."]
    WS["WindowServer"]
    BASE["바탕\ndyld, libSystem, objc4, libdispatch"]
  end
  XNU["XNU\nDSG의 커널 프로세스"]
  DSX["DSG와 DSX 코어\n호스트의 창, 입력기, 소리, 네트워크, GPU"]
  App --> FW --> GFX --> WS
  FW --> SVC
  FW --> BASE
  SVC --> BASE
  BASE -- "시스템 콜, Mach 메시지" --> XNU
  WS -- "창마다의 그림과 상태" --> DSX
  XNU -- "장치" --> DSX
```

앱이 창을 띄우는 길은 다음과 같다.

1. 앱이 AppKit이나 SwiftUI를 부른다. SwiftUI도 결국 AppKit 위에서 그린다.
2. AppKit이 CoreGraphics와 CoreText로 그리고, Core Animation이 그것을 레이어로 모은다.
3. WindowServer가 창의 목록, 자리, 순서를 맡고 창마다의 그림을 DSX로 넘긴다.
4. DSX가 창 하나를 호스트의 창 하나로 보인다.

## 2. 판이 흐르는 길

판을 적는 곳은 이 레포의 `systems/versions.toml` 하나다(INTENT D6).

- `scripts/sources.py`가 고정한 commit을 받고, commit과 파일과 태그를 확인한다. 받은 소스는 레포에 넣지 않는다.
- `prepare`가 넘겨줄 수 없는 파일을 빼고 `patches/<이름>/`의 패치를 대어 `build/src/`에 놓는다.
- 다른 레포(Libsystem 등)와 DSX는 여기서 고정한 판을 받아 쓴다. 우리 레포는 이 레포의 commit 하나를 고정해 받고, `prepare`에 자기 `patches/`와 놓을 자리를 알려 준다(`--patches`, `--into`). 지금 DSX에는 자기 판이 따로 있고, `sources.py dsx`가 둘이 같은지 본다.
- fork한 레포는 원본을 `sync` 브랜치로 받고, 거기에서 `develop`에 넣는다(INTENT D7). 이 레포는 그 레포의 commit을 고정한다.

## 3. 층

표를 읽는 법:

- **Apple 공개 코드:** Apple이 소스를 공개했는가. "옛 판"은 공개가 멈춘 것이다.
- **같은 API:** 공개된 구현이 Apple과 같은 API를 주는가. "원본"은 Apple의 코드 자체, "일부"는 같은 API의 일부만 있다는 뜻이다.
- **라이선스:** 저장소의 표시다. 파일마다 확인한 것은 RESEARCH를 가리킨다.

### 3.1 바탕

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| XNU | 커널 | 공개, 최신 | 원본 | [xnu](https://github.com/apple-oss-distributions/xnu) (APSL) | 판 고정과 패치. 패치는 DSX에 있음 |
| dyld | 프로그램과 라이브러리를 불러옴 | 공개, 최신 | 원본 | [dyld](https://github.com/apple-oss-distributions/dyld) (APSL) | 판 고정과 패치 |
| Libc, libpthread, libmalloc, Libsystem | C 라이브러리 | 공개, 최신 | 원본 | [Libc](https://github.com/apple-oss-distributions/Libc), [libpthread](https://github.com/apple-oss-distributions/libpthread), [libmalloc](https://github.com/apple-oss-distributions/libmalloc), [Libsystem](https://github.com/apple-oss-distributions/Libsystem) (APSL) | 판 고정과 패치 |
| objc4, libclosure | Objective-C 런타임과 블록 | 공개, 최신 | 원본 | [objc4](https://github.com/apple-oss-distributions/objc4) (APSL), [libclosure](https://github.com/apple-oss-distributions/libclosure) (소스에 허락하는 글이 없음, RESEARCH R4) | 판 고정과 패치 |
| libdispatch | 비동기 실행(GCD) | 공개, 최신 | 원본 | [libdispatch](https://github.com/apple-oss-distributions/libdispatch) (Apache-2.0) | 판 고정 |
| Swift 런타임, 표준 라이브러리 | Swift 앱의 바탕 | 공개, 최신 | 원본 | [swift](https://github.com/swiftlang/swift) (Apache-2.0) | 판 고정 |
| corecrypto | 암호의 바탕 | 내려받기는 되나 배포 불가 | 없음 | [CommonCrypto](https://github.com/apple-oss-distributions/CommonCrypto) (겉의 API만) | 같은 API를 공개 암호 라이브러리로 새로 |
| libxpc | 프로세스 사이의 통신(XPC) | 비공개 | 일부 | [darling-libxpc](https://github.com/darlinghq/darling-libxpc) (GPL-3.0, 쓸 수 없음, RESEARCH R2) | 새로 |
| ARM 코드 번역 | x86 PC에서 arm64 앱을 돌림 | 비공개(Rosetta) | 해당 없음 | [dynarmic](https://github.com/azahar-emu/dynarmic) (0BSD) | 가져와 격리 칸에 맞춤 |

### 3.2 앱 프레임워크

**AppKit의 원본은 `LICENSE`가 MIT이지만 GPL-3.0인 파일이 섞여 있다.** 우리 fork는 그런 파일 596개(시험과 예제 142개 포함)를 `main`과 `develop`에서 뺐고, 원본을 그대로 받는 `sync`에만 남겼다. 목록은 AppKit 레포의 [`excluded.txt`](https://github.com/OpenGalapagOS/AppKit/blob/develop/.github/scripts/sync/excluded.txt)다. 뺀 것을 새로 쓰기 전에는 AppKit이 통째로 지어지지 않는다.

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| CoreFoundation, Foundation | 문자열, 컬렉션, 파일, 날짜 | 일부([CF](https://github.com/apple-oss-distributions/CF)는 옛 판) | 일부, 대부분 같음 | [swift-corelibs-foundation](https://github.com/swiftlang/swift-corelibs-foundation), [swift-foundation](https://github.com/swiftlang/swift-foundation) (Apache-2.0) | 판 고정, 빠진 Objective-C 쪽은 새로 |
| AppKit | macOS 앱의 창, 버튼, 메뉴 | 비공개 | 일부 | [darling-cocotron](https://github.com/darlinghq/darling-cocotron) (MIT, 일부 파일은 GPL-3.0) | fork해서 보완 |
| UIKit | iOS 앱의 화면 | 비공개 | 일부 | [WinObjC](https://github.com/microsoft/WinObjC) (MIT, 2022년 멈춤), [UIKit-cross-platform](https://github.com/flowkey/UIKit-cross-platform) (MIT, Swift), [Chameleon](https://github.com/BigZaphod/Chameleon) (BSD, 2015년 멈춤) | 새로. WinObjC를 먼저 검토 |
| SwiftUI | 선언으로 만드는 화면 | 비공개 | 일부 | [OpenSwiftUI](https://github.com/OpenSwiftUIProject/OpenSwiftUI), [OpenAttributeGraph](https://github.com/OpenSwiftUIProject/OpenAttributeGraph), [OpenRenderBox](https://github.com/OpenSwiftUIProject/OpenRenderBox) (MIT) | fork. AppKit과 Core Animation 위에 그리는 부분을 씀 |
| Combine, Observation | 상태 변화 알림 | Observation은 Swift에 포함, Combine은 비공개 | 대부분 같음 | [OpenCombine](https://github.com/OpenCombine/OpenCombine) (MIT) | 판 고정과 보완 |
| CoreData | 앱의 자료 저장 | 비공개 | 일부 | darling-cocotron의 CoreData (위와 같음) | fork에 포함 |
| WebKit | 웹 보기 | 공개, 최신 | 원본 | [WebKit](https://github.com/WebKit/WebKit) (LGPL과 BSD) | 판 고정, 화면 연결은 새로 |
| PDFKit | PDF 보기 | 비공개 | 없음 | PDFium (BSD, API는 다름) | API는 새로 |
| Carbon | 오래된 앱용 | 헤더만([CarbonHeaders](https://github.com/apple-oss-distributions/CarbonHeaders)) | 없음 | Darling 본체 (GPL-3.0, 구조만 참고) | 첫 범위에서 뺌 |

### 3.3 그림과 화면

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| CoreGraphics | 2D 그림 | 비공개 | 일부 | darling-cocotron의 CoreGraphics와 Onyx2D (위와 같음), [libs-opal](https://github.com/gnustep/libs-opal) (LGPL) | AppKit fork에 포함 |
| CoreText | 글자 배치 | 비공개 | 일부 | darling-cocotron의 CoreText (위와 같음), HarfBuzz, FreeType | AppKit fork에 포함 |
| Core Animation (QuartzCore) | 레이어와 애니메이션 | 비공개 | 일부 | darling-cocotron의 QuartzCore (위와 같음), [libs-quartzcore](https://github.com/gnustep/libs-quartzcore) (LGPL) | AppKit fork에 포함, 화면으로 넘기는 부분은 새로 |
| Metal | GPU | 비공개 | 일부 | [indium](https://github.com/darlinghq/indium)과 그 안의 Iridium (0BSD) | 가져와 보완. DSX에서 시작함 |
| CoreImage, ImageIO | 사진 효과, 그림 파일 | 비공개 | 일부 | WinObjC의 CoreImage, ImageIO (MIT) | 새로 |
| Accelerate | 수치 계산, 그림 변환 | 비공개 | 일부 | [OpenBLAS](https://github.com/OpenMathLib/OpenBLAS) (BSD, BLAS 부분만 같음) | BLAS는 가져오고 나머지는 새로 |
| WindowServer (SkyLight) | 창의 목록, 순서, 합성 | 비공개 | 없음 | Darling 본체 (GPL-3.0, 구조만 참고) | 새로 |

### 3.4 소리와 영상

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| CoreAudio, AudioToolbox | 재생과 녹음 | 비공개(드라이버인 [IOAudioFamily](https://github.com/apple-oss-distributions/IOAudioFamily)만 공개) | 일부 | WinObjC의 CoreAudio, AudioToolbox (MIT) | 새로. 장치는 호스트의 것 |
| CoreMedia, CoreVideo, VideoToolbox | 영상 자료와 코덱 | 비공개 | 일부 | WinObjC의 CoreMedia, CoreVideo (MIT), [FFmpeg](https://github.com/FFmpeg/FFmpeg) (LGPL 빌드, API는 다름) | API는 새로, 코덱은 FFmpeg |
| AVFoundation | 재생기, 카메라 | 비공개 | 일부 | WinObjC의 AVFoundation (MIT) | 새로 |
| OpenAL | 게임의 소리 | 공개, 2024년 판 | 원본 | [openal-soft](https://github.com/kcat/openal-soft) (LGPL) | 가져옴 |

### 3.5 시스템 서비스

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| launchd | 서비스 시작과 관리 | 옛 판([launchd](https://github.com/apple-oss-distributions/launchd)) | 옛 API만 | 왼쪽과 같음 | 옛 판에서 시작하거나 새로 |
| LaunchServices (CoreServices) | 앱 등록, 파일 형식 연결 | 비공개 | 없음 | [ravynOS](https://github.com/ravynsoft/ravynos)의 CoreServices (표시 없음) | 새로 |
| Security, 키체인 | 인증서, 서명 확인, 비밀 보관 | 공개, 최신 | 원본 | [Security](https://github.com/apple-oss-distributions/Security) (APSL) | 판 고정과 패치 |
| CFNetwork | HTTP, 쿠키, 프록시 | 옛 판(2007년) | 일부 | [darling-cfnetwork](https://github.com/darlinghq/darling-cfnetwork) (여러 라이선스가 섞임, RESEARCH R3) | 정하지 않음(PROJECT Q4) |
| SystemConfiguration (configd) | 네트워크 상태와 설정 | 공개, 최신 | 원본 | [configd](https://github.com/apple-oss-distributions/configd) (APSL) | 판 고정, 값은 호스트에서 |
| mDNSResponder | 이름 찾기 | 공개, 최신 | 원본 | [mDNSResponder](https://github.com/apple-oss-distributions/mDNSResponder) | 판 고정, 물음은 호스트로 |
| IOKit의 앱 쪽 | 장치를 찾고 여는 길 | 공개, 최신 | 원본 | [IOKitUser](https://github.com/apple-oss-distributions/IOKitUser) (APSL) | 판 고정과 패치 |
| 설정, 붙여넣기, 알림, 글꼴 서비스 | `cfprefsd`, `pboard` 등 | 비공개([Libnotify](https://github.com/apple-oss-distributions/Libnotify)만 공개) | 없음 | Darling 본체 (GPL-3.0, 구조만 참고) | 새로 |

### 3.6 데스크톱 환경

| 층 | 하는 일 | Apple 공개 코드 | 같은 API | 참고할 레포 | 방법 |
|---|---|---|---|---|---|
| 바탕화면, 앱 막대, 앱 목록, 메뉴 막대 | 게스트 바탕화면 모드에서만 필요 | 비공개 | 해당 없음(앱이 부르지 않음) | ravynOS의 SysApps (표시 없음), [helloSystem](https://github.com/helloSystem) (GPL-2.0 등) | 우리 디자인으로 새로 |
| 파일 관리자 | 파일 보기와 옮기기 | 비공개 | 해당 없음 | 위와 같음 | 우리 디자인으로 새로 |

## 4. 레포

레포를 나누고 고치는 규칙은 INTENT D6에 있다.

| 레포 | 담는 것 | 하나로 묶는 까닭 | 원본 | 만드는 때 |
|---|---|---|---|---|
| GalapagOS | 전체 빌드, 레포마다의 고정된 판, 이미지 만들기, 함께 도는 시험, 문서 | 조립하는 곳이 하나여야 판이 어긋나지 않음 | 새로 | 처음 |
| Libsystem | dyld, Libc, libpthread, libmalloc, Libsystem, objc4, libdispatch의 패치와 빌드 | 한 라이브러리로 묶여 나가고 서로의 내부를 씀 | Apple 공개 소스에 패치 | 처음. DSX의 `subsystems/dsg/userland`에 있는 것을 옮김 |
| Foundation | CoreFoundation, Foundation, Combine | Foundation이 CoreFoundation 위에 놓임 | swift-corelibs-foundation에 패치 | G5 |
| AppKit | AppKit, CoreGraphics, CoreText, QuartzCore, CoreAutoLayout, CoreData | 네 가지가 함께 바뀌고, 원본도 한 레포라 나누면 원본의 변경을 못 받음 | darling-cocotron의 fork | G6 |
| UIKit | UIKit과 iOS 앱의 시작, 제스처 | iOS 앱에서만 쓰임 | 새로. WinObjC를 검토 | G8 |
| OpenSwiftUI | SwiftUI와 그 상태 계산(AttributeGraph) | 원본의 이름을 유지 | OpenSwiftUI의 fork | G8 |
| WindowServer | WindowServer, SkyLight, DSX로 넘기는 약속 | 서버와 그것을 부르는 라이브러리가 한 약속을 씀 | 새로 | G6 |
| AVFoundation | CoreAudio, AudioToolbox, CoreMedia, CoreVideo, VideoToolbox, AVFoundation | 자료 형식을 함께 씀 | 새로 | G10 |
| CoreImage | CoreImage, ImageIO, Accelerate, PDFKit | 그림 자료를 다루는 것끼리 묶음 | 새로 | 앱이 요구할 때 |
| CoreServices | LaunchServices, Security, CFNetwork, SystemConfiguration, IOKit의 앱 쪽 | 앱이 시스템에 묻는 일 | 새로. Security 등은 Apple 공개 소스에 패치 | G7 |
| launchd | launchd, libxpc, `cfprefsd`, `pboard`, 알림과 글꼴 서비스 | 모두 launchd가 켜고 XPC로 말함 | 새로 | G4 |
| Indium | Metal, MetalKit, 셰이더 번역 | 원본의 이름을 쓰되 Metal과 맞게 첫 글자를 대문자로 | indium의 fork | DSX의 `subsystems/dsg/metal`에 있는 것을 옮김 |
| Desktop | 바탕화면, 앱 막대, 앱 목록, 메뉴 막대, 파일 관리자, iPadOS와 iOS의 홈 화면 | 우리 디자인의 프로그램들 | 새로 | 마지막 |

fork는 소유자의 지시(2026-12-30)로 표의 때보다 먼저 만든다.

## 5. 데스크톱 환경의 경계

데스크톱 환경은 아래 세 약속만 부른다(INTENT D9).

| 약속 | 묻고 시키는 것 | 답하는 곳 |
|---|---|---|
| 창 | 창의 목록, 이름, 아이콘, 순서. 앞으로 가져오기, 닫기, 최소화 | WindowServer |
| 앱 | 설치된 앱의 목록과 실행, 파일 형식의 연결 | LaunchServices |
| 상태 | 알림, 소리 크기, 네트워크, 배터리 | 시스템 서비스 |

## 6. 이 레포의 폴더

GalapagOS는 운영체제이므로 DSX의 루트를 따르지 않고 운영체제의 모양으로 나눈다(소유자, 2026-12-30). 루트에는 `apps/`, `patches/`, `systems/`를 둔다. DSX의 `dsx/`가 층마다 폴더 하나이듯, `systems/`도 층마다 폴더 하나다.

```
apps/<이름>/                 함께 나가는 앱
patches/<이름>/              받아 쓰는 공개 소스에 대는 패치
systems/versions.toml        모든 판
systems/base/                바탕(3.1)
systems/services/            시스템 서비스(3.5)
systems/graphics/            그림과 화면(3.3)
systems/media/               소리와 영상(3.4)
systems/frameworks/          앱 프레임워크(3.2)
systems/desktop/             데스크톱 환경(3.6)
systems/image/               이미지 만들기와 함께 도는 시험
```

폴더는 첫 파일을 가져오는 변경이 만든다. 지금 있는 것은 `systems/versions.toml`이다.

| 층의 폴더 | 들어오는 레포 |
|---|---|
| `systems/base/` | Libsystem. 커널은 DSX가 짓고, 여기에는 그 판만 고정한다 |
| `systems/services/` | launchd, CoreServices |
| `systems/graphics/` | Indium, WindowServer |
| `systems/media/` | AVFoundation |
| `systems/frameworks/` | Foundation, AppKit, UIKit, OpenSwiftUI, CoreImage |
| `systems/desktop/` | Desktop |

레포 하나는 자기 이름이 있는 층 한 곳에만 온다. AppKit 레포는 CoreGraphics, CoreText, QuartzCore도 담지만 `systems/frameworks/AppKit/` 하나다.

부품 하나의 것이 가는 자리:

- **판:** `systems/versions.toml`. 공개 소스도, 우리 레포의 commit도 여기에 고정한다.
- **짓는 순서와 이미지에 놓는 자리:** `systems/<층>/<레포>/`. 코드는 그 레포에 있고, 여기에는 그것을 불러 짓는 것과 다른 부품이 있어야 하는 시험만 둔다.
- **패치:** 우리 레포는 그 레포에서 고친다. fork하지 않고 여기서 바로 받아 쓰는 소스의 패치만 `patches/<이름>/`에 둔다. 바탕의 패치는 바탕을 짓는 Libsystem 레포가 갖는다.

앱은 `apps/<이름>/`에 둔다. 바탕화면, 앱 막대, 홈 화면처럼 시스템의 화면인 것은 앱이 아니라 `systems/desktop/`이다.

나머지는 `scripts/`(판을 받고 확인하는 도구. 시험은 `scripts/tests/`에 있고 `scripts/test.sh`가 모두 돌린다), `docs/`(기획 문서. `docs/locales/`의 README 번역만 `main`에도 있다), `.github/`(브랜치를 옮기는 스크립트와 작업, README의 그림)다.
