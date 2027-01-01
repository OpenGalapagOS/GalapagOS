# SPEC

이 문서는 GalapagOS의 요구사항과 수용 기준을 정의한다. 근거는 [INTENT.md](INTENT.md)에 있다.

- 상태 표기: `Draft`(합의 전), `Agreed`(구현 가능), `Done`(수용 기준 통과). 상태는 소유자의 합의와 수용 기준의 증거로만 바뀐다.
- 요구사항 ID는 한 번 부여하면 재사용하지 않는다. 폐기할 때는 `Withdrawn`으로 남긴다.
- 처음 판의 요구사항은 설계 문서에서 옮겼고, 수용 기준은 제안이다. 소유자의 합의를 받기 전이므로 모두 `Draft`다.

## ID 체계

ID 앞에 `O-`를 붙인다. DSX의 SPEC이 `X-`, `L-`, `W-`, `G-`를 쓰므로 겹치지 않는 글자를 골랐다. 그 뒤에 `FR`(기능)과 `NFR`(비기능)을 붙이고 번호를 매긴다. 예: `O-FR-3`. 테스트 이름은 소문자로 쓴다. 예: `o_fr3_the_pinned_kernel_is_the_one_supported`.

- 모든 GalapagOS 레포가 이 번호를 쓴다. 한 레포에만 있는 요구사항도 여기에 적는다.
- `G-`와 `X-`가 붙은 번호는 DSX의 SPEC에 있다. 두 문서에 같은 약속이 있으면 근거에 그 번호를 적는다.

## 1. 용어

| 용어 | 정의 |
|---|---|
| 게스트 | DSG가 돌리는 시스템. XNU와 그 위의 GalapagOS |
| 호스트 | DSG가 도는 컴퓨터의 OS |
| 바탕 | 모든 프로그램이 딛는 가장 아래층. dyld, libSystem, libobjc, libdispatch, Swift 런타임 |
| 판 고정 | 소스 하나를 commit 하나로 정해 두는 것 |
| DE | 커널 위에서 바꿔 끼우는 사용자 환경. macOS, iPadOS, iOS |
| 원본 | 우리가 받아 쓰거나 fork한 레포 |

## 2. 전체

### O-FR-1 앱을 고치지 않고 돌린다 (`Draft`)
이미 빌드된 macOS 앱과 암호가 풀린 iOS 앱을 그대로 돌린다. 다시 만든 프레임워크는 API뿐 아니라 바이너리 수준에서 Apple의 것과 같다.

- 수용 기준: 앱의 바이너리를 바꾸지 않고, 앱이 찾는 라이브러리의 경로, 기호, Objective-C 클래스와 메서드를 모두 찾아 앱이 시작한다.
- 수용 기준: 프레임워크마다, 고른 앱이 쓰는 기호 가운데 없는 것의 목록이 시험으로 나온다.
- 근거: INTENT C1, D1. DSX G-FR-2

### O-FR-2 호스트의 API를 부르지 않는다 (`Draft`)
GalapagOS의 바이너리는 게스트 안에서만 돈다. 호스트에 닿는 일은 모두 DSX가 한다.

- 수용 기준: 배포물의 모든 실행 파일과 라이브러리가 macOS나 iOS용 Mach-O이고, 기대는 것이 게스트 안의 라이브러리뿐이다.
- 근거: INTENT C6, D3

### O-FR-3 커널 한 판에 맞는 판으로 고정한다 (`Draft`)
모든 소스의 판을 `versions.toml` 한 곳에 commit으로 고정한다. 목표는 macOS 27이고, 지금은 `xnu-12377.121.6`(macOS 26.5)이다.

- 수용 기준: 고정한 커널이 지원하는 판의 커널이다.
- 수용 기준: Apple의 macOS 26.5 목록에 있는 소스는 모두 그 목록의 commit이다.
- 수용 기준: 받은 소스가 고정한 commit 그대로이고, 태그도 같은 commit을 가리킨다.
- 수용 기준: DSX가 고정한 판과 다르지 않다. DSX가 여기서 판을 받아 쓰게 되면 이 기준은 없앤다.
- 근거: INTENT D2, D6. DSX G-FR-7

### O-FR-4 함께 도는 이미지를 만든다 (`Draft`)
레포마다의 결과를 모아 DSG가 쓰는 이미지 하나로 만들고, 함께 도는지 시험한다.

- 수용 기준: 명령 하나로 고정한 판에서 이미지가 나온다.
- 수용 기준: 그 이미지로 DSG에서 첫 터미널 프로그램이 글을 쓰고 끝난다.
- 근거: INTENT D6, D12

### O-FR-5 fork는 원본을 계속 받는다 (`Draft`)
fork한 레포는 GitHub에서 원본의 fork로 보이고, 원본의 브랜치를 `sync`로 받아 `develop`에 넣는다.

