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

모든 레포를 처음부터 공개한다(INTENT D12). 아직 하지 못한 것:

- 이름과 상표에 대한 전문가의 확인(INTENT D11)
- 라이선스에 대한 전문가의 확인. 첫 항목은 xnu의 APSL 머리말에 더 있는 문장이다(RESEARCH R4)
- `main` 브랜치 보호. DSX처럼 PR로만 바뀌게 한다

## 구현 방향

DSX의 작업 계획 G2~G10을 그대로 따른다. 단계 번호는 DSX의 `PROJECT.md`의 것이다. G1(XNU를 호스트 프로그램으로 켜기)과 G11(macOS 호스트)은 DSX의 일이다.

| 단계 | 할 일 | 레포 | 요구사항 | 기다리는 것 | 상태 |
|---|---|---|---|---|---|
| G2 | 바탕을 Apple의 SDK 없이 짓는다 | Libsystem, GalapagOS | O-FR-3, O-FR-6, O-FR-7 | 없음 | 진행 중 |
| G3 | Metal | Indium | O-FR-15 | 없음 | DSX의 `subsystems/dsg/metal`에 첫 부분이 있다 |
| G4 | 첫 프로그램을 XNU 위에서 돌리기, launchd | launchd, GalapagOS(이미지) | O-FR-4, O-FR-8 | G2. 실행은 DSX의 G1 | 진행 중 |
| G5 | CoreFoundation, Foundation, Combine | Foundation | O-FR-10 | G2(Swift 런타임 포함) | 진행 중 |
| G6 | CoreGraphics, CoreText, Core Animation, WindowServer | AppKit, WindowServer, CoreServices(IOKit) | O-FR-11 | G3, G5 | 진행 중 |
| G7 | AppKit과 macOS 앱의 창 | AppKit, CoreServices, Foundation(CFNetwork), CoreImage(ImageIO), AVFoundation(AppKit이 쓰는 소리) | O-FR-9, O-FR-11, O-FR-12, O-FR-21 | G6, Q1 | 시작하지 않았다 |
| G8 | UIKit, SwiftUI, iOS 앱 | UIKit, OpenSwiftUI | O-FR-13, O-FR-14 | G7, Q2 | 시작하지 않았다 |
| G9 | x86 호스트에서 ARM 코드 번역 | Q5 | O-FR-14 | G4, Q5 | 시작하지 않았다 |
| G10 | 소리와 영상 | AVFoundation | O-FR-16 | G5 | 앱이 요구하는 것부터 |
| 마지막 | 데스크톱 환경 | Desktop | O-FR-17, O-FR-21 | G7 | 시작하지 않았다 |

### 순서를 정한 까닭

1. **커널을 기다리지 않는 일을 앞에 둔다.** DSX의 커널은 첫 프로그램을 불러오려는 데까지 가고 프로그램의 코드는 아직 돌리지 못한다(DSX `PROJECT.md` G1). 그래서 G2~G5에서 커널 없이 짓고 시험할 수 있는 것을 먼저 끝낸다. 커널이 되는 날에는 이미지를 올려 보기만 하면 되게 한다.
2. **소유자가 정할 것은 앞 단계를 막지 않는다.** Q1(첫 앱 다섯)은 G7부터, Q2(UIKit의 출발점)는 G8부터 필요하다. Q3(블록 런타임)은 정했다. Q4(CFNetwork)는 G7까지, Q5(ARM 번역)는 G9까지 정하면 된다.
3. **두 프로세서를 함께 간다.** 바탕부터 x86_64와 arm64를 같은 변경에서 짓는다. 나중에 한꺼번에 옮기면 고칠 자리를 다시 찾아야 한다.

### 시험의 층

지금 할 수 있는 것과 없는 것이다. 단계마다의 표에 있는 `T`가 이 번호다.

| 층 | 하는 일 | 지금 |
|---|---|---|
| T1 | 짓고 파일을 검사한다. 종류, 이름, 풀리지 않은 기호, 서명 | 된다. Libsystem의 `build.py check` |
| T2 | 우리가 쓴 코드를 Linux용으로 지어 함수마다 시험한다. arm64는 QEMU의 사용자 모드로 돌린다 | 된다 |
| T3 | 지은 Mach-O를 Linux의 프로세스 하나에 올려 함수를 부른다. 커널에 묻는 것은 시험이 정한 답만 받고, 정하지 않은 물음은 이름을 말하고 실패한다. 앱을 돌리는 길이 아니고 배포하지 않는다(INTENT C2) | 된다. Libsystem의 `tests/built/`. Foundation도 그것을 부른다 |
| T4 | DSG의 커널 위에서 돌린다. 프로세스, Mach 메시지, 서비스, 이미지 | 안 된다. DSX의 G1이 프로그램을 돌려야 한다 |
| T5 | 실제 PC에 설치해 손으로 본다. 창, 글자 입력, 소리(SPEC §6) | 안 된다. T4와 G7 뒤 |

