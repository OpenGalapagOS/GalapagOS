# RESEARCH

이 문서는 GalapagOS에서 확인한 것을 기록한다. 조사에 쓴 스크립트는 남기지 않고, 무엇을 어떻게 확인했고 무엇이 나왔는지만 남긴다.

법률에 관한 내용은 파일에 적힌 것을 읽은 결과이지 법률 검토가 아니다. 공개 전에 전문가의 확인이 필요하다.

## R1. `xnu-12377.121.6`에 맞는 판 (2026-12-29)

질문: 바탕의 소스를 어느 판으로 고정해야 커널과 맞는가.

방법: Apple이 macOS 판마다 함께 낸 소스를 적어 두는 [distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS)를 읽었다. 태그마다 `release.json`(이름과 태그)과 서브모듈(이름과 commit)이 있다. 최신 태그를 골라 맞추는 추측이 필요 없다.

결과: 이 커널은 macOS 26.5에만 있다.

| macOS 태그 | 그 태그가 가리키는 xnu commit |
|---|---|
| macos-260 | `f6217f891ac0` |
| macos-261 | `bbb1b6f9e71b` |
| macos-262 | `4d495c6e23c5` |
| macos-263 | `043036a2b371` |
| macos-264 | `5c306bec31e3` |
| **macos-265** | `ac9718fb1af6` = `xnu-12377.121.6` |

`versions.toml`에서 `manifest = true`인 20개는 모두 `macos-265`(commit `83390100289c`)가 적은 commit이다. `sources.py evidence`가 이 비교를 다시 한다.

**Swift:** Swift는 이 목록에 없다. 6.3 줄기라는 것은 근거가 있다.