- 수용 기준: GitHub가 그 레포를 원본의 fork로 보인다.
- 수용 기준: `sync`에는 원본의 commit만 있다.
- 수용 기준: `sync`의 새 변경이 PR로 `develop`에 들어간다.
- 근거: INTENT D7

## 3. 바탕과 시스템 서비스

### O-FR-6 바탕을 공개된 소스로 짓는다 (`Draft`)
dyld, libSystem과 그 구성원, libobjc, libdispatch, Swift 런타임을 Apple의 SDK 없이 Linux에서 짓는다.

- 수용 기준: Mac, Xcode, SDK가 없는 Linux에서 바탕의 모든 라이브러리가 지어지고, 풀리지 않은 기호가 없다.
- 수용 기준: DSG의 커널이 그 dyld로 첫 프로그램을 불러오고, 프로그램이 `libSystem`으로 글을 쓴다.
- 근거: INTENT D5. DSX G-FR-2, G-FR-6

### O-FR-7 암호의 바탕을 새로 만든다 (`Draft`)
corecrypto는 배포할 수 없으므로, 같은 API를 공개된 암호 라이브러리 위에 만든다. 만들지 못한 함수가 값을 지어내지 않는다.

- 수용 기준: `CommonCrypto`의 해시, 대칭 암호, 난수 함수가 공개된 시험값과 같은 답을 낸다.
- 수용 기준: 없는 함수를 부르면 이름을 말하고 프로그램을 끝낸다.
- 근거: INTENT C4, D5

### O-FR-8 시스템 서비스 (`Draft`)
launchd, libxpc, 설정(`cfprefsd`), 붙여넣기(`pboard`), 알림, 글꼴 서비스를 만든다. 모두 launchd가 켜고 XPC로 말한다.

- 수용 기준: launchd가 `launchd.plist`로 적은 서비스를 켜고, 앱이 XPC로 그 서비스와 메시지를 주고받는다.
- 근거: INTENT D5

### O-FR-9 앱이 시스템에 묻는 일 (`Draft`)
앱 등록과 파일 형식(LaunchServices), 인증서와 비밀(Security), HTTP(CFNetwork), 네트워크 상태(SystemConfiguration), 장치 찾기(IOKit의 앱 쪽)에 답한다. 네트워크의 값과 이름 찾기는 호스트에서 온다.

- 수용 기준: 앱을 폴더에 넣으면 등록되고, 그 앱이 여는 파일 형식으로 앱이 열린다.
- 수용 기준: 앱이 HTTPS로 자료를 받고, 틀린 인증서를 거절한다.
- 근거: INTENT D5

## 4. 앱 프레임워크와 화면

### O-FR-10 Foundation (`Draft`)
CoreFoundation과 Foundation은 swift-corelibs-foundation에서 시작하고, 빠진 Objective-C 쪽을 새로 만든다. Combine을 함께 둔다.

- 수용 기준: Foundation을 쓰는 Objective-C와 Swift의 명령줄 프로그램이 고치지 않고 돈다.
- 근거: INTENT D5

### O-FR-11 macOS 앱의 창 (`Draft`)
AppKit이 CoreGraphics, CoreText, Core Animation으로 그리고, WindowServer가 창마다의 그림과 상태를 DSX로 넘긴다.

- 수용 기준: 고른 macOS 앱이 창을 띄우고, 창 하나가 호스트의 창 하나로 보이며, 마우스와 키보드로 다룰 수 있다.
- 수용 기준: 제목 표시줄은 게스트가 그린 것이다.
- 근거: INTENT D4. DSX X-FR-9

### O-FR-12 글자 입력 (`Draft`)
입력 칸은 INTENT D8의 다섯 가지를 호스트의 입력기와 주고받는다.

- 수용 기준: 한글을 조합하는 동안 조합 중인 글자가 밑줄과 함께 입력 칸에 보이고, 확정하면 한 번만 들어간다.
- 수용 기준: 한자 후보 창이 커서 옆에 뜬다.
- 근거: INTENT D8

### O-FR-13 SwiftUI (`Draft`)
OpenSwiftUI의 fork를 AppKit과 Core Animation 위에 그린다. 앱에는 `SwiftUI.framework`로 보인다.

- 수용 기준: Apple의 SDK로 빌드한 SwiftUI 앱이 고치지 않고 창을 띄운다.
- 근거: INTENT D4, D5

### O-FR-14 iOS 앱 (`Draft`)
UIKit과 iOS 앱의 시작, 제스처를 만든다. x86 호스트에서는 arm64 코드를 번역한다.

- 수용 기준: 암호가 풀린 IPA가 Windows와 Linux 호스트에서 시뮬레이터 화면 없이 창 하나로 뜬다.
- 근거: INTENT D1, D5. DSX G-FR-4