T4가 될 때까지 T4가 필요한 항목은 "끝"이라고 적지 않고 "T3까지"라고 적는다.

### G2 바탕

| ID | 할 일 | 레포 | 기다리는 것 | 시험 | 끝난 것으로 보는 때 | 상태 |
|---|---|---|---|---|---|---|
| G2.0 | x86_64용으로 끝까지 짓는다 | Libsystem | 없음 | T1 | 모든 파일이 지어지고 풀리지 않은 기호가 없다 | T3까지(RESEARCH R5, R9) |
| G2.1 | 해시 SHA-1과 SHA-2를 공개된 암호 라이브러리로 만든다. ARM에서는 모든 프로그램이 시작할 때 부른다 | GalapagOS(판), Libsystem | 없음 | T1, T2 | dyld와 `libcorecrypto`가 부르는 해시가 공개된 시험값과 같고, 프로그램을 끝내던 대역이 없다 | 끝 (2026-12-30) |
| G2.2 | arm64용으로 짓는다 | Libsystem | G2.1 | T1, T2 | G2.0과 같은 것이 arm64에서 된다. 명령 하나가 두 프로세서를 모두 짓는다 | 끝 (2026-12-30) |
| G2.3 | T3의 시험대를 만든다. Mach-O를 올리고, 주소를 맞추고, 없는 함수를 시험의 것으로 잇는다 | Libsystem | G2.0. arm64는 G2.2 | T3 | 지은 라이브러리의 문자열, 메모리, 정렬, 해시, 수학, Objective-C의 함수가 두 프로세서에서 맞는 답을 낸다 | 끝 (2026-12-30). 찾은 것은 RESEARCH R9 |
| G2.4 | `CommonCrypto`를 짓는다. 대칭 암호, HMAC, 열쇠 만들기와, 프로세서의 암호 명령 쓰기 | Libsystem | G2.1 | T1, T2, T3 | O-FR-7의 수용 기준. libSystem의 구성원에 `libcommonCrypto`가 든다 | |
| G2.5 | 라이선스가 분명한 블록 런타임과 libclosure의 ABI를 견준다 | Libsystem | 없음 | T3 | 다른 점의 목록이 RESEARCH에 있고 Q3에 답할 수 있다 | T3까지 (2027-01-02). 바꾸어 지었고, 이 레포들의 시험이 두 프로세서에서 모두 통과한다. 더한 것은 RESEARCH R12. arm64e로 지은 시스템과 앱은 시험하지 못했다 |
| G2.6 | Swift 런타임과 표준 라이브러리를 짓는다 | Libsystem | G2.2 | T1, T3 | `libswiftCore`와 Concurrency, Observation이 두 프로세서에서 지어지고 풀리지 않은 기호가 없다 | Linux용 Swift 도구가 필요하다. 우리 기계에서는 `download.swift.org`가 막혀 있어 GitHub의 기계에서 짓는다 |
| G2.7 | 이 레포가 Libsystem을 불러 짓는다(`systems/base/Libsystem/`). 부품 레포의 commit을 `versions.toml`에 고정하는 첫 자리다 | GalapagOS | G2.2 | T1 | 명령 하나로 고정한 판의 바탕이 이미지의 자리에 놓인다. DSX가 그것을 받아 쓸 수 있다 | 끝 (2027-01-01). `systems/build.py`. Foundation도 같은 길로 짓는다. DSX가 받아 쓰는 것은 DSX의 변경이고 아직 하지 않았다 |

arm64로 짓고 arm64e(포인터 서명)로는 짓지 않는다. 다른 회사의 앱은 arm64용 코드를 담고 나온다 [추론]. Apple의 계층을 끼우는 데 arm64e가 필요한지는 DSX의 Q44와 함께 본다.

### G4 첫 프로그램과 launchd