- Swift 소스의 `include/swift/AST/RuntimeVersions.def`와 `utils/availability-macros.def`(`swift-6.3.2-RELEASE`)는 6.3 런타임이 macOS 26.4부터 들어 있다고 적는다.
- Apple의 [Xcode 26.5 릴리스 노트](https://developer.apple.com/documentation/xcode-release-notes/xcode-26_5-release-notes)는 Swift 6.3과 macOS 26.5 SDK가 들어 있다고 적는다.

그 안에서 `.2`를 고른 것은 추정이다. 같은 릴리스 노트가 6.3.2에서 바뀐 동작을 알려진 문제로 설명하기 때문이다.

**DSX와 비교:** DSX(develop `824af4d`)의 `dsx/kernel/xnu/revision`과 `subsystems/dsg/userland/revision`이 적은 commit과 견주었다. 양쪽에 다 있는 25개가 모두 같았다. Apple의 목록에 없는 것은 DSX가 고른 판을 따랐다.

| 소스 | 판 | 비고 |
|---|---|---|
| cctools | 1035.1.102 | 26.5에 든 판인지는 확인하지 못했다 |
| Libm | 2026 | 오래된 판이다. 헤더 네 개만 쓴다 |
| CarbonHeaders | 18.1 | 오래된 판이다. 헤더만 있다 |
| mig | bootstrap_cmds-138 | `macos-265`가 적은 것과 같은 138을 Linux에서도 돌게 고친 markmentovai의 fork |
| llvm | 20.1.8 | 짓는 데 쓰는 컴파일러와 같은 줄기 |
| openlibm | 0.8.7 | 공개된 태그 |

결정: 위의 판으로 고정한다. 커널만 쓰는 BearSSL, Monocypher, iig, minidarwin은 DSX에 남는다.

## R2. darling-libxpc의 라이선스 (2026-12-29)

질문: 처음에 "표시 없음"으로 보였던 이 레포의 코드를 쓸 수 있는가.

방법: 파일마다의 머리말을 읽고 git 기록을 보았다. 파일별 결과는 `licences-darling-libxpc.tsv`에 있다.

결과: **쓸 수 없다.** 지금 코드는 GPL-3.0-or-later다.

확인한 commit: `12de628b8d1c9a62cb705d3a1832ab2c65d7ce5d`. 레포에 LICENSE 파일은 없다.

파일 185개 가운데 124개에 GPL-3.0-or-later 표시가 있다. `src/`의 라이브러리 소스는 `src/bsm_wrappers.c`(BSD-3-Clause, OpenBSM) 하나를 빼고 전부다.
표시가 없는 60개는 대부분 시험과 빌드 파일이고, 라이브러리에 닿는 것은 `include/xpc/`의 `availability.h`, `base.h`, `launchd.h`, `launchd_defs.h`와 `internal-include/xpc_requirement.h`다.
이 가운데 `base.h`에는 "Copyright (c) 2009-2011 Apple Inc. All rights reserved."만 있다. Apple SDK의 헤더로 보이므로 가져오지 않는다.

NextBSD에서 온 코드는 이제 없다. 2021년 3월부터 다시 썼고(`675120a`, `8596b6c`), 2021-04-22의 `efee6f6`에서 모든 파일에 GPL 머리말을 붙였다.

**다시 쓰기 전의 판은 git 기록에 남아 있다.** 마지막 판은 `f72de1d`(2017-04-02)다.

| `f72de1d`의 파일 | 표시 |
|---|---|
| `xpc_array.c`, `xpc_connection.c`, `xpc_dictionary.c`, `xpc_misc.c`, `xpc_type.c`, `xpc_internal.h` | iXsystems, BSD 2-Clause |
| `subr_nvlist.c`, `subr_nvpair.c`, `msgio.c`, `nv*.h` 등 | FreeBSD, BSD |
| `mpack.c`, `mpack.h` | MIT |
| `xpc_activity.c`, `xpc_errors.c` | Darling, GPL. 쓸 수 없음 |
| `xpc_private.c`, `stub.c` | 표시 없음 |
| `xpc/*.h` | Apple 저작권만 있거나 표시 없음. 쓸 수 없음 |

결정: libxpc는 새로 쓴다(INTENT D5). BSD로 표시된 여섯 파일은 출발점이나 참고로 쓸 수 있지만, 메시지 형식이 Apple의 것과 같은지는 확인하지 않았다.

## R3. darling-cfnetwork의 라이선스 (2026-12-29)

질문: 처음에 "표시 없음"으로 보였던 이 레포의 코드를 쓸 수 있는가.

방법: 파일마다의 머리말을 읽고, 표시가 없는 파일은 apportable/Foundation(`f7fe19a8d9f9`)의 같은 이름 파일과 줄 단위로 견주었다. 파일별 결과는 `licences-darling-cfnetwork.tsv`에 있다.

결과: **통째로는 쓸 수 없다.** 다섯 가지가 한 트리에 섞여 있다.

확인한 commit: `43384c0daade2015791eba51538af67b1f25c4e1`. 심볼릭 링크를 뺀 265개를 보았다. 루트에 LICENSE 파일은 없고, `src/APPLE_LICENSE`는 Apple의 것만 가리킨다.
시험(`tests/`)을 뺀 164개는 이렇게 나뉜다.

| 온 곳 | 파일 | 라이선스 | 근거 |
|---|---|---|---|
| Apple CFNetwork-129.20 | 69 | APSL 2.0 | 파일마다 머리말 |
| Apportable의 CFNetwork | 38 | MPL 2.0 | 파일에는 "Copyright (c) 2014 Apportable. All rights reserved."뿐이거나 아무 표시도 없다. 같은 파일이 [apportable/Foundation](https://github.com/apportable/Foundation)의 `System/CFNetwork`에 있고, 그 레포의 `LICENSE`가 MPL 2.0이라고 적는다 |
| Apportable의 Foundation | 21 | LGPL 2.1 | 위와 같은데 `System/Foundation`에서 왔다. 같은 `LICENSE`가 그 폴더는 LGPL 2.1이라고 적는다. `d7db06b`(2021-03-07)에서 옮겨 왔다 |
| Darling | 11 | GPL-3.0-or-later | 파일마다 머리말 |
| Darling으로 보이는 것 | 24 | **표시 없음** | `src/CFNetworkATS.c`, `src/URL/NSURLSessionCurl.m`, `src/URL/NSURLDownload.m` 등. 빌드 파일과 README 포함 |
| Public Suffix List | 1 | MPL 2.0 | 파일과 `THIRD-PARTY-NOTICES.md` |

`THIRD-PARTY-NOTICES.md`는 "Apple의 것도 아니고 GPL 3.0도 아닌 것"을 적는다면서 Public Suffix List 하나만 적었다. Apportable의 파일이 빠졌으므로 이 문서만 믿을 수 없고, 표시 없는 24개는 GPL로 보는 것이 안전하다.
또 Apportable에서 온 파일도 Darling이 그 뒤에 고쳤다. 고친 부분의 라이선스는 적혀 있지 않다.

결정: Darling의 레포에서는 가져오지 않는다(INTENT C4, C5). 무엇에서 시작할지는 정하지 않았다(PROJECT Q4). 제안: Apple의 원본 [CFNetwork-129.20](https://github.com/apple-oss-distributions/CFNetwork)(APSL)을 직접 받고, URL 불러오기는 apportable/Foundation의 `System/CFNetwork`(MPL 2.0) 원본을 검토하거나 새로 쓴다. LGPL인 `NSURL*.m`은 INTENT D10에 따라 참고만 한다.

**남은 의문:** Apportable이 낸 파일의 권리를 모두 가졌는지는 확인할 수 없다. `CFNetworkErrors.h`처럼 표시 없는 헤더는 Apple SDK와 모양이 같다.

## R4. 고정한 소스의 라이선스 (2026-12-29)

질문: 고정한 소스가 INTENT D10의 표와 맞고, Apache-2.0과 함께 배포할 수 있는가(O-NFR-1).

방법: 시험과 도구를 뺀 소스 파일의 머리말을 셌다.

결과: 대체로 APSL 2.0이다. `versions.toml`의 `licence`는 이 결과를 줄인 것이다. 아래는 표와 다르거나 알아 두어야 할 것이다.

**xnu 안의 corecrypto:** `EXTERNAL_HEADERS/corecrypto`에 42개, `osfmk/corecrypto`에 44개, `osfmk/arm64/corecrypto`에 3개, 모두 89개가 Apple의 "Internal Use License"다. 한 조직 안에서 확인하는 데만 쓸 수 있고 넘겨줄 수 없다.
그래서 `sources.py prepare`는 이 글이 있는 파일을 모두 빼고 `build/src/`에 놓는다. DSX도 같은 89개를 뺀다. corecrypto를 새로 만들기로 한 결정과 맞는다(O-FR-7).

**libclosure (`libclosure-96`):** 소스 파일의 머리말이 `@APPLE_LLVM_LICENSE_HEADER@`라는 채워지지 않은 자리표시뿐이다. 레포에 LICENSE 파일도 없고, APSL이라는 말은 어디에도 없다. MIT 글이 있는 것은 설명 문서 `BlockImplementation.txt`와 `BlockSpec.rtf`뿐이다.
이름으로 보아 LLVM에 낸 것과 같은 라이선스를 뜻한 듯하지만 추정이다. DSX의 `revision`은 이 소스를 "MIT and Apache-2.0"으로 적었고, DSX의 `licences.py`는 이 자리표시를 라이선스 글로 세어 넘어간다. 같은 코드에서 갈라진 것 둘은 표시가 분명하다.

- LLVM `compiler-rt/lib/BlocksRuntime`: MIT
- swift-corelibs-libdispatch `src/BlocksRuntime`: Apache-2.0 WITH Swift-exception

그래서 받아서 빌드해 보는 데는 쓰되, **배포할 이미지에는 swift-corelibs-libdispatch의 것을 쓰는 쪽을 권한다.** 어떤 ABI 차이가 있는지는 아직 보지 않았다.

**xnu의 APSL에는 한 문장이 더 있다.** 시험과 도구를 뺀 `xnu` 소스 3,449개 가운데 2,903개, 그리고 Libc, libpthread, Libsystem, libplatform의 일부는 머리말에 "Apple 운영체제의 불법이거나 허락받지 않은 복제본을 만들거나 가능하게 하는 데, 또는 Apple 운영체제 사용권 계약을 우회하는 데 쓸 수 없다"는 뜻의 문장이 있다.
GalapagOS는 Apple의 운영체제 파일을 쓰지 않으므로 어긋나 보이지는 않지만, 공개 전에 전문가가 볼 첫 항목이다.

**허락하는 글이 없는 파일:** 저작권 표시만 있거나 아무것도 없는 소스다. 레포의 다른 파일이 APSL이어도 그 파일이 APSL이라고 적혀 있지는 않다.

| 소스 | 라이브러리에 들어가는 파일의 예 |
|---|---|
| objc4 | `runtime/NSObject.h`, `runtime/NSObjCRuntime.h`, `runtime/llvm-DenseMap.h`, `runtime/hashtable.h`, `runtime/objc-env.h` 등. 루트의 `APPLE_LICENSE`는 APSL |
| removefile | `removefile.c`, `removefile.h`, `checkint.h`. 루트의 `LICENSE`는 다른 사람(Matthew D. Gauthier)의 MIT |
| CommonCrypto | `lib/CommonCollabKeyGen.c`, `lib/CommonKeyDerivationSPI.c`, `libcn/CommonBuffering.c`. 루트에 LICENSE 없음 |
| libmalloc | `src/instrumentation.c`, `src/malloc_type_stubs.c`. `src/xzone_malloc/`은 mimalloc에서 온 MIT이고, 전문은 그 폴더의 `LICENSE`에 있다 |
| Libm | `Source/`의 Intel과 ARM 코드 대부분. 그래서 헤더 네 개만 쓴다 |
| Librpcsvc | `yp.x`, `yppasswd.x`만 Sun RPC의 글이 있다. 나머지는 쓰지 않는다 |

**배포:** APSL 2.0은 고친 소스를 공개하고 라이선스 전문을 함께 주라고 한다. 패치와 고정한 판을 이 레포에 두는 것이 그 때문이다.

## R5. DSX가 짓는 바탕 (2026-12-29)

질문: 바탕을 Apple의 SDK 없이 Linux에서 어디까지 지을 수 있는가.

방법: 같은 일을 하는 코드가 DSX의 `subsystems/dsg/userland`에 이미 있어, 새로 만들지 않고 그것을 돌려 보았다. DSX의 develop `824af4d`다.

결과: `build.py check`는 dyld, libSystem과 그 구성원, libc++, libobjc와 첫 프로그램 `hello`를 x86_64용으로 짓고 파일을 검사한다. README는 아직 아무 파일도 실행해 보지 않았다고 적는다.

2026-12-29에 이 작업 컴퓨터에서 확인한 것:

| 단계 | 결과 |
|---|---|
| 도구의 단위 시험(`macho_test.py`, `licences_test.py`) | 10개 모두 통과 |
| `fetch`: 고정한 소스 모두와 패치 | 아래의 한 가지를 고치고 통과 |
| `headers`, `build`, `check` | **돌리지 못했다.** clang, lld, llvm 20과 tcsh, flex, unifdef, gawk이 없다 |

GitHub에서 도는 작업(`test-dsg-userland.yml`)의 실행 기록은 2026-12-30에 0건이었다. 그래서 짓기가 끝까지 되는지는 어디에서도 확인된 기록을 찾지 못했다.

`fetch`는 처음에 멈췄다. `dsx/kernel/xnu/build.sh`가 어느 단계에서나 `www.bearssl.org`에서 BearSSL을 먼저 받는데, 이 컴퓨터에서는 그 주소가 막혀 있다. BearSSL은 커널을 지을 때만 쓰이므로, 시험용 사본에서 `fetch`와 `headers` 단계는 건너뛰게 했다. DSX의 레포는 고치지 않았다.

### Libsystem 레포로 옮길 것

| DSX에서 | 무엇 |
|---|---|
| `subsystems/dsg/userland/` 전부 | 짓는 도구, 직접 쓴 헤더(`include/`)와 작은 라이브러리(`lib/`), 시험 |
| `patches/dyld`, `patches/Libinfo`, `patches/objc4`, `patches/xnu-libsyscall` | 패치 다섯 개. 여기서 고정한 소스에 그대로 대어지는 것을 확인했다 |
| `.github/workflows/test-dsg-userland.yml` | GitHub에서 짓는 작업 |

옮기기 전에 풀 것:

- `build.py`는 DSX의 커널 폴더에 기댄다. `dsx/kernel/xnu/revision`의 판, `build.sh headers`가 만드는 mig와 Availability 헤더와 내보낸 헤더가 필요하다. 커널은 DSX에 남으므로(INTENT D3) 이 헤더를 넘겨주는 방법을 정해야 한다.
- `libxpc`, `os_log`, `notify`, `asl`, 샌드박스, 설정은 "서비스가 없다"고 답하는 대역이다. 진짜는 launchd 레포의 일이다(G4).
- `libcorecrypto`는 부르면 프로그램을 끝낸다. `arc4random(3)`과 `mkstemp(3)`도 그렇다.
- `include/xpc/`와 `include/corecrypto/`의 헤더는 공개된 소스가 부르는 모양을 보고 새로 쓴 것이라고 `patches/README.md`가 적는다.

### 옮긴 뒤 지은 결과 (2026-12-30)

[Libsystem 레포](https://github.com/OpenGalapagOS/Libsystem)로 옮기고 이 작업 컴퓨터(Ubuntu 24.04, clang과 lld 20.1.2)에서 `build.py check`를 돌렸다. **끝까지 지어졌다.** Mac, Xcode, SDK는 쓰지 않았다.

| 본 것 | 결과 |
|---|---|
| 컴파일 | 파일 2,218개 모두 |
| 링크 | dyld, libSystem과 그 구성원 스물다섯, libobjc, libc++, libc++abi, `hello`. 풀리지 않은 기호가 없다 |
| 지은 파일의 검사(`tools/check.py`) | 모두 통과 |
| 다시 지었을 때 | 다른 폴더에서 한 번 더 지은 31개 파일이 바이트까지 같다. 처음에는 dyld 하나가 달랐다. 타입의 배치로 만드는 번호에 폴더의 이름이 들어가서였고, 고쳤다(Libsystem PR #2) |
| 걸린 시간 | 프로세서 넷에서 약 2분 |

아직 실행해 보지는 않았다. DSG의 커널이 프로그램을 돌릴 수 있어야 하고(DSX의 G1), 그래서 O-FR-6의 첫 수용 기준 가운데 남은 것은 Swift 런타임이다.

위의 "옮기기 전에 풀 것"은 이렇게 되었다.

- **DSX의 커널 폴더:** 기대지 않는다. mig와 Availability 헤더를 고정한 소스에서 직접 만든다(`tools/host.py`). 커널을 설정하거나 지을 필요가 없었고, tcsh와 BearSSL도 필요 없다. 판은 이 레포의 `systems/versions.toml`에서 읽는다.
- **서비스의 대역:** 그대로 두었다. launchd 레포가 생길 때 바뀐다.
- **`libcorecrypto`:** 난수는 커널의 `getentropy(2)`로 답한다. 해시(SHA-1, SHA-256, SHA-384)는 아직 없고, 부르면 이름을 말하고 끝난다. **ARM용을 짓기 전에 해시가 있어야 한다.** libmalloc은 Intel에서는 xzone malloc을 켜지 않지만(`src/malloc_config.c`), ARM에서는 켜고, 그 시작에서 SHA-256을 부른다(`src/xzone_malloc/xzone_malloc.c`).
- **새로 쓴 헤더:** `include/corecrypto/`의 함수는 Libc, libmalloc, dyld, Libsystem이 부르는 것뿐임을 확인했다. 규칙은 그 레포의 `patches/README.md`에 있다.

## R6. 계층을 나눌 수 있는 자리 (2026-12-30)

질문: DSX의 INTENT D14가 정한 계층(develop `b956061`)이 우리 레포와 맞는가. 공개된 소스에서 서로 떼어 쓸 수 없는 것은 무엇인가.

방법: 고정한 소스에서 서로의 비공개 헤더와 함수를 부르는 곳을 찾았다. 공개되지 않은 프레임워크는 볼 수 없으므로 그쪽은 추정이라고 적는다. Apple의 바이너리는 보지 않았다.

| 자리 | 본 것 | 뜻 |
|---|---|---|
| dyld와 libobjc | libobjc가 비공개 헤더 `mach-o/dyld_priv.h`의 `_dyld_objc_register_callbacks`로 자기를 dyld에 등록한다(`objc4/runtime/objc-os.mm`) | 둘은 한 판이어야 한다 |
| libobjc와 libSystem | libdispatch의 시작이 `_objc_init()`을 부른다(`libdispatch/src/object.m`) | libSystem이 시작할 때 libobjc가 함께 시작한다. Objective-C 런타임만 따로 바꿀 수 없다 |
| Swift 런타임과 dyld, libobjc | `objc/objc-internal.h`를 쓰고 `_dyld_find_protocol_conformance`를 부른다(`stdlib/public/runtime/ImageInspectionMachO.cpp`, `ProtocolConformance.cpp`) | dyld, libobjc와 함께 둔다 |
| libxpc와 libSystem | libxpc는 libSystem의 구성원이고(`Libsystem/requiredlibs`), libSystem의 시작과 `fork(2)`가 그 비공개 함수를 부른다(`Libsystem/init.c`) | libxpc는 libSystem에서 뺄 수 없다 |
| libxpc와 launchd | libxpc의 프로토콜은 공개되지 않았다. 둘이 같은 비공개 메시지를 쓴다 [추론] | launchd를 바꾸면 libSystem의 구성원도 바꾸어야 한다. 그래서 고정된 바탕에 둔다 |
| 알림과 로그 | `libsystem_notify`, `libsystem_trace`, `libsystem_asl`도 libSystem의 구성원이고, 저마다의 서버와 비공개 메시지로 말한다 | 서버(`notifyd`, `logd`)는 libSystem과 같은 쪽이어야 한다 |
| Apple의 계층과 우리 libSystem | Libsystem 레포의 `NOT_MADE`에 만들지 않은 구성원이 열넷 있다(`libcommonCrypto`, `libquarantine`, `libsystem_containermanager` 등) | Apple의 프레임워크가 이것을 부르면 시작하지 못한다 [추론]. DSX의 Q44가 풀 일에 든다 |
| CoreGraphics, QuartzCore, WindowServer, AppKit | 모두 공개되지 않았다 | AppKit과 WindowServer가 비공개로 묶여 있다는 것은 DSX R34에 있다. 창을 만드는 공개 API가 AppKit뿐이므로 우리 것도 둘을 한 계층에 둔다. 그리기와 창 사이는 공개 클래스 `CARenderer`로 가를 수 있어 보인다 [추론] |
| CoreFoundation과 `cfprefsd`, Foundation과 CFNetwork | 설정은 CoreFoundation이 `cfprefsd`에 비공개 메시지로 묻고, `NSURLSession`은 CFNetwork 안에 있다 [추론] | 한 계층에 둔다 |

**DSX의 표와 다르게 본 것:**

1. **Objective-C 런타임과 Swift 런타임은 고르는 계층에 들 수 없다.** dyld, libSystem과 비공개로 묶여 있고, dyld와 libSystem은 커널과 같은 판이어야 한다. DSX의 "바탕" 계층은 CoreFoundation과 Foundation만 남는다. 우리 문서의 "바탕"(SPEC §1)과 이름이 겹치므로 계층의 이름은 Foundation이라고 적는다.
2. **launchd는 고르는 계층에 들기 어렵다.** 짝인 libxpc가 libSystem 안에 있다. 시스템 서비스 계층은 launchd가 띄우는 것으로 줄인다.
3. **표에 없는 것이 있다.** dyld와 libSystem, WindowServer, CoreServices, CoreImage와 ImageIO, Accelerate, CFNetwork, Security, CoreData, Combine이다. 넣은 자리는 ARCHITECTURE §7에 있고, 근거가 없는 자리는 제안이다.
4. **데스크톱만 따로 바꾸기는 어렵다.** DSX의 G-FR-9는 데스크톱을 바꿔도 다른 계층의 선택이 그대로라는 것을 수용 기준으로 둔다. Apple의 데스크톱 프로그램(Dock, Finder)은 Apple의 AppKit과 WindowServer를 비공개로 부를 것이므로 함께 바뀐다 [추론]. 같은 요구사항의 "함께 바뀌어야 하는 계층은 함께 바꾼다"와도 부딪친다.

## R7. 레포의 경계 (2026-12-30)

질문: 남은 레포 여덟을 만들기 전에, 무엇을 어느 레포에 두어야 한 변경이 늘 두 레포를 고치게 되지 않는가.

방법: AppKit의 원본(darling-cocotron `031a7ef`)의 소스와 빌드 파일, swift-corelibs-foundation의 폴더, Apple의 launchd-842.92.1을 읽었다. 돌려 보지 않았다.

| 본 것 | 뜻 |
|---|---|
| 원본은 창 시스템과 말하는 코드를 CoreGraphics의 `CGS*` 파일에 두고, X11과 Wayland를 그 뒤에서 갈아 끼운다(`CoreGraphics/CGS.m`). AppKit에도 X11과 Wayland에 맞춘 부분이 따로 있다 | CoreGraphics에는 갈아 끼우는 경계가 이미 있고 SkyLight가 그 자리에 들어간다. AppKit의 그 부분도 SkyLight를 부르는 것으로 바꾼다 |
| 이름이 `CGS`로 시작하는 파일 115개 가운데 57개의 머리말이 GPL-3.0이다. `CGSConnection.m`, `CGSWindow.m`, `CGS.m`이 든다. 레포의 `LICENSE`는 MIT다 | 창에 대한 코드는 원본에서 가져올 수 없고 새로 쓴다. 새로 쓰는 것은 fork가 아니라 WindowServer 레포에 둔다 |
| AppKit은 ImageIO, CoreServices, UniformTypeIdentifiers, CoreAudio, AudioToolbox, OpenGL을 링크한다(`AppKit/CMakeLists.txt`). CoreGraphics는 IOKit, IOSurface, ColorSync를 링크한다 | ImageIO와 소리의 일부는 G7, IOKit은 G6에 있어야 한다. IOSurface, ColorSync, OpenGL은 설계에 없었다 |
| CoreImage의 클래스 몇 개가 원본의 QuartzCore 폴더에 있지만 빌드 파일에서 빠져 있다 | CoreImage 레포의 것과 겹치지 않는다 |
| CoreAutoLayout은 Foundation을 링크하고, Foundation이 그것을 다시 내보낸다(`CMakeLists.txt`의 설명) | 레포를 통째로 하나씩 지을 수 없다 |
| swift-corelibs-foundation에 `Sources/FoundationNetworking`이 있고 `URLSession`이 그 안에 있다 | CFNetwork를 Foundation과 따로 두면 한 소스를 두 레포가 나눠 갖는다 |
| launchd-842.92.1의 소스 38개 가운데 31개가 Apache-2.0이다. `liblaunch/launchd.ops`와 `src/`의 `config.h`, `helper.defs`, `ktrace.c`, `ktrace.h`, `log.c`, `log.h`에는 표시가 없다 | 옛 판에서 시작하는 길이 라이선스로는 열려 있다. libxpc는 여전히 새로 써야 한다(R2) |

이름: 여덟 레포의 이름은 Apple의 상표 목록에 없다(2026-12-29에 받은 사본). `Foundation`은 `FoundationDB`의 일부로만, `WebKit`은 그대로 있다.

결정: ARCHITECTURE §4. 설계의 레포 목록은 그대로 두고, CFNetwork는 CoreServices에서 Foundation으로, PDFKit은 CoreImage에서 AppKit으로 옮겼다.

## R8. 암호 라이브러리 고르기 (2026-12-30)

질문: corecrypto 자리에 무엇을 놓는가(O-FR-7). dyld와 libmalloc이 부르는 해시가 먼저고, 그다음이 `CommonCrypto`의 대칭 암호다.

방법: `CommonCrypto`(고정한 판)의 `include/CommonCryptor.h`가 앱에 약속하는 알고리즘을 적고, 후보의 파일 목록과 비교했다. 쓸 파일은 머리말을 읽었다.

`CommonCrypto`가 약속하는 암호는 AES, DES, 3DES, CAST, RC4, RC2, Blowfish다. 오래된 것도 이미 빌드된 앱이 부르므로 빼지 못한다(INTENT C1).

| 후보 | 라이선스 | 위의 암호 | 결론 |
|---|---|---|---|
| OpenSSL 3.5 | Apache-2.0 | `crypto/`에 모두 있다. MD2, MD4, RIPEMD도 있다 | 고른다 |
| BoringSSL | Apache-2.0 | 있다. CAST와 Blowfish는 `decrepit/`에 있다 | 판에 번호를 붙여 내지 않으므로 태그로 고정할 것이 없다 |
| TF-PSA-Crypto(Mbed TLS) | Apache-2.0 또는 GPL-2.0 | DES, CAST, RC4, RC2, Blowfish의 파일이 없다 | 모자란다 |
| BearSSL | MIT | 확인하지 않았다 | 이 컴퓨터에서 `www.bearssl.org`가 막혀 있다. DSX는 커널에 쓴다 |

OpenSSL 3.5는 오래 지원하는 판이다. 지원은 2030년까지다.

쓰는 방법:

- **필요한 파일만 짓는다.** 해시에는 `crypto/sha`의 세 파일이면 된다. `libcrypto` 전체를 싣지 않는다. dyld는 libSystem 없이 돌므로 다른 것에 기대는 코드를 넣을 수 없다.
- **OpenSSL의 이름을 밖에 내보이지 않는다.** 자기 OpenSSL을 싣고 오는 앱이 많다.
- **C 코드로 시작한다.** 지금 부르는 곳은 프로그램이 시작할 때의 작은 자료와 코드 서명뿐이다. 프로세서의 해시와 암호 명령을 쓰는 코드(`crypto/sha/asm` 등)는 큰 자료를 다루는 `CommonCrypto`를 지을 때 넣는다(PROJECT G2.4).

확인: `crypto/sha`의 세 파일과 그것이 부르는 헤더 아홉에 모두 Apache-2.0 머리말이 있다.

## R9. 지은 바탕을 처음 불러 보았다 (2026-12-30)

질문: 지은 파일의 코드가 실제로 맞는 답을 내는가. T4(DSG의 커널)를 기다리지 않고 어디까지 볼 수 있는가.

방법: Libsystem의 `tests/built/`. 지은 라이브러리를 Linux의 프로세스 하나에 올려, dyld가 하듯 주소를 맞추고 이름을 잇는다. 커널에 묻는 명령은 멈추는 명령으로 바꾸고, 시험이 정한 답을 준다. arm64는 QEMU로 돌린다. 시험 프로그램도 macOS용으로 지어 부르므로 가변 인자와 `long double`까지 앱과 같은 약속으로 부른다.

결과: 두 프로세서 모두 `libSystem_initializer`와 `_objc_init`이 끝까지 돌고, 문자열, 메모리, 정렬, 숫자, 힙, 수학, 해시, Objective-C, C++의 시험이 통과한다. 걸리는 시간은 3초쯤이다.

파일을 검사하는 것(T1)으로는 보이지 않던 결함 넷을 찾아 고쳤다(Libsystem PR #9).

| 결함 | 고치지 않았으면 |
|---|---|
| lld 20은 다시 내보내는 라이브러리를 목록에 두 번 적고 번호는 한 번만 센다. dyld는 둘 다 센다 | libSystem이 이름을 엉뚱한 라이브러리에서 찾아 어떤 프로그램도 시작하지 못한다 |
| openlibm이 `double`을 묻는 함수의 이름이 macOS에서는 `long double`의 것이다(x86_64) | `fma()` 등이 틀린 값을 낸다 |
| `libobjc-trampolines.dylib`를 짓지 않았다 | 블록을 메서드로 쓰는 프로그램이 죽는다 |
| `complex.h`가 arm64를 모른다 | arm64에서 복소수를 쓰는 코드가 지어지지 않는다 |

시작할 때 커널에 묻는 것은 많지 않다. DSG의 커널이 답해야 하는 것이다. [관찰, `hello`보다 작은 시험 하나에서]

- **Mach trap:** `mach_vm_allocate`(10), `mach_vm_deallocate`(12), `mach_vm_map`(15), `mach_port_deallocate`(18), `mach_port_construct`(24), `mach_reply_port`(26), `task_self`(28), `host_self`(29), `mach_msg2`(47). arm64는 `mach_absolute_time`(3)과 `mach_timebase_info`(89)도 부른다.
- **메시지:** `host_info`(200), `host_get_clock_service`(206), `semaphore_create`(3418), `mach_vm_map`(4811), `task_restartable_ranges_register`(8000)와 `_synchronize`(8001). arm64는 `mach_vm_deferred_reclamation_buffer_allocate`(4822)도 보낸다.
- **시스템 콜:** `getpid`, `ioctl`, `mprotect`, `csops`, `issetugid`, `bsdthread_register`, `getentropy`.
- **지켜야 하는 약속:** `madvise(MADV_ZERO)`는 정말로 0으로 채워야 한다. 그러지 않으면 `calloc()`이 지저분한 메모리를 준다. arm64의 libmalloc은 16 GiB와 63 GiB 사이에 24 GiB를 한 번에 예약하고, 예약하지 못하면 프로그램을 끝낸다. 메모리는 낮은 주소부터 주어야 한다. libmalloc이 주소의 일부를 32비트에 담는다.
- 블록을 Objective-C의 객체로 다루는 것은 CoreFoundation이 블록에 클래스를 준 뒤에만 된다. Foundation 없이 그러면 macOS에서도 죽는다 [추론]. G5.1과 G5.2가 맡는다.

## R10. CoreFoundation을 macOS의 것으로 지을 수 있는가 (2026-12-30)

질문: swift-corelibs-foundation의 CoreFoundation은 Swift 런타임 위에 서도록 만든 것이다. 그것을 Apple의 것과 같은 모양으로, 두 프로세서에 맞게 지을 수 있는가. 라이선스는 맞는가.

방법: `swift-6.3.2-RELEASE`의 `Sources/CoreFoundation`을 Libsystem이 만든 헤더로 지어, 막히는 곳을 하나씩 고쳤다. 지은 것은 Libsystem의 시험대(R9)로 불러 보았다.

결과: 지을 수 있다. C 파일 86개 가운데 고친 것은 작은 패치 둘에 다 들어간다. 문자열, 컬렉션, 숫자, 날짜, 언어, 속성 목록의 시험이 두 프로세서에서 통과한다.

- **값의 모양은 고르는 것이다.** 헤더가 스스로 Swift 런타임을 고르므로(`DEPLOYMENT_RUNTIME_SWIFT`) 패치가 그것을 뒤집는다. 그러면 값의 머리가 macOS처럼 두 칸이 된다. 컴파일러가 앱에 넣는 상수 문자열도 이 모양이다.
- **Objective-C로 가는 길은 지워져 있다.** 공개된 소스에서 `CF_IS_OBJC`는 늘 거짓이고 `CF_OBJC_FUNCDISPATCHV`는 비어 있다. 부르는 자리는 그대로 남아 있으므로 G5.2에서 그 매크로를 채우면 된다.
- **ICU가 필요하다.** 언어, 날짜, 문자 인코딩이 모두 ICU를 부른다. swift-foundation-icu는 Apple이 고친 ICU 76.1이고, 자료가 C 소스로 들어 있어서 따로 만들 것이 없다. 지은 파일은 37 MB다.
- **빠진 파일은 Apple의 CF-1153.18(2015년)에 있다.** `CFMachPort.c`를 옮겨 왔다. `CFMessagePort`, `CFUserNotification`, `CFXMLParser`도 거기에 있다. `CFNotificationCenter`와 파일의 속성(`CFURLCopyResourcePropertyForKey` 등)은 어디에도 없어 새로 써야 한다.
- **원본의 결함 하나:** `CFStringGetMaximumSizeForEncoding`이 이름을 대지 않은 모든 인코딩에서 글자 하나를 한 바이트로 센다. 그래서 한글을 CP949나 EUC-KR로 바꾸면 아무것도 나오지 않았다. 패치로 고쳤고, 원본에 낼 글을 함께 두었다.
- **Libsystem의 결함과 빈 곳 셋을 찾아 고쳤다:** lld가 숨긴 `DISPATCH_QUEUE_CONCURRENT`(PR #13), 없던 `libsystem_coreservices`(PR #11, #12), `os/log.h`의 두 이름.
- **`kCFCoreFoundationVersionNumber`:** 26.5의 값은 공개된 소스에 없다. 옛 판의 값보다 큰 4400으로 두었고 [추정]이다.

라이선스 [파일을 읽은 결과]:

| 소스 | 라이선스 |
|---|---|
| swift-corelibs-foundation의 CoreFoundation | Apache-2.0 WITH Swift-exception. `uuid.c`와 `uuid.h`는 BSD다. 저작권 표시만 있고 허락하는 글이 없는 파일(`CFBundle_ResourceFork.c`, `CFURLComponents_URIParser.c`, `CFArray.h`와 유니코드 표 등)은 레포의 LICENSE를 따른다고 보았다 [추론] |
| swift-foundation-icu | 파일마다 Unicode의 조건을 가리키는데 그 글이 레포에 없다. 그래서 ICU 76.1의 LICENSE를 Foundation의 `licences/`에 두고 함께 배포한다 |
| CF | APSL-2.0 |

GPL이 붙은 파일은 셋 가운데 어디에도 없다. ICU의 LICENSE에는 ICU를 짓는 스크립트의 GPL 글이 있는데, 그 스크립트는 받지도 쓰지도 않으므로 그 부분을 뺐다.

## R11. CoreFoundation의 값을 Objective-C의 객체로도 쓰기 (2026-12-30)

질문: R10에서 비어 있던 매크로를 채우면, 값과 객체를 서로 바꿔 쓸 수 있는가.

방법: 매크로가 메시지를 보내게 하고, 클래스를 새로 썼다. 두 쪽에서 서로를 쓰는 프로그램(`tests/programs/objects.m`)을 ARC로 지어 두 프로세서에서 불렀다.

결과: 된다. 메서드를 두셋만 가진 클래스의 객체도 CoreFoundation의 함수가 받는다.

- **값인지 객체인지는 클래스로 안다.** 값은 만들 때 자료형마다 정해진 클래스를 가진다. 객체의 클래스가 그것이 아니면 함수는 메시지를 보낸다. 상수 문자열의 클래스 하나만 예외다.
- **보내는 메시지는 공개된 소스에 다 있다.** 부르는 자리의 인자에 이름이 적혀 있다. 빠져 있던 것은 `CFArrayGetValueAtIndex`와, 아무 값이나 받는 `CFRetain`, `CFRelease` 등이다. 옛 쓰레기 수집 때문에 주석이 된 것도 넷 있었다.
- **`NSString`을 CoreFoundation에 두었다.** 이미 지어진 앱은 이 이름을 Foundation에서 찾는다. Foundation이 CoreFoundation의 이름을 넘겨주면(re-export) 어느 쪽에서 찾아도 나온다. 그 앱으로 확인하지는 않았다 [추론].
- **블록도 객체다.** libclosure는 클래스의 자리만 비워 두고, CoreFoundation이 시작할 때 그 자리에 클래스를 만든다. 이것이 없으면 블록이 붙잡은 객체가 유지되지 않는다.
- **약한 참조:** 값이 사라질 때 libobjc에 알려야 한다(`objc_destructInstance`). 공개된 소스에는 그 자리가 없어 넣었다.
- **스레드마다의 자료가 pthread의 것을 덮어쓰고 있었다.** 공개된 소스는 macOS에서 그 열쇠를 처음 물은 뒤에 만든다. 첫 물음은 열쇠 0, 곧 스레드 자신으로 간다. CoreFoundation이 시작할 때 만들게 고쳤다. 값만 부르는 시험에서는 드러나지 않았고, 로캘로 문자열을 견줄 때 드러났다.
- **바뀌는 것과 바뀌지 않는 것은 클래스가 달라야 한다.** CoreFoundation이 만든 배열은 어느 쪽이든 클래스가 하나다. 앱은 `isKindOfClass:[NSMutableArray class]`로 묻기도 하므로, `alloc`으로 만든 것에는 따로 클래스를 두었다.
- **시간대는 ICU의 자료에서 오지 않는다.** CoreFoundation은 `/var/db/timezone/zoneinfo`의 파일을 읽는다. 바탕 시스템에 그 파일이 있어야 시간대가 하나라도 나온다(G4.4).
- **libdispatch는 함수의 표를 클래스 바로 뒤에서 찾는다.** 그 자리는 소스가 아니라 링크할 때의 순서 목록(`libdispatch.order`)이 정한다. 목록 없이 링크하면 만들고 쓰는 것은 되고, 마지막 참조를 놓을 때 죽는다. 형식을 만드는 클래스를 시험하다 드러났다.
- **Apple의 컴파일러는 상수인 `@7`과 `@[ ]`를 프로그램에 그대로 적는다**(macOS 11부터). 그 클래스 다섯의 모양은 Apple의 LLVM 가지에 공개되어 있다고 알고 있으나, 여기서 다시 찾아보지는 않았다 [기억].
- **메서드가 없는 메시지는 어셈블리 몇 줄이면 담을 수 있다.** 인자를 가진 레지스터와 스택의 자리를 적어 두고, 메서드의 형식 글자로 어느 인자가 어디 있는지 센다. x86_64와 arm64는 작은 구조체와 실수를 두는 규칙이 다르다. 두 프로세서에서 정수, 실수, 구조체, 복소수, 128비트 정수까지 맞았다.
- **값을 지켜보면 그 객체의 클래스가 바뀐다.** CoreFoundation의 값은 클래스로 알아보므로 바꾸면 안 된다. 그래서 바꿀 메서드가 있는 객체만 바꾼다.
- **공개된 소스는 사용자의 설정을 `/Library/Preferences`에 썼다.** 사용자의 홈에 붙일 경로가 `/`로 시작해서, 모든 사용자가 같은 파일을 쓰게 된다. 앞의 `/`를 뺐다. 사용자가 고른 언어를 읽는 자리도 비어 있어서 묶음이 늘 영어로 나왔다. 채웠다.
- **언어를 고르는 ICU의 함수는 공개되어 있다.** swift-foundation-icu에 Apple이 더한 `ualoc` 함수가 있다. CoreFoundation은 `__HAS_APPLE_ICU__`를 켜야 그것을 부른다.
- **형식을 만드는 설정의 이름은 주소로 비교된다.** CoreFoundation의 `CFNumberFormatterSetProperty`는 이름의 글자가 아니라 상수의 주소를 본다. 파일에서 읽은 이름을 그대로 넣으면 조용히 무시되므로, 상수로 바꾸어 넣어야 한다.
- **공개된 소스는 사용자가 고른 지역과 형식도 읽지 않는다.** 지금 로캘을 정하는 자리가 `#if 0`이다. 언어, 지역, 24시간제, 한 주의 첫날, 측정 단위를 설정에서 읽게 고쳤다.
- **arm64에서 음수의 정수와 실수가 서로 다르다고 나왔다.** 공개된 소스는 실수를 128비트 정수로 바꿀 때 2의 64제곱에 모자라는 만큼을 셈하는데, `long double`이 `double`과 같은 arm64에서는 그 값이 반올림된다. 크기부터 바꾸고 부호를 나중에 붙이게 고쳤다.
- **보관 파일은 속성 목록이다.** `$objects`의 번호로 서로를 가리킨다. 흔한 클래스의 모양과 열쇠의 이름은 macOS의 것으로 알고 있는 대로 썼다. 조건식, 식, 약한 참조 표, 정규식의 결과, 형식을 만드는 클래스의 열쇠는 확실하지 않다. macOS에서 만든 파일과 견주지 않았다 [기억].
- **측정값을 어느 단위로 보일지는 추측이 섞여 있다.** 단위의 값은 swift-corelibs-foundation의 것이다. 쓰임새(길, 날씨)에 따라 단위를 고르는 규칙은 macOS와 견주지 않았다 [추론].
- **libxml2가 바깥 파일을 읽는 길은 프로그램에 하나뿐이다.** `NSXMLParser`가 허락하지 않은 파일을 막으려면 그 하나에 끼어들어야 한다. libxml2는 바깥 파일을 읽을 때 새 문맥을 만들고 처음에는 기본 함수를 넣어 두므로, 문맥의 함수로 누구의 것인지 알아볼 수 없다. 시험이 그 구멍을 찾았다. 지금은 일하는 중인 파서의 목록에서 찾는다.
- **Apple의 zlib은 1.2.12에 자기 어셈블리를 더한 것이다.** 더한 부분(`AddOn`)은 쓰지 않는다. 내보내는 이름은 Apple의 목록과 같다.
- **실행 고리의 모드는 주소로 비교된다.** CoreFoundation은 `kCFRunLoopCommonModes`를 글자가 아니라 주소로 알아본다. 그래서 `NSRunLoopCommonModes`와 `NSDefaultRunLoopMode`는 같은 상수의 다른 이름으로 내보낸다.
- **스레드의 번호가 0이면 잠금이 그것을 없는 것으로 본다.** 커널이 첫 스레드에도 0이 아닌 번호를 주어야 한다. 실행 고리의 포트 하나는 여러 묶음(port set)에 함께 들어간다. DSX의 커널도 둘을 지켜야 한다.
- **스트림을 다른 클래스로 넘기는 자리는 공개된 소스에 있지만 지어지지 않는다.** 그 자리를 켜는 매크로가 어디에도 없다. 프로그램이 만든 `NSInputStream`을 CoreFoundation의 함수에 넣으면 죽으므로 메시지를 보내게 고쳤다.
- **서로 이어진 두 스트림(`CFStreamCreateBoundPair`)은 공개된 소스에 없다.** 새로 썼다. 크기를 0으로 주면 4,096바이트로 했는데, macOS의 값은 확인하지 않았다 [추론].

## R12. 두 블록 런타임의 ABI 견주기 (2027-01-01)

질문: 라이선스가 분명한 swift-corelibs-libdispatch의 블록 런타임을 쓰면, libclosure로 지어진 이미 빌드된 앱에 무엇이 달라지는가(Q3, G2.5).

방법: libclosure-96(`3668b08`)과 swift-corelibs-libdispatch `swift-6.4.4-RELEASE`(`024805a`)의 `src/BlocksRuntime`를 읽고 견주었다. noescape 블록은 LLVM main(`fe40465`)의 `clang/lib/CodeGen/CGBlocks.cpp`에서 확인했다. 코드는 옮기지 않았다.

결과: 핵심 ABI는 같고, 차이는 기본으로 꺼진 기능과 포인터 서명에 있다.

- **같은 것:** `Block_layout`과 descriptor의 모양, flag 24번부터 31번까지의 값(libclosure `Block_private.h:240-247`, swift `Block_private.h:29-36`), 핵심 export와 `_Block_tryRetain`이 같다.
- **libclosure에만 있는 flag 셋:** inline layout(21번), 작은 descriptor(22번), noescape(23번)이다(libclosure `Block_private.h:231-239`). swift 쪽에는 21번부터 23번까지가 비어 있다(swift `Block_private.h:26-37`).
- **noescape 블록은 swift 쪽에서도 그대로 동작한다.** 캡처가 있는 블록이 밖으로 나가지 않으면 clang은 스택에 두면서도 isa를 `_NSConcreteGlobalBlock`으로 하고 `BLOCK_IS_NOESCAPE`와 `BLOCK_IS_GLOBAL`을 늘 같이 붙인다(`CGBlocks.cpp:576-577`, `800-821`). swift 쪽 `_Block_copy`는 global이면 같은 포인터를 돌려주고(swift `runtime.c:353-367`), `_Block_release`는 아무것도 하지 않는다(swift `runtime.c:510-515`). libclosure도 noescape를 따로 보지 않고 global로 처리한다(libclosure `runtime.cpp:873-880`, `1013-1014`).
- **작은 descriptor는 clang이 만들지 않는다.** `CGBlocks.cpp`에는 그 flag를 붙이는 자리가 없고 descriptor는 늘 큰 형태다(`CGBlocks.cpp:137-150`, `810-821`). libclosure에서도 켜는 매크로가 레포 안에 없어 기본은 꺼져 있다(libclosure `Block_private.h:233-236`). swift 쪽은 descriptor를 늘 큰 형태로 읽으므로(swift `runtime.c:290-306`), 작은 descriptor로 지어진 앱이 있으면 깨진다. 그런 앱이 있는지는 확인하지 않았다 [추론].
- **포인터 서명:** libclosure는 isa와 invoke, helper를 서명해 다루고 복사할 때 다시 서명한다(libclosure `Block_private.h:69`, `runtime.cpp:896-915`). swift 쪽에는 서명이 전혀 없다(swift `Block_private.h:42-60`). 서명된 포인터를 담은 앱(arm64e)을 swift 쪽 런타임에 올리면 어떻게 되는지는 확인하지 않았다.
- **swift 쪽에만 있는 이름:** `_Block_use_GC`, `_Block_use_GC5`, `_Block_copy_collectable`, `_Block_use_RR`가 있다(swift `Block_private.h:213-239`). 옛 쓰레기 수집용이라 이미 빌드된 앱이 부를 일은 없을 것으로 본다 [추론].
- **assign과 dispose:** libclosure는 GC 훅을 거치지 않고, swift 쪽은 GC가 켜졌을 때만 거친다(swift `runtime.c:357-364`, `516-524`). GC를 켜지 않으면 동작이 같다.

결론: swift 쪽 런타임을 쓰면 이미 빌드된 앱에 생기는 차이는, 작은 descriptor나 서명된 포인터를 담은 앱에서만 나타난다. clang이 만드는 보통의 블록(global, stack, malloc, noescape)은 같은 뜻으로 읽히고 같은 동작을 한다. Q3에는 swift 쪽을 쓰는 것으로 답할 수 있다. 단 arm64e 앱을 받을지는 따로 정해야 한다.

확인하지 않은 것: 작은 descriptor로 지어진 앱이 실제로 있는지, 서명된 포인터를 swift 쪽 런타임이 어떻게 다루는지.

**바꾸면서 더한 것 (2027-01-02, Q3의 결정 뒤):** Libsystem이 swift 쪽 런타임으로 `libsystem_blocks`를 짓는다. 더한 코드는 Clang의 문서(`PointerAuthentication.md`)와 소스(`CompilerInvocation.cpp`, `CGBlocks.cpp`, `ptrauth.h`, LLVM main `dea50c8`)를 보고 썼고, libclosure의 소스는 보지 않았다.

- **포인터 서명(arm64e).** Clang은 isa, invoke, 복사와 정리를 돕는 함수, `__block` 변수의 같은 함수를 저마다 놓인 자리로 서명한다. 옵션을 주면 descriptor도 서명한다. 그래서 바이트만 옮긴 복사본은 쓸 수 없다. 복사할 때 새 자리로 다시 서명하게 했다. 서명이 없는 arm64에서는 전과 같은 코드다.
- **작은 descriptor(22번).** 모양을 적은 공개 문서를 찾지 못해 읽는 법을 만들지 않았다. 모르고 읽으면 크기를 잘못 알아 나중에 다른 곳이 망가진다. 그런 블록을 복사하면 까닭을 말하고 멈추고, 답이 없어도 되는 물음에는 NULL을 준다.
- **inline layout(21번).** 같은 까닭으로 layout을 물으면 NULL을 준다.
- **noescape(23번).** 더할 것이 없다. 이름만 적었다.

**시험한 것:** 보통의 블록은 두 프로세서에서 시험한다(`blocks.c`). 서명은 런타임을 서명을 켠 채로 시험 안에 지어, QEMU가 흉내 내는 포인터 인증으로 돌렸다(`signed_blocks.c`). 다시 서명하는 줄을 빼면 이 시험이 멈추는 것도 확인했다. 처음 쓴 것에는 잘못이 있었다. 서명의 비트가 없으면 서명하지 않은 것으로 보았는데, 서명은 몇 비트뿐이라 백 곳에 한 곳쯤은 우연히 0이다. 그런 자리의 블록은 복사본의 descriptor가 서명을 잃었다. 옛 자리로 서명해 견주도록 고쳤고, 시험이 그런 자리를 직접 찾는다(2027-01-02). CoreFoundation과 Foundation의 시험도 두 프로세서에서 모두 통과한다.

**시험하지 못한 것:** arm64e로 지은 시스템(링커 lld가 arm64e를 다루지 못한다 [추론]), 컴파일러가 서명한 블록(여기 쓰는 clang 20은 만들지 않는다), 진짜 ARM 프로세서, 이미 빌드된 arm64e 앱. 그래서 arm64e 앱이 돈다고 말할 수는 없다.

## R13. Darling에서 얻을 수 있는 macOS의 모양 (2027-01-01)

질문: Darling은 최신 macOS처럼 그릴 수 있는가. 우리는 무엇을 새로 그려야 하는가.

방법: darling-cocotron `2fa4fb3`(2027-01-01)의 소스를 읽고, 우리 AppKit의 `excluded.txt`와 견주었다. 지어서 그려 보지 않았다.

결과: 컨트롤은 많이 그려져 있고, 메뉴와 창은 옛 모양이며, 유리는 없다.

- **macOS 27의 모양은 파일 하나다.** `AppKit/NSInterfacePart/NSRoundedGraphicsStyle.m`(1,081줄)이 `NSGraphicsStyle`을 이어받아 컨트롤을 다시 그린다. 설정 `DarlingControlLook`이 `rounded`일 때만 쓰이고, 기본은 10.14의 모양이다. 우리 fork의 `develop`(원본 `031a7ef`)에는 아직 없다.
- **그 파일의 수치는 잰 것과 짐작이 섞여 있다.** 머리말은 macOS 27.0.1과 27.3의 컨트롤 그림을 픽셀로 쟀다고 적는다. 재지 못한 곳에는 `GUESS`라고 적었고, 그 낱말이 21번 나온다.
- **다시 그리지 않은 것은 10.14의 모양으로 나온다.** 메뉴와 메뉴 막대, 스크롤 막대, 분할선이 그렇다.
- **창의 틀도 10.14다.** `NSThemeFrame.m`의 제목 표시줄은 높이가 22이고, 주석은 macOS 26에서 32라고 적는다. 27의 값은 적혀 있지 않다.
- **유리는 그리지 않는다.** `NSGlassEffectView.m`의 주석이 그렇게 말한다. `NSVisualEffectView.m`은 창의 배경색 하나로 칠한다.
- **라이선스:** `NSRoundedGraphicsStyle.m`에는 저작권 줄만 있고 허락하는 글이 없다. GPL 표시도 없으므로 레포의 `LICENSE`(MIT)를 따르는 것으로 본다. `NSAppearance.m`, `NSVisualEffectView.m`, `NSMenuItemCell.m`, `NSWindowTabGroup.m`, `NSCatalogColor.m`, `NSDynamicNamedColor.m`, `CGStyle.m`, `CABackdropLayer.m`, `CAFilter.m`, `CALayerRender.m`은 GPL-3.0이다.
- **기호 그림:** 원본은 SF Symbols의 이름에 Adwaita와 Tabler의 아이콘을 잇는다(`AppKit/SystemSymbols/`). Tabler는 MIT이고, Adwaita는 LGPL-3.0과 CC-BY-SA-3.0 가운데 하나를 고르게 한다. 우리 fork에도 들어 있으므로 배포하기 전에 C4와 맞는지 정해야 한다.

창 뒤가 비치는 효과는 GalapagOS만으로 만들 수 없다 [추론]. 창 하나가 호스트의 창 하나이므로(INTENT D4) 뒤에 무엇이 있는지는 호스트만 안다.

확인하지 않은 것: 눌리거나 바뀔 때의 애니메이션이 macOS 27과 같은지, iOS의 모양.

결정: INTENT D14, ARCHITECTURE §8.

## R14. libxpc의 연결을 어떻게 쓰는가 (2027-01-01)

**물음:** 연결을 어떤 메시지로 만들고, 무엇까지 커널 없이 시험할 수 있는가.

**방법:** 공개된 API의 설명을 따라 launchd 레포의 `libxpc/connection.c`와 `messages.c`를 새로 썼다. Libsystem의 시험대가 메시지에 담긴 권한, 사라진 포트의 알림, libdispatch가 지켜보는 포트를 흉내 내게 하고, 한 프로그램 안에서 두 끝과 launchd의 자리를 모두 맡아 돌렸다.

**결과:**

- **메시지의 모양은 우리 것이다.** Apple의 libxpc가 쓰는 바이트와 번호는 공개되지 않았고 맞추지 않았다. 프로그램은 libxpc의 함수로만 메시지를 다루므로 시스템 안에서는 드러나지 않는다 [추론]. macOS의 libxpc와 직접 말할 일은 없다.
- **인사 하나로 이어진다.** 거는 쪽이 새 포트의 받는 권한과 자기 포트의 보내는 권한을 서비스에 보낸다. 그 뒤로 둘은 서로의 포트로만 말한다. 한쪽이 끝나면 포트가 사라지고, 커널이 다른 쪽에 알린다. 따로 살아 있는지 묻지 않아도 된다.
- **답은 한 번만 보낼 수 있는 권한으로 받는다.** 받은 쪽이 답하지 않고 메시지를 놓으면 커널이 알려 주므로, 기다리는 쪽이 끝없이 기다리지 않는다.
- **커널의 알림은 보낸 이로 가린다.** 누구나 알림의 번호를 단 메시지를 보낼 수 있다. 커널이 붙이는 꼬리표의 프로세스 번호가 0인 것만 알림으로 받는다. DSX의 커널도 꼬리표에 보낸 이를 맞게 적어야 한다.
- **이름은 launchd에 묻는다.** 물음은 `bootstrap_port`로 보내는 딕셔너리다(`ask`는 `look up`이나 `check in`, `name`은 이름). 답에는 `port`나 `error`가 있다. launchd(G4.3)가 이 물음에 답하면 된다.
- **이름이 있는 서비스는 끝나도 다시 이어진다.** 끝나면 `XPC_ERROR_CONNECTION_INTERRUPTED`를 받고, 다음 메시지가 이름을 다시 묻는다. 이름이 없는 연결은 `XPC_ERROR_CONNECTION_INVALID`로 끝난다.

확인하지 않은 것: 두 프로세스 사이(T4), 메시지의 우선순위를 넘기는 것, 답이 없을 때 macOS가 주는 오류가 경우마다 같은지. `xpc_session`과 `xpc_activity`의 함수는 쓰지 않았다.

## R15. launchd를 옛 판에서 시작할 것인가 (2027-01-01)

**물음:** Apple이 마지막으로 공개한 launchd를 고쳐 쓸 것인가, 새로 쓸 것인가.

**방법:** 제미나이 에이전트가 `launchd-842.92.1`(`49a9c79`)의 소스와 `launchd.plist(5)`를 견주었다. 그 글을 보고 Claude가 정했다. 소스를 지어 보지는 않았다.

**결과: 새로 쓴다.**

- 소스의 라이선스는 대부분 Apache-2.0이고, 적혀 있지 않은 파일이 여섯이나 일곱 개 있다. 라이선스가 막는 것은 아니다.
- C와 정의 파일이 모두 27,508줄이고 `core.c` 하나가 11,984줄이다. 공개되지 않은 헤더(`xpc/launchd.h`, `responsibility.h` 등)와 지금 macOS에 없는 것(`SystemStarter`)에 많이 기댄다.
- 설명서의 열쇠 가운데 여섯 개는 옛 판에 없다(`BundleProgram`, `EnablePressuredExit` 등).
- 새로 쓴 것은 규칙, 포트, 프로세스를 나누었다. 앞의 둘은 커널 없이 시험할 수 있고 시험했다.

**쓰면서 정한 것:**

- **이름의 포트는 launchd가 먼저 갖는다.** 서비스가 없을 때 온 메시지는 거기서 기다리고, 서비스가 켜져 이름을 찾아가면(`check in`) 받는 권한이 통째로 넘어간다. 서비스가 끝나면 커널이 읽지 않은 메시지와 함께 돌려준다(`MACH_NOTIFY_PORT_DESTROYED`). DSX의 커널에 이 알림이 있어야 한다.
- **설명에 없는 이름도 프로그램이 가질 수 있다.** 먼저 가진 프로그램이 끝날 때까지다. 낮은 계층의 옛 API가 그렇게 쓴다 [추론].
- **영역은 하나다.** 사용자가 한 사람이므로 시스템의 것과 사용자의 것을 나누지 않는다. `launchctl`은 영역의 이름을 받고 무시한다.
- **다른 사람이 쓸 수 있는 설명 파일은 읽지 않는다.** 그 파일을 쓸 수 있으면 launchd의 권한으로 무엇이든 켤 수 있기 때문이다.

확인하지 않은 것: 진짜 프로세스(T4), macOS의 launchd와 경우마다 같은지.

## R16. notifyd를 그대로 쓸 수 있는가 (2027-01-02)

**물음:** Apple이 공개한 Libnotify와 `notifyd`를 launchd와 libxpc가 우리 것인 시스템에서 쓸 수 있는가.

**방법:** 고정한 Libnotify를 Libsystem에서 지어, 시험대의 한 프로그램 안에서 launchd, `notifyd`, 쓰는 쪽을 함께 돌렸다.

**결과: 쓸 수 있다.** 고친 것은 쓰지 않는 헤더를 부르는 한 줄뿐이다.

- **길은 셋이다.** 블록으로 받는 것은 libxpc를 거치지 않고 MIG 메시지로 온다. 서버는 libdispatch의 채널(`dispatch_mach`)로 듣는다. 물어보는 것(`notify_check`)은 공유 메모리를 읽는다.
- **libxpc에서 더 필요한 것은 이름뿐이다.** 알림을 받고 켜지는 서비스(`LaunchEvents`)를 위한 함수는 "아무도 부탁하지 않았다"고 답하고, 권한 표시(entitlement)는 없다고 답한다.
- **같은 이름을 여러 번 등록하면 쓰는 쪽에서 하나로 합친다.** 그래서 멈춰 둔(`notify_suspend`) 등록은 서버가 아니라 쓰는 쪽에서 알림을 미룬다.
- **시험을 수백 번 돌리자 드문 오류 둘이 나왔다.** 하나는 libxpc가 끝나는 연결을 놓친 것이었고(약 400번에 한 번), 하나는 시험대가 `dispatch_sync`로 다른 스레드가 가진 대기열에 일꾼을 붙인 것이었다(약 300번에 한 번). 둘 다 고쳤고 2,600번 돌려 나오지 않았다.

확인하지 않은 것: 두 프로세스 사이(T4), 파일 지켜보기, `notify.conf`의 접근 규칙, `LaunchEvents`.

## R17. 설정과 붙여넣기 서비스가 지킬 것 (2027-01-02)

**물음:** Apple이 공개하지 않은 `cfprefsd`와 `pboard`를 새로 쓸 때 무엇을 서비스가 하고 무엇을 앱 쪽이 하는가.

**방법:** 공개된 API(CFPreferences, `NSUserDefaults`, `NSPasteboard`)의 설명에서 거꾸로 정하고, 시험대의 한 프로그램 안에서 launchd, 서비스, 쓰는 쪽을 함께 돌렸다. macOS의 파일과 메시지는 보지 않았다.

**설정(`cfprefsd`):**

- **앱은 읽은 것을 갖고 있는다.** 서비스가 파일을 쓸 때마다 알림을 보내고, 앱은 값을 읽기 전에 공유 메모리의 그 알림만 본다. 그래서 읽을 때마다 메시지가 오가지 않고, 다른 앱이 바꾼 값도 묻지 않고 보인다.
- **바꾼 것은 앱이 바로 보고, 서비스에는 모아서 보낸다.** 기다려야 하는 것은 `synchronize`뿐이다.
- **서비스는 물어본 사용자의 권한으로 파일을 연다.** root로 돌면서 아무 파일이나 읽어 주지 않게 하려는 것이다.
- **서비스가 없으면 CoreFoundation이 전처럼 파일을 직접 쓴다.** launchd가 켜지기 전의 프로그램도 설정을 읽어야 하기 때문이다.

**붙여넣기(`pboard`):**

- **비울 때마다 번호가 하나 오르고, 비운 프로그램만 그 번호에 더할 수 있다.** 나머지는 지난 번호라는 오류를 받는다.
- **번호는 시각에서 시작한다.** 서비스가 죽었다 켜져도 전의 번호와 겹치지 않아, 번호를 기억한 앱이 바뀐 것을 안다.
- **약속한 자료는 누가 읽을 때 만든다.** 여럿이 한꺼번에 읽어도 한 번만 묻는다. 약속한 프로그램이 끝나거나 다른 것을 복사하면 기다리던 쪽이 바로 안다. 답이 없으면 60초 뒤에 그만둔다.
- **자기가 약속한 것을 자기가 읽으면 그 스레드에서 바로 만든다.** AppKit은 약속을 주 스레드에서 지키므로, 서비스를 거치면 주 스레드가 자신을 기다리게 된다.
- **자료는 디스크에 쓰지 않고, 사용자마다 따로다.**

확인하지 않은 것: 두 프로세스 사이와 사용자가 다른 경우(T4), macOS가 붙여넣기를 사용자에게 물어보는 것, 호스트의 클립보드, macOS와 시간이 같은지.

## R18. 기록을 어디서 글로 만들고 어디에 적을 것인가 (2027-01-02)

**물음:** `os_log(3)`의 메시지는 형식과 값을 담은 바이트로 나온다. 누가 그것을 글로 만들고, 무엇으로 남기는가.

**방법:** 바이트의 모양은 공개된 clang의 소스(`clang/AST/OSLog.h`)에 있다. 우리 컴파일러가 만든 바이트를 시험대에서 읽어 확인했다. macOS의 기록 파일과 메시지는 보지 않았다.

**결과:**

- **앱이 글로 만들어 보낸다.** macOS는 형식의 자리와 값만 남기고 볼 때 글로 만든다. 그러려면 모든 프로그램의 형식 문자열을 따로 모아 두어야 한다. 여기서는 모으는 쪽을 단순하게 하고, 남기지 않을 메시지(info, debug)는 아예 만들지 않아 값을 아낀다.
- **사적인 값은 앱을 떠나지 않는다.** 형식이 공개라고 하지 않은 문자열과 객체는 `<private>`로 적힌다.
- **메시지는 기다리지 않고 커널에 바로 넘긴다.** 죽기 직전의 말이 남게 하려는 것이다. 자리가 없으면 버리고, 몇 개를 버렸는지 다음 메시지가 말한다.
- **남기는 것은 한 줄에 하나인 글 파일이다.** 8MB마다 새 파일로 넘어가고 다섯 개를 둔다. 화면을 어지럽히거나 다른 메시지처럼 보일 글자는 번호로 적는다.
- **`syslog(3)`는 Libc의 것을 그대로 쓰고 소켓 자리만 바꿨다.** 그래서 이름과 우선순위를 다루는 것이 원본과 같다.

확인하지 않은 것: 두 프로세스 사이(T4), 디스크가 찼을 때, Apple의 SDK로 지은 앱의 메시지. 활동(`os_activity`)은 번호만 있고 기록에 적히지 않는다. 시간을 재는 표지(`os_signpost`)는 아무도 받지 않는다.

## R19. Onyx2D로 CoreGraphics를 그릴 때 드러난 것 (2027-01-02)

**물음:** AppKit의 fork에 있는 Onyx2D와 CoreGraphics를 X11과 글꼴 없이, 우리 Foundation 위에서 그대로 쓸 수 있는가.

**방법:** ColorSync, Onyx2D, CoreGraphics를 두 프로세서용 Mach-O로 지었다. 원본의 시험 프로그램 가운데 지어지는 144개를 시험대에서 돌리고, 색마다 값을 정해 둔 우리 그림과 견주었다.

**결과:**

- **된다.** 원본의 시험은 x86_64에서 130개, arm64에서 128개가 통과했다(둘은 번역기 위에서 너무 느렸을 뿐이다). 나머지 14개는 글꼴, CommonCrypto, 다른 프로세스, 창처럼 아직 없는 것을 쓰거나 시간을 잰다.
- **Onyx2D에서 빠진 것은 넷이었고 새로 썼다.** 색 공간 사이의 변환, ICC 프로파일 읽기, 그림 파일의 부가 정보, 원뿔 모양 그러데이션이다. ICC는 공개된 규격의 행렬과 곡선, 표를 쓴다.
- **겹치는 층은 밑그림의 꼴을 따르면 안 된다.** 회색 그림 위에 층을 만들면 회색 층에는 투명도를 둘 자리가 없어 죽었다. 층은 언제나 투명도가 있는 RGB로 만들고 겹칠 때 바꾼다.
- **색 프로파일은 앱이 파일을 열지 않고 얻는다.** 이름이 있는 색 공간의 프로파일은 그때그때 만든다. Apple의 프로파일 파일은 쓰지 않는다.
- **그림 파일을 읽는 라이브러리는 이름이 겹치지 않게 Onyx2D 안에 둔다.** 앱이 자기 libpng를 갖고 오는 일이 흔하다.

확인하지 않은 것: macOS가 그린 그림과 한 점씩 같은지(Apple의 것은 여기서 돌리지 않는다), 속도. libjpeg-turbo의 빠른 길(SIMD)은 아직 켜지 않았다.

## R21. OpenGL(Q9) (2027-01-03)

**물음:** `OpenGalapagOS/AppKit`의 원본이 OpenGL을 어디에서 쓰는지, Metal이나 Vulkan 위에 OpenGL을 올리는 공개 구현(Mesa/Zink, ANGLE, MGL 등)의 장단점과 라이선스는 어떠한지, 그리고 어느 레포가 OpenGL 층을 맡으면 좋은가.

**방법:** `OpenGalapagOS/AppKit`(`87fd949`)을 읽기 전용으로 얕게 받아 `OpenGL`/`NSOpenGL`/`CGL` 참조를 훑고, 공개 프로젝트의 공식 문서와 저장소 라이선스를 확인했다.

**AppKit 원본의 OpenGL 사용 자리 (`OpenGalapagOS/AppKit` 커밋 `87fd949`):**

- **빌드 의존성:** `AppKit/CMakeLists.txt`(23, 50, 1053, 1204, 1268, 1308, 1352, 1396행)에서 `find_package(OpenGL REQUIRED)`와 `OpenGL` 라이브러리 링크를 요구한다. 주석상 호스트 `libGL`을 직접 링크하지 않고 GLVND 선호를 지정한다.
- **AppKit 본체:**
  - `AppKit/NSOpenGL/NSOpenGLContext.m`: `CGLCreateContext`, `CGLRetainContext`, `CGLReleaseContext`, `CGLDestroyWindow`, `CGLGetParameter`, `CGLSetParameter`, `CGLGetCurrentContext`, `CGLSetCurrentContext`, `CGLContextMakeCurrentAndAttachToWindow`, `CGLGetWindowForContext`, `CGLSetDrawableRefreshRate`, `CGLFlushDrawable` 호출.
  - `AppKit/NSOpenGL/NSOpenGLPixelFormat.m`: `CGLChoosePixelFormat`, `CGLReleasePixelFormat`, `CGLDescribePixelFormat` 호출.
  - `AppKit/NSOpenGL/NSOpenGLView.m`: `CGLLockContext`, `CGLGetCurrentContext`, `CGLUnlockContext` 호출.
  - `AppKit/NSOpenGL/NSOpenGLPixelBuffer.m`, `NSOpenGLOptions.m`, `NSOpenGLDrawable.m`, `NSOpenGLLayer.m`(CMakeLists.txt 515행에 등록).
  - `AppKit/NSApplication.m`(74~75, 2956, 2964, 2967행): 비공개 CGL 심볼 `_CGLBeginUnpacedFlushes`, `_CGLEndUnpacedFlushes` 선언 및 호출.
- **CoreGraphics / QuartzCore / 백엔드:**
  - `CoreGraphics/CGLPixelSurface.m`, `CGSubWindow.m`, `CGWindow.m`.
  - `QuartzCore/CARenderer.m`, `CAWindowOpenGLContext.m`, `CALayerContext.m`, `CALayerDrawnMask.m`, `CAMetalDrawableGLProbe.h`, `CAMetalZeroCopy.h`.
  - `AppKit/X11.backend/`(`X11Display.m`, `X11SubWindow.m`, `X11Window.{h,m}`), `AppKit/Wayland.backend/`(`WaylandDisplay.m`, `WaylandSubWindow.m`, `WaylandWindow.m` 및 `tests/` 아래 EGL/GL 테스트들).

**Metal / Vulkan 위 OpenGL 구현 후보:**

| 후보 | 라이선스 | 기반 / 지원 API | 특징 및 한계 |
| --- | --- | --- | --- |
| Mesa + Zink | 대부분 `MIT` (파일별 상이) | Vulkan 위 데스크톱 OpenGL 최대 4.6 (2026-12 기준 `Mesa 26.3.3`) | Vulkan이 있는 환경에서 가장 완전한 데스크톱 OpenGL. macOS/MoltenVK 위에서는 실험적이며 기능 제한. |
| ANGLE | `BSD-3-Clause` | OpenGL ES 2.0/3.0/3.1 (Vulkan/Metal/D3D 백엔드) | ES/WebGL 중심이라 데스크톱 OpenGL(legacy 포함)을 직접 요구하는 macOS 앱 및 CGL 계층에는 범위가 부족. |
| openglonmetal/MGL | `Apache-2.0` | Metal 위 OpenGL 4.6 / ES 3.x (SPIR-V 변환) | 라이선스가 본 프로젝트와 같으나 기능 시험 위주(conformance 미목표), 지오메트리 셰이더 등 Metal에 없는 기능 미완. |
| metalsharp/WineMetalGL | `LGPL-3.0-or-later` (`2.1.0` 이하는 MIT) | Metal 위 OpenGL 1.0~4.6 / GLES 2.0~3.2 | GL-CTS 적합성 목표이나 `LGPL-3.0`이라 Apache-2.0 본체 직접 내장 시 주의 필요. |

**1차 자료:**

- `OpenGalapagOS/AppKit` (커밋 `87fd949`, 읽기 전용 확인): https://github.com/OpenGalapagOS/AppKit
- Mesa 공식 홈(`26.3.3`), 라이선스 및 Zink 문서: https://mesa3d.org/ , https://docs.mesa3d.org/license.html , https://docs.mesa3d.org/drivers/zink.html
- Google ANGLE 저장소: https://github.com/google/angle
- openglonmetal/MGL 저장소: https://github.com/openglonmetal/MGL
- metalsharp/WineMetalGL 저장소: https://github.com/metalsharp/WineMetalGL

확인하지 않은 것: 실제 배포된 macOS 앱들이 OpenGL/CGL 중 몇 %나 legacy(2.1 compatibility) 대 core profile(3.2~4.1)을 부르는지, `AppKit`의 `_CGLBeginUnpacedFlushes` 실제 구현 위치, `GalapagOS` 안에서 `OpenGL.framework` 전담 레포를 따로 둘지 기존 `QuartzCore`/`CoreGraphics` 주변에 둘지에 대한 의존성 그래프 검증.

**그래서 이렇게 하자:** OpenGL/CGL API(`OpenGL.framework`)는 AppKit과 CoreGraphics/QuartzCore가 공통으로 의존하므로 별도 `OpenGL` 계층으로 분리해 두는 편이 낫다. 백엔드는 Vulkan이 기본인 환경에서는 **Mesa/Zink(`MIT`)**를 우선 쓰고, Metal 직접 경로가 필요할 때는 라이선스가 맞는 **MGL(`Apache-2.0`)**의 아이디어를 참고하거나 보완하자(`ANGLE`은 ES 전용, `WineMetalGL`은 `LGPL-3.0` 제약).