### O-FR-15 Metal (`Draft`)
Indium(indium의 fork)이 앱의 `metallib`를 번역해 호스트의 Vulkan으로 그린다. 앱에는 `Metal.framework`로 보인다.

- 수용 기준: 앱이 싣고 온 `metallib`를 쓰는 시험 앱이 Windows와 Linux 호스트에서 그려진다.
- 근거: INTENT D5. DSX G-FR-3

### O-FR-16 소리와 영상 (`Draft`)
CoreAudio, AudioToolbox, CoreMedia, CoreVideo, VideoToolbox, AVFoundation을 새로 만든다. 장치는 호스트의 것이고 코덱은 FFmpeg(LGPL 빌드)다.

- 수용 기준: 앱이 소리를 내고, H.264 영상을 재생한다.
- 근거: INTENT D5

### O-FR-17 데스크톱 환경 (`Draft`)
macOS, iPadOS, iOS의 데스크톱 환경과 앱 런처를 만든다. 모양은 O-FR-21을 따르고, ARCHITECTURE §5의 세 약속만 부른다.

- 수용 기준: DE의 실행 파일이 세 약속을 주는 라이브러리 말고는 WindowServer와 커널의 기호를 쓰지 않는다.
- 수용 기준: DE마다 앱 런처가 뜨고, 거기에서 앱을 열 수 있다.
- 근거: INTENT D9, D14. DSX G-FR-8

### O-FR-18 Apple 서버 기능은 없다 (`Draft`)
iCloud, App Store, 푸시처럼 Apple 서버에 묶인 기능은 만들지 않는다.

- 수용 기준: 배포물에 iCloud, App Store, 푸시 서버에 붙는 코드가 없다.
- 근거: INTENT D1. DSX G-FR-5

### O-FR-19 계층마다 따로 설치한다 (`Draft`)
GalapagOS의 배포물은 ARCHITECTURE §7의 계층마다 패키지 하나다. 계층 하나를 빼도 나머지의 파일은 바뀌지 않는다.

- 패키지는 자기 파일의 목록, 자기가 기대는 계층, 함께 바뀌어야 하는 계층을 적는다. DSX는 이것을 읽어 고를 수 있는 조합을 보인다.
- 앱과 앱의 데이터는 어느 계층의 패키지에도 들지 않는다.

- 수용 기준: 파일 하나가 두 패키지에 들지 않고, 이미지의 모든 파일이 어느 패키지엔가 든다.
- 수용 기준: 계층 하나를 뺐다가 다시 넣으면 이미지가 처음과 바이트까지 같다.
- 근거: INTENT D13. DSX G-FR-9

### O-FR-20 계층은 공개 API로만 만난다 (`Draft`)
우리 계층의 바이너리는 다른 계층의 것 가운데 공개된 이름만 쓴다. 고정된 바탕의 이름과, 우리 UIKit과 데스크톱이 부르는 SkyLight의 이름은 예외다. 예외인 계층은 함께 바뀌는 계층으로 적는다(O-FR-19).

- 수용 기준: 계층마다 다른 계층에 내보이는 공개 이름의 목록이 있다. 바이너리가 다른 계층에서 가져오는 이름이 그 목록에 없으면 시험이 떨어지고, 그 이름과 파일을 말한다.
- 수용 기준: 다른 계층의 서비스에 보내는 Mach와 XPC 메시지도 같은 방법으로 센다.
- 수용 기준: 계층 하나를 공개 API만 가진 시험용 대역으로 바꾸어도 나머지 계층의 시험이 통과한다. 대역은 우리가 쓴 것이다.
- 근거: INTENT D13. DSX G-FR-9

### O-FR-21 모양은 macOS를 따른다 (`Draft`)
컨트롤, 메뉴, 창의 모양과 움직임은 macOS 한 판(지금은 27)의 것과 같다. INTENT D14의 표가 우리 것으로 하라고 적은 것은 다르다.

- 수용 기준: 컨트롤, 메뉴, 창마다 크기, 간격, 모서리, 색, 애니메이션 시간의 수치가 적혀 있고, 밝은 모양과 어두운 모양에서 우리가 그린 것이 그 수치와 맞는다.
- 수용 기준: 수치마다 어느 macOS 판에서 어떻게 얻었는지 적혀 있다. 재지 못한 것은 짐작이라고 적혀 있다.
- 수용 기준: 앱과 사용자가 다른 macOS 판의 모양을 고르는 설정이 없다.
- 수용 기준: 데스크톱 환경의 로고, 아이콘 그림, 배경화면이 모두 우리가 그린 것이거나 라이선스가 확인된 것이다.
- 근거: INTENT D14

## 5. 비기능