| ID | 할 일 | 레포 | 기다리는 것 | 시험 | 끝난 것으로 보는 때 | 상태 |
|---|---|---|---|---|---|---|
| G4.1 | libxpc의 자료형. 사전, 배열, 문자열, 숫자, 자료와 복사, 비교, 설명, 바이트로 적고 읽기 | launchd, Libsystem(대역 바꾸기) | G2.0 | T1, T2, T3 | 공개된 API의 자료형 함수가 모두 있고, 적은 것을 읽으면 처음과 같다. 깨진 바이트는 거절한다 | T3까지 (2026-12-30). 파일과 공유 메모리를 담은 값은 T4 |
| G4.2 | libxpc의 연결. Mach 메시지와 libdispatch 위에서 묻고 답한다 | launchd | G4.1 | T3(두 끝을 한 프로세스에서), T4 | 서비스와 앱이 메시지를 주고받고, 한쪽이 끝나면 다른 쪽이 안다 | T3까지 (2027-01-01). 보내기, 답 받기, 파일과 포트 넘기기, 끊어짐, 이름으로 찾기까지. 두 프로세스 사이와 누가 보냈는지의 확인은 T4. 찾은 것은 RESEARCH R14 |
| G4.3 | launchd. `launchd.plist`를 읽고, 서비스의 상태를 맡고, 켜고, 끝나면 다시 켠다. 옛 판에서 시작할지 새로 쓸지를 먼저 견준다 | launchd | G4.1 | T2(읽기와 상태), T4(켜기) | O-FR-8의 수용 기준 | T3까지 (2027-01-01). 새로 썼다(RESEARCH R15). `launchctl`도 있다. 진짜 프로세스를 켜고 끝나는 것을 아는 것은 T4. `Sockets`, `WatchPaths`, `QueueDirectories`, `RootDirectory`, `LaunchEvents`는 쓰는 서비스가 생길 때 한다 |
| G4.4 | 가장 작은 이미지. dyld, libSystem, launchd, 시간대 자료(`/var/db/timezone/zoneinfo`), 첫 프로그램 | GalapagOS(`systems/image/`) | G2.7, G4.3 | T1, T4 | O-FR-4의 수용 기준. DSG에서 첫 프로그램이 글을 쓰고 끝난다 | DSX의 G1을 기다린다 |
| G4.5 | 알림(`notifyd`)과 기록, 그다음 설정(`cfprefsd`), 붙여넣기(`pboard`), 글꼴 서비스 | launchd, Libsystem(대역 바꾸기) | G4.2 | T2, T3, T4 | libSystem의 대역이 하나씩 진짜로 바뀐다 | 알림은 T3까지 (2027-01-02). Apple의 Libnotify와 `notifyd`를 지었고, 시험대의 한 프로그램 안에서 launchd가 켜고 알림이 오간다. 두 프로세스 사이와 파일 지켜보기는 T4. 찾은 것은 RESEARCH R16. 설정과 붙여넣기도 T3까지 (2027-01-02). `NSUserDefaults`와 CFPreferences가 `cfprefsd`를 거쳐 읽고 쓰고, `pboard`는 복사한 것과 약속한 것을 넘긴다. 정한 것은 RESEARCH R17. AppKit이 `pboard`를 부르는 것은 G7, 호스트의 클립보드와 잇는 것은 DSX와 함께. 글꼴 서비스는 글꼴을 읽는 CoreText(G6.2)와 함께 쓴다. 기록도 T3까지 (2027-01-02). `os_log`, `syslog`, `asl`, `NSLog`가 `logd`를 거쳐 `/private/var/log/system.log`에 적힌다. 정한 것은 RESEARCH R18. 기록을 찾아보는 명령(`log`)은 아직 없다. 내용이 있는 알림(`NSDistributedNotificationCenter`)은 `distnoted`가 넘긴다 |

### G5 Foundation

| ID | 할 일 | 레포 | 기다리는 것 | 시험 | 끝난 것으로 보는 때 | 상태 |
|---|---|---|---|---|---|---|
| G5.1 | CoreFoundation을 swift-corelibs-foundation의 C 소스로 두 프로세서에 맞게 짓는다 | GalapagOS(판), Foundation | G2.2 | T1, T3 | `CoreFoundation.framework`가 지어지고, 문자열, 컬렉션, 날짜, 속성 목록의 함수가 맞는 답을 낸다 | T3까지 (2026-12-30). 실행 루프와 스트림은 G5.3f에서 시험했다. 헤더에 있고 아직 없는 이름은 Foundation의 `missing.txt`, 찾은 것은 RESEARCH R10 |
| G5.2 | CoreFoundation의 자료형이 Objective-C의 객체로도 쓰이게 한다(toll-free bridging) | Foundation | G5.1 | T3 | `CFString`에 `NSString`의 메서드를 보내고 그 반대도 된다. 상수 문자열도 같다 | 끝 (2026-12-30). 문자열, 배열, 딕셔너리, 집합, 숫자, 데이터, 날짜, 널, 블록까지. 나머지 자료형의 클래스는 G5.3b와 G5.3d. 찾은 것은 RESEARCH R11 |
| G5.3a | Foundation의 Objective-C 쪽을 새로 쓴다. 첫째로 `Foundation.framework`와 그 헤더, 그리고 문자열, 컬렉션, 숫자, 데이터, 날짜, 예외의 공개된 메서드 | Foundation | G5.2 | T1, T3 | 헤더가 ARC와 모듈로 읽힌다. 그 클래스들을 쓰는 프로그램이 `alloc`과 `init`부터 형식 문자열까지 맞는 답을 낸다 | T3까지 (2026-12-30). 아직 없는 클래스가 필요한 메서드는 헤더에도 두지 않았고, 그 클래스와 함께 더한다 |
| G5.3b | 오류, 로캘, 시간대, 달력, 문자 집합, URL, 형식 만들기, 속성 문자열의 클래스 | Foundation | G5.3a | T3 | 위와 같다. `CFURL`과 `CFLocale` 등도 객체가 된다 | T3까지 (2026-12-31). 바이트 수, 측정, 사람 이름, 날짜 구성 요소를 글로 만드는 것은 G5.3e에서 한다. 파일을 읽고 쓰는 메서드와 URL이 가리키는 파일의 값은 G5.3d에서 한다 |
| G5.3c | 메시지를 담고 넘기기(`NSInvocation`, `NSProxy`), 이름으로 값을 읽고 지켜보기(KVC, KVO), 알림(`NSNotificationCenter`) | Foundation | G5.3a | T3 | 두 프로세서에서 인자를 레지스터와 스택에 나눠 가진 메시지가 그대로 넘어간다 | T3까지 (2026-12-31). 여러 스레드에서 한꺼번에 지켜보는 것은 T4. 프로그램 사이의 알림은 G4.5, 알림을 모아 보내는 줄(`NSNotificationQueue`)은 G5.3f |
| G5.3d | 파일(`NSFileManager`, `NSFileHandle`, 문자열과 데이터를 파일로), 묶음, 설정, 프로세스의 정보 | Foundation | G5.3b, G5.3c | T3 | 파일을 만들고 옮기고 읽는 것이 맞고, 없는 파일은 까닭이 담긴 오류를 준다. 묶음에서 언어에 맞는 자원을 찾는다 | T3까지 (2026-12-31). 묶음의 코드를 부르는 것은 T4. 설정은 `cfprefsd`(G4.5)가 파일에 쓰고, 그 서비스가 없을 때만 바꿀 때마다 직접 쓴다. URL로 된 설정 값과 북마크는 G5.3e. 문서의 종류는 CoreServices를 기다린다 |
| G5.3e | 직렬화(`NSCoding`, 속성 목록, JSON, XML)와 정규식, 조건식, 정렬 기준, `NSDecimalNumber`, 남은 형식 만들기 | Foundation | G5.3b, G5.3c | T3 | 적은 것을 읽으면 처음과 같다. 깨진 입력은 오류를 낸다 | T3까지 (2026-12-31). XML은 libxml2가 읽고, 그것과 libz를 앱도 쓸 수 있게 함께 지었다. 스트림에서 XML을 읽는 것은 G5.3f. 북마크는 파일 시스템의 번호가 있어야 하므로 T4에서 한다 |
| G5.3f | 실행 고리, 스레드와 잠금, 타이머, 작업의 줄(`NSOperationQueue`), 스트림, 다른 프로그램 띄우기(`NSTask`) | Foundation | G5.3d | T3, T4 | O-FR-10의 수용 기준 가운데 Objective-C | T3까지 (2027-01-01). 되돌리기(`NSUndoManager`)와 포트(`NSPort`)도 했다. 시험대가 스레드, 잠금, 타이머, 포트를 흉내 낸다. 시험대는 프로그램을 띄우지 못하므로 `NSTask`는 띄우기 직전까지만 시험했고 나머지는 T4. 찾은 것은 RESEARCH R11 |
| G5.3g | 남은 클래스. 일의 진행(`NSProgress`), 뒤에서 읽는 파일, 글에서 날짜와 링크 찾기(`NSDataDetector`). G7의 첫 앱들이 쓰는 이름의 목록이 나오면 그것을 먼저 한다 | Foundation | G5.3f | T3 | 첫 앱들이 쓰는 Foundation의 이름이 모두 있다 | T3까지 (2027-01-02). 적힌 셋을 모두 썼다. `NSDataDetector`는 링크, 전화번호, 영어와 한국어의 날짜를 찾고 우편 주소는 찾지 못한다. `NSProgress`를 다른 프로그램에 알리는 것은 없다. 첫 앱들의 목록은 Q1에 답한 뒤에 뽑는다 |
| G5.4 | Foundation의 Swift 쪽과 Combine | Foundation | G5.3a부터 g까지, G2.6 | T1, T3, T4 | O-FR-10의 수용 기준 가운데 Swift | |