### O-NFR-1 라이선스 (`Draft`)
모든 구성 요소는 Apache-2.0과 함께 배포할 수 있는 라이선스다. Apple의 공개 소스는 레포에 넣지 않고 받아 와 패치한다. 넘겨줄 수 없는 파일(Apple의 corecrypto)은 빌드에 쓰지 않는다.

- 수용 기준: 고정한 소스마다 라이선스가 적혀 있다.
- 수용 기준: 어느 레포에도 APSL 파일이 없고, Apple 공개 소스에 대는 패치는 APSL이라고 적혀 있다.
- 수용 기준: 빌드에 쓰는 소스에 "Internal Use License"가 붙은 파일이 없다.
- 수용 기준: 배포물에 구성 요소마다의 라이선스 글이 있다.
- 근거: INTENT C4, C5, D10. DSX G-FR-6, X-NFR-6

### O-NFR-2 Apple의 파일이 없다 (`Draft`)
레포와 배포물에 Apple의 SDK, macOS의 파일, 글꼴, SF Symbols가 없다.

- 수용 기준: 배포물의 모든 바이너리가 고정한 소스에서 지어진다.
- 근거: INTENT C3. DSX X-FR-14

### O-NFR-3 이름과 상표 (`Draft`)
레포와 제품의 이름에 Apple의 상표를 쓰지 않는다. 앱이 찾는 파일 이름은 그대로 둔다.

- 수용 기준: 모든 레포의 README가 첫머리에 Apple과 관계없는 독립 구현이라고 적는다.
- 수용 기준: 레포 이름이 INTENT D11의 표를 따른다.
- 근거: INTENT C7, D11

## 6. 수동 확인

창(O-FR-11), 글자 입력(O-FR-12), 소리와 영상(O-FR-16)은 실제 하드웨어에 설치한 빌드에서 손으로 확인하고, 빌드와 기계를 함께 기록한다.

## 7. 추적 표

요구사항마다 근거가 되는 INTENT의 조건(C)과 결정(D)이다. D12(순서와 공개)는 요구사항이 아니라 순서이므로 `PROJECT.md`에 있다.

| ID | 요구사항 | INTENT | 맡는 레포 | 상태 |
|---|---|---|---|---|
| O-FR-1 | 앱을 고치지 않고 돌린다 | C1, D1 | 모두 | `Draft` |
| O-FR-2 | 호스트의 API를 부르지 않는다 | C6, D3 | 모두 | `Draft` |
| O-FR-3 | 커널 한 판에 맞는 판으로 고정한다 | D2, D6 | GalapagOS | `Draft` |
| O-FR-4 | 함께 도는 이미지를 만든다 | D6, D12 | GalapagOS | `Draft` |
| O-FR-5 | fork는 원본을 계속 받는다 | D7 | AppKit, OpenSwiftUI, Indium | `Draft` |
| O-FR-6 | 바탕을 공개된 소스로 짓는다 | D5 | Libsystem | `Draft` |
| O-FR-7 | 암호의 바탕을 새로 만든다 | C4, D5 | Libsystem | `Draft` |
| O-FR-8 | 시스템 서비스 | D5 | launchd | `Draft` |
| O-FR-9 | 앱이 시스템에 묻는 일 | D5 | CoreServices, Foundation(CFNetwork) | `Draft` |
| O-FR-10 | Foundation | D5 | Foundation | `Draft` |
| O-FR-11 | macOS 앱의 창 | D4 | AppKit, WindowServer | `Draft` |
| O-FR-12 | 글자 입력 | D8 | AppKit | `Draft` |
| O-FR-13 | SwiftUI | D4, D5 | OpenSwiftUI | `Draft` |
| O-FR-14 | iOS 앱 | D1, D5 | UIKit | `Draft` |
| O-FR-15 | Metal | D5 | Indium | `Draft` |
| O-FR-16 | 소리와 영상 | D5 | AVFoundation | `Draft` |
| O-FR-17 | 데스크톱 환경 | D9, D14 | Desktop | `Draft` |
| O-FR-18 | Apple 서버 기능은 없다 | D1 | 모두 | `Draft` |
| O-FR-19 | 계층마다 따로 설치한다 | D13 | GalapagOS | `Draft` |
| O-FR-20 | 계층은 공개 API로만 만난다 | D13 | 모두 | `Draft` |
| O-FR-21 | 모양은 macOS를 따른다 | D14 | AppKit, OpenSwiftUI, Desktop | `Draft` |
| O-NFR-1 | 라이선스 | C4, C5, D10 | 모두 | `Draft` |
| O-NFR-2 | Apple의 파일이 없다 | C3 | 모두 | `Draft` |
| O-NFR-3 | 이름과 상표 | C7, D11 | 모두 | `Draft` |