### G3과 G6 그리기와 창

| ID | 할 일 | 레포 | 기다리는 것 | 시험 | 끝난 것으로 보는 때 | 상태 |
|---|---|---|---|---|---|---|
| G3.1 | DSX의 `subsystems/dsg/metal`에 있는 것과 우리 Indium의 차이를 줄이고, 한 곳에서 짓는다 | Indium, DSX(PR) | 없음 | T1, 호스트의 소프트웨어 Vulkan | 첫 장면이 Indium 레포의 것으로 그려진다 | |
| G6.0 | AppKit의 fork에 원본의 새 판을 받는다. macOS 27 모양의 컨트롤이 이때 들어온다(RESEARCH R13). 뺀 파일을 새로 쓰기 시작하면 받을 때 부딪히는 자리가 늘어나므로 G6.1보다 먼저 한다 | AppKit | 없음 | 그 레포의 `.github/scripts/tests/` | `develop`에 `NSRoundedGraphicsStyle.m`이 있고 GPL-3.0 파일이 없다. 새로 뺀 파일이 `excluded.txt`에 있다 | 끝났다 (2027-01-01) |
| G6.1 | CoreGraphics가 메모리의 그림에 그린다. 원본에서 뺀 GPL-3.0 파일 가운데 여기에 필요한 것을 새로 쓴다 | AppKit | G5.2, G6.0 | T1, T3(그린 그림을 정해 둔 그림과 견줌) | 선, 면, 그림, 자르기, 겹치기가 맞게 그려진다. 창이 없어도 된다 | 끝났다 (2027-01-02). TIFF와 GIF 읽기, 암호가 걸린 PDF는 남았다 |
| G6.2 | CoreText가 FreeType과 HarfBuzz로 글자를 놓는다. 한글을 처음부터 시험한다 | AppKit | G6.1 | T3 | 한글, 라틴 글자, 섞어 쓴 줄이 정해 둔 자리와 모양으로 나온다 | |
| G6.3 | IOSurface와 SkyLight의 약속을 정한다. 앱, WindowServer, DSX 사이에 오가는 것의 목록이다 | WindowServer, DSX(함께) | 없음 | T2 | 약속이 문서와 생성된 코드로 있고, 양쪽의 시험값이 같다 | |
| G6.4 | WindowServer. 창의 목록, 자리, 순서, 그림을 넘기기 | WindowServer | G6.3, G4.2 | T3, T4, T5 | 시험 프로그램의 창 하나가 호스트의 창 하나로 보인다 | |
| G6.5 | QuartzCore의 레이어를 `CARenderer`로 그려 IOSurface에 담는다. 속도와 애니메이션이 되는지 먼저 잰다 | AppKit | G6.1, G6.3, G3.1 | T3, T5 | 레이어의 그림과 움직임이 맞고, 잰 값이 RESEARCH에 있다 | |

### 그 뒤

G7부터는 차례가 가까워질 때 위와 같은 표로 나눈다. 지금 정해진 것만 적는다.

- **G7:** Q1의 앱마다 쓰는 기호와 클래스의 목록을 먼저 뽑는다(O-FR-1). AppKit의 원본에서 뺀 파일을 그 목록의 순서로 새로 쓴다. 목록이 없는 동안은 창, 버튼, 글 상자, 메뉴처럼 어느 앱에나 있는 것부터 한다. 시작할 때 원본을 한 번 더 받는다. 모양은 `NSAppearance`, 컨트롤, 메뉴와 창의 틀, 유리의 순서로 한다(O-FR-21, ARCHITECTURE §8).
- **G8:** OpenSwiftUI가 AppKit과 Core Animation 위에 그리는 부분이 먼저고 UIKit이 다음이다. UIKit은 Q2에 답한 뒤에 시작한다.
- **G9:** Q5에 답한 뒤에 한다. arm64용 바탕(G2.2)은 이것을 기다리지 않는다.
- **G10:** AppKit이 쓰는 소리(CoreAudio, AudioToolbox의 일부)만 G7에 앞당긴다.
- **마지막:** 데스크톱 환경은 G7에서 만든 재질과 수치로 그린다. Dock과 Finder의 배치를 어떻게 다르게 할지는 시작할 때 소유자에게 안을 보인다.

### 일하는 방법

- 한 항목은 `develop`에서 딴 브랜치 하나 이상으로 하고, 시험을 함께 넣어 PR로 `develop`에 합친다.
- 항목이 끝나거나 막히면 그 변경에서 위의 상태를 고친다.
- 다른 레포의 판이 바뀌면 이 레포의 `systems/versions.toml`을 먼저 고친다.
- 새로 가져오는 소스는 파일마다 라이선스를 확인하고 RESEARCH에 적는다(O-NFR-1).

## 열린 질문

| ID | 질문 |
|---|---|
| Q1 | 처음에 돌릴 macOS 앱 다섯 개. 이것이 AppKit에서 먼저 채울 부분을 정한다 |
| Q2 | UIKit을 WinObjC에서 시작할지. MIT이고 Objective-C이지만 2022년에 멈췄으므로 코드를 먼저 검토해야 한다 |
| Q3 | **정했다(2027-01-02, BREW).** 블록 런타임은 swift-corelibs-libdispatch의 `src/BlocksRuntime`을 쓰고, 문제가 될 만한 곳에는 기능을 더한다. libclosure의 소스에는 사용을 허락하는 글이 없다(RESEARCH R4). 더한 것과 시험하지 못한 것은 RESEARCH R12에 있다 |
| Q4 | CFNetwork를 무엇에서 시작할지. darling-cfnetwork는 쓸 수 없다(RESEARCH R3). Apple이 공개한 CFNetwork-129.20과 새로 쓴 것을 합치자는 제안이 있다 |
| Q5 | ARM 코드 번역을 어느 레포가 맡는가. 격리 칸에 맞춰야 하므로 DSX의 일일 수 있다 |
| Q7 | launchd, `notifyd`, `logd`를 고정된 바탕에 둘 것인가. 짝인 라이브러리(libxpc 등)가 libSystem 안에 있어 그쪽을 제안한다(RESEARCH R6). DSX의 INTENT D14는 "시스템 서비스" 계층에 두었다 |
| Q8 | 계층을 나누는 자리(ARCHITECTURE §7)와, Apple의 것을 고르면 함께 바뀌는 묶음. 공개되지 않은 프레임워크 쪽은 추정이다 |
| Q9 | OpenGL을 어느 레포가 맡는가. 설계에 없었는데 AppKit의 원본이 OpenGL을 쓰고, 오래된 앱도 부른다. 첫 앱 다섯(Q1)이 쓰는지 보고 정한다 |
| Q10 | 모양이 macOS와 얼마나 달라야 하는가(INTENT D14). 전체 모습이 아주 비슷하면 그림을 새로 그려도 Apple이 문제 삼을 수 있다. 사람들이 받아 쓰게 배포하기 전에 법률 전문가의 검토를 받자는 제안이 있다 |
| Q11 | 창 뒤의 다른 창이 비치는 효과를 누가 그리는가. 창 하나가 호스트의 창 하나라서 뒤의 그림은 호스트만 안다(RESEARCH R13). 호스트가 흐리게 그려 주는 기능을 DSX가 쓸 수 있는지 G6.3에서 함께 본다 |

## DSX의 문서와 다른 것

설계 문서가 DSX의 INTENT D14와 SPEC G-FR-2보다 뒤에 나왔다. DSX의 문서를 고치는 일은 소유자가 정한다.

| 층 | DSX의 문서 | GalapagOS의 설계 |
|---|---|---|
| AppKit | GNUstep 라이브러리(LGPL)를 참고한다 | darling-cocotron(MIT)을 fork하고, 섞여 있는 GPL-3.0 파일은 빼고 새로 쓴다 |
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
