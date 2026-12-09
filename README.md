# HART: Apple II 클론 보드 리버스 엔지니어링

S/N 506267 Apple II 호환 메인보드의 사진, 부품 분석, 회로도를 정리한 저장소입니다.
이 보드는 6502 메인 CPU에 **Z80 서브시스템**과 **두 번째 6502**가 함께 실장된 형태로, 일반 Apple II와 구성이 다릅니다.

<p align="center"><a href="photos/ad/20261113_063659_HART-magazine-ad_Zungwon.jpg"><img src="photos/ad/20261113_063659_HART-magazine-ad_Zungwon.jpg" height="420" alt="HART 당시 잡지 광고 (주식회사 정원컴퓨터)"></a> <a href="photos/ad/20211008_075758_HART-and-Royal-V64cp_catalog-ad.jpg"><img src="photos/ad/20211008_075758_HART-and-Royal-V64cp_catalog-ad.jpg" height="420" alt="판매 광고: 정원 HART (왼쪽)와 로얄 V-64cp"></a> <a href="photos/ad/hart2-640_comart2_HART-magazine-ad_v2.jpg"><img src="photos/ad/hart2-640_comart2_HART-magazine-ad_v2.jpg" height="420" alt="HART 잡지 광고 (사양 표가 있는 판)"></a></p>

당시 광고. 왼쪽은 잡지 광고 (주식회사 정원컴퓨터, 서울 강남구 신사동): 한글 40×24 표시 롬 내장, Dual CPU(CP/M·APPLE), 원터치로 전환되는 Auto Videx, 캐패시티브 키보드, 624KDB 대용량 디스크 드라이브 접속. 오른쪽은 판매 광고로 **왼쪽 기기가 "Apple 기종 정원 HART"** 입니다 (오른쪽 기기는 다른 회사 제품 로얄 V-64cp). 표준시스템(본체·12" 그린 모니터·5¼" 드라이브) 765,000원, 특별할인 624,000원. 세 번째는 같은 잡지 광고의 다른 판으로 사양이 더 자세합니다: RAM 64KB, ROM 16KB, 한글 40×24·영문 80×24, Video Term 내장, RGB 모니터 I/F, FDD I/F 내장, 95키 얇은 키보드(숫자 키패드, 한영 전환 키, 40/80 컬럼 전환 키, 12개 키 60가지 기능, 4방향 커서), 624KB 대용량 디스크 드라이브.

| 앞면 (부품면) | 뒷면 (납땜면) |
| --- | --- |
| <a href="photos/overview/front/202813_front-flat_layout-ref.jpg"><img src="photos/overview/front/202813_front-flat_layout-ref.jpg" width="400" alt="HART 보드 앞면"></a> | <a href="photos/overview/back/203240_back-flat_registration-ref.jpg"><img src="photos/overview/back/203240_back-flat_registration-ref.jpg" width="400" alt="HART 보드 뒷면"></a> |

사진을 누르면 원본 크기로 볼 수 있습니다. 뒷면은 앞면과 좌우가 뒤집혀 있습니다 (보드를 옆으로 뒤집은 방향). 다른 사진은 [`photos/README.md`](photos/README.md)에 정리되어 있습니다.

<p align="center"><a href="photos/screen/20261118_200334_boot-logo_green-monitor.jpg"><img src="photos/screen/20261118_200334_boot-logo_green-monitor.jpg" width="600" alt="그린 모니터에 뜬 HART 부팅 화면"></a></p>

부팅 화면 (2026-11-18, 그린 모니터). "ZW" 글자로 그린 "HART" 로고와 "Zung Won Co.,Ltd. 542-3675 SEOUL KOREA"가 한 장으로 또렷하게 나옵니다. 화면 바탕 전체에 초록 세로 줄무늬가 보이는데, 모니터 밝기 때문인지 영상 신호 문제인지는 아직 확인하지 않았습니다.

## 현재 상태

| 항목 | 상태 |
| --- | --- |
| 부품 식별 (IC 85개, 커넥터·트랜지스터 등 17개) | 완료. 일부 지워진 표기는 추정 |
| 기능 블록 회로도 | 완료 (Apple II 표준 설계 기반 추정 포함) |
| 부품 배치도 | 완료 |
| 앞면 확대 사진 | 27장 (기존 18장 + 2026-11-07 추가 9장, 추가분은 앞면 기준 사진에 위치 맞춤) |
| 뒷면 확대 사진 | 14장, 13장은 뒷면 기준 사진에 정합 완료 |
| 앞면·뒷면 정합 | 완료 (2026-11-07). 비아 205개 기준 평균 오차 약 2px → [`analysis/back_on_front.jpg`](analysis/back_on_front.jpg) |
| 핀 단위 결선 (넷리스트) | 진행 중 (2026-11-29 기준 약 1,480핀 중 400핀). HART 고유 회로(U64·U68 공유·창·비디오 래치)는 약 절반, Apple II 표준 부분(Z80·디스크·DRAM·게임 I/O)은 거의 안 잼. `data/netlist.csv`, 남은 회로 예측도 [`docs/19-predicted-circuit.md`](docs/19-predicted-circuit.md) |
| ROM / PROM 덤프 | **11개 모두 덤프 및 분석 완료 (2026-11-23)**: 2764 4개(U45 $C000–$DFFF Videx·Disk II·BASIC, U46 $E000–$FFFF BASIC·Monitor, U65 U64 보조 CPU 펌웨어·기능키 바, U70 문자 발생기 ROM), 82S129 6개(U17·U18 Disk II 16-섹터 시퀀서 P6 4비트 분할 짝 확정, U50·U51·U36·U38 주소 디코드. **U36은 처음 덤프가 맞음: 2026-11-26 "덤퍼 점퍼 교차" 보정은 U50 단락 중 측정 탓의 오해라 2026-11-28 철회(핀 7 = 버퍼 A12, 핀 3 = U49 4Q 측정)**, U38은 확인용 1회 재덤프 예정), 82S123 1개(U5 SoftCard 호환 Z80→6502 주소 변환표). 내장 FDD는 슬롯 6 동작 확정. 에뮬레이터 제작용 핵심 롬 일체 확보 완료. 목록·분석: [`docs/11-rom-dump-list.md`](docs/11-rom-dump-list.md) |
| Z80 (CP/M) 서브시스템 | U2(Z80A) 실장 및 U5 주소 변환표(SoftCard 호환) 덤프 확인. **실기에서 CP/M 디스크 구동은 미확인** (기존 11-06 확인 기록 정정; 하단 CP/M 기능키 줄은 U64/U65 동작). 에뮬레이터에서는 Microsoft SoftCard CP/M 2.20B가 HART 80컬럼으로 부팅됨(2026-11-27). CP/M에서는 한글 불가(고해상도 화면이 CP/M 프로그램 영역과 겹침). U50 교체 후 실기 확인 필요 |
| 키보드 (ZPC-40) | **정상 동작 확인 (2026-11-08)**. 키 입력 됨, Ctrl+RESET에 "삑". 케이블 결선 전부 확인. 일부 키는 스위치 접점 불량 → 아래 "키보드" |
| 수리 (화면 안 나옴) | **화면 복구 (2026-11-07)**. 원인: 소켓 접촉 불량. 기록: [`docs/08-repair-log.md`](docs/08-repair-log.md) |
| 수리 (가끔 안 켜짐) | **해결 (2026-11-17)**. 원인: 14MHz 발진 회로의 **트리머 콘덴서 불량** → 2다리 **50pF 세라믹 트리머로 교체** |
| 남은 문제 | 오래 켜면 화면 지글거림, 키보드 일부 키 접점 → 아래 "알려진 문제". **U50(슬롯 A12 ↔ GND 단락)은 2026-12-05 ATF16V8B + 어댑터로 교체**: 부팅·Ctrl+RESET → BASIC·Vdx 화면 전환·`PR#3` 80컬럼 동작, 사각 격자도 안 나옴 ([docs/18](docs/18-u50-replacement.md)) |
| 에뮬레이터 개발 | **STM32F769I-DISCO(`TARGET=HART`)에서 동작 (2026-11-28)**: U64가 U65를 실제로 실행(로고·키보드·기능키 줄), U68 공유 화면, 80컬럼(PR#3), 한글 40×24(PR#7), SoftCard CP/M. 2026-11-28~29 실측 반영: 창 래치 `$C000–$C00F`(U12), U64 래치 디코드(U77), 문자 롬 뱅크·깜박임(U73·U83, 보드에서 확인). 롬을 돌려 알아낸 것은 [`docs/13-u64-interface.md`](docs/13-u64-interface.md) 3.4–3.8절, 실측으로 확인할 것은 [`docs/14-measure-todo.md`](docs/14-measure-todo.md) E절. **남은 차이: 화면 전환 조건, 롬 창 모순(E11), U64 클럭** |
| 실기 사용법 | 켜기·RESET·키·Disp 기능키 4묶음·80컬럼·한글·CP/M: [`docs/17-operating-guide.md`](docs/17-operating-guide.md) (롬 실행으로 알아낸 것, 실기 미확인 표시 포함) |

> **전원**: SMPS 단자·선 색·재는 곳은 [`analysis/power_reference.jpg`](analysis/power_reference.jpg) (보드 J1 핀별 전압·FDD 단자 핀 번호 포함). 이 기계는 **빨강 = +12V, 주황 = +5V** (일반 관례와 다름).

> **다시 고장 나면 먼저 [`docs/09-verified-baseline.md`](docs/09-verified-baseline.md)** 를 보세요. 수리 이력, 정상 동작 때 측정값(전원·클럭·키보드), 확인된 배선, 측정 실수 사례, 점검 순서를 모아 두었습니다.

## 알려진 문제와 점검 방법

**남은 문제 4가지 (2026-11-27 기준, 미해결)** — 이미 한 측정·결론은 [`docs/09-verified-baseline.md`](docs/09-verified-baseline.md) 6절 "진행 중인 문제"에 있으니 **같은 측정을 반복하지 말 것**.

| # | 문제 | 지금까지 결론 (확인) | 다음에 할 일 |
| --- | --- | --- | --- |
| ~~1~~ | ~~**가끔 안 켜짐**~~ → **해결 (2026-11-17)** | 안 켜질 때 CPU 클럭·7M(슬롯 36)이 모두 없음 = 14MHz 발진 멈춤. 전원·리셋·U72 칩·발진 저항 배제. 트리머를 건드리자 바로 켜짐 (11-09). **기존 트리머를 떼고 2다리 50pF 세라믹 트리머로 교체 → 해결 (사용자, 2026-11-17)** | 없음. 컬러 모니터에서 색이 이상하면 새 트리머를 조금씩 돌려 조정 |
| 2 | **화면 지글거림**: 오래 켜 두면 생길 때가 있음. FDD 없이도 생김 | 원인 미확인 | 지글거릴 때 슬롯 +5V DC·AC, 영상 케이블, 뜨거운 칩, 칩 두드리기 → [`analysis/jitter_check_points.jpg`](analysis/jitter_check_points.jpg) |
| 3 | **키보드 일부 키 안 눌림** | 회로·케이블 정상, 키 스위치 접점 문제 | 키보드 청소 (아래 주의) |
| 4 | **천천히 켜면 사각 격자** (2026-11-22) — **2026-12-05 U50 교체(GAL) 뒤로 안 나옴** ([docs/08](docs/08-repair-log.md)): 전원 스위치를 천천히 켜면 사각 격자에서 멈춤, 빨리 켜면 HART 로고 정상 | 칩 문제 아님(켜는 속도에 따라 달라짐). 후보: **본체 전원 스위치 접점 튐**(이미 불량 기록 있음), 켤 때 **리셋 지연 부족**(LM339 U3 → U30 핀 40) | 당장: 모니터를 먼저 켜 두고 본체 스위치를 한 번에 켬. 격자면 끄고 다시 켬 (11-25: 격자에서 Ctrl+RESET·손 리셋 모두 효과 없음, 클럭·RES는 정상, 켤 때 리셋을 잡아 둬도 같음 → 리셋 시간 부족 아님. 빈 화면 때는 U64 클럭 0Hz). 다음: U64 클럭 경로(76-9 ← U74·U75) 추적, 빈 화면 때 어느 신호가 멈추는지 측정 → [`docs/09-verified-baseline.md`](docs/09-verified-baseline.md) 6-4절 |
| 5 | **슬롯 14번(A12) ↔ GND 단락** (2026-11-26 발견, **11-27 원인 확정: U50 칩 내부 단락**) | **U50(82S129 PROM "1") 칩 안에서 핀 6(A12 입력) ↔ 핀 8(GND) 0.5Ω** (칩 단독 측정). 칩을 하나씩 빼며 추적: CPU 3개·U33·U5 등 11개를 빼도 단락 → 디코드·버스 칩 17개를 더 빼니 풀림 → 다시 꽂다가 U50에서 재현. 기판 패턴·슬롯은 정상. 영향: U50은 A12를 늘 0으로 봐서 `$Dxxx`도 `$Cxxx`처럼 디코드될 수 있음(추정), U33 A12 출력은 A12 = 1마다 GND와 충돌. (U50을 뺀 뒤 재측정 2026-11-28: 단락은 U50 하나뿐, 50-6·33-9·5-4는 버퍼 A12 넷, U36 핀 7도 버퍼 A12 → 단락 중엔 롬 배치를 정하는 U36도 A12 = 0으로 봤음) | **U50 교체** (진행 중, 부품 주문함, 12월 초 도착 예정): ATF16V8B + 20→16핀 어댑터, 덤프에서 구한 논리식 `gal/U50.pld`. T48이 오면 먼저 U51·U36 재덤프 비교(롬 창 모순 E11), 망가진 U50도 핀 6을 구부려 핀 6 = 0인 절반(128칸)은 재확인 가능. 배선표·굽기·검증·시험 순서는 [`docs/18-u50-replacement.md`](docs/18-u50-replacement.md). 교체 뒤 U33 동작, U5 핀 4 연결, 천천히 켜기(4번)와의 관계 확인 → [`docs/08-repair-log.md`](docs/08-repair-log.md) "2026-11-26" |

- 안전: 안 켜진 상태 자체는 부품을 상하게 하지 않음. 고치기 전까지 켜 둔 채 자리 비우지 않기. 타는 냄새·손 못 댈 열·+5V 5.25V 초과면 바로 끄기
- 키보드 청소: **기판(PCB)에는 물 대신 IPA(소독용 알코올)**. 키캡은 떼어 물·중성세제로 씻고 완전히 말린 뒤 끼움. 키 스위치 안은 접점 세정제나 IPA를 넣고 여러 번 눌러 줌

### 화면이 위아래로 두 번 겹쳐 보임 (모니터 조정)

같은 화면이 위아래 두 장으로 겹쳐 보이면 모니터의 **수직 동기(V-HOLD)** 가 안 맞은 것입니다. 모니터 뒷면·옆면의 V-HOLD(V.HOLD, VERT HOLD, V-FREQ) 손잡이를 천천히 돌려 화면이 한 장으로 멈추는 곳에 둡니다. 끝까지 돌려도 안 맞으면 컴퓨터 쪽 수직 동기 신호를 점검합니다.

### 측정 요령 (이번 수리에서 배운 것)

- **Hz 모드는 검정 프로브를 반드시 GND**(U30 핀 1, U72 핀 7, 슬롯 핀 26)에 두고, **값이 안정될 때까지 몇 초 기다린 뒤** 읽기. 기준점이 틀리거나 너무 빨리 읽으면 3.585MHz·70kHz 같은 엉뚱한 값이 나와 잘못된 판단을 하게 됨
- 테스터 **GD128의 Hz 범위는 최대 9.999MHz** → 14.318MHz(U72 발진 출력)는 못 읽음. 14MHz가 도는지는 **7M(슬롯 36, 약 7.16MHz)** 으로 확인
- Apple II 클럭 신호는 가끔 한 주기가 길어지는 모양이라 테스터가 헷갈리기 쉬움. 정밀하게 보려면 USB 로직 분석기나 오실로스코프 권장
- 도통(삐) 모드는 저항을 사이에 둔 연결을 잡지 못함. 연결이 의심되면 저항(Ω) 모드로도 확인
- 같은 번호 슬롯 핀은 모두 연결되어 있으므로, 재기 쉬운 슬롯 핀을 측정점으로 쓰면 편함
- **아주 짧은 펄스(키보드 스캔 등)는 테스터 Hz로 못 셈** (0Hz로 나옴). 이럴 때는 **DC V로 평균 전압을 비교**: 예) RESET 뗌 4.9V → 누름 3.8V면 신호가 지나가는 것
- 테스터 **"O.L"** 표시 = 안 통함(범위 초과). 0Ω과 반대 뜻이니 헷갈리지 말 것
- 아무 데도 안 이어진(떠 있는) 핀은 Hz 모드에서 전기 배선 잡음 **60Hz**가 잡힐 수 있음 → 의미 없는 값

## 키보드 (ZPC-40)

키보드 명판은 "PERSONAL COMPUTER ZPC-40"입니다(본체 모델명인지는 **조사 필요**). 사진은 [`photos/keyboard/`](photos/keyboard/), 측정 기록은 [`docs/08-repair-log.md`](docs/08-repair-log.md)에 있습니다.

> **주의: 정품 Apple II 키보드와 서로 바꿔 끼울 수 없습니다.** 신호 방식과 커넥터 핀 배치가 모두 다릅니다. 케이블 커넥터에 방향 돌기가 없으므로 반드시 아래 방향대로 꽂으세요.

### 정품 Apple II 키보드와 다른 점

| 항목 | 정품 Apple II (II/II+) | HART (ZPC-40) |
| --- | --- | --- |
| 키보드 안 칩 | 키 인코더(AY-5-3600 등)가 키를 ASCII 코드로 바꿈 | **74LS145 + 74LS03뿐**. 키 코드를 만드는 칩 없음 (확인) |
| 본체로 가는 신호 | 완성된 글자 코드 7비트 + STROBE | 본체가 행 번호 4비트(A·B·C·D)를 보내고, 키보드는 열 선으로 돌려줌 = **본체가 키 매트릭스를 직접 스캔** (확인) |
| RESET 키 | 리셋 회로로 바로 가는 별도 선 | **매트릭스 안의 일반 키** (74LS145 3번 = 행 2 × 단자 10, 확인). **Ctrl+RESET**이어야 리셋("삑"), RESET만은 무시 (확인) |
| Ctrl 키 | 인코더로 가는 별도 입력 | **동작 확인** (Ctrl+RESET 동작으로 본체까지 전달됨, 2026-11-08). 매트릭스 위치(행·열)·연결 방식은 **미측정**. Ctrl+RESET 조합을 하드웨어가 판정하는지 ROM이 판정하는지도 미확인 |
| 커넥터 전원 핀 | 16핀, 1번 +5V, 8번 GND | 한쪽 끝 2핀 GND, 반대쪽 끝 한 핀 +5V (확인) |
| 키 배치 | 대문자 52키 안팎, 화살표 ←→만, REPT 키 | 한글 자판·한글 키, F1–F12, 숫자 키패드, 화살표 4방향, Tab, Del, Alpha Lock, Vdx, Disp |

### 키보드 단자 (키보드 납땜면, 번호는 [`analysis/kbd_measure_simple.jpg`](analysis/kbd_measure_simple.jpg) 기준)

뒷면 전체와 칩·단자 번호·RESET 위치를 한 장에: [`analysis/kbd_solder_overview.jpg`](analysis/kbd_solder_overview.jpg)

![키보드 뒷면 전체와 칩·단자 번호](analysis/kbd_solder_overview.jpg)

| 단자 | 역할 | 상태 |
| --- | --- | --- |
| 16 | GND | 확인 |
| 9 | +5V | 확인 |
| 8 · 12 · 7 · 6 | 행 번호 A · B · C · D (74LS145 입력) | 확인 |
| 11 | 추가 선택선 (74LS03 게이트 입력, 행을 늘리는 용도로 추정). 케이블에 선 없음 (추정) | 용도 **조사 필요** |
| 2·3·4·5·10·13·14·15 | 열 선 8가닥 (본체가 4.9V로 당겨 둠, 키를 누르면 내려감). 10 = RESET 키 열 | 10 확인, 나머지는 열 선으로 추정 (8가닥 = U80/U81 입력 수와 같음) |
| 1 | 케이블에 선 없음 (추정) | - |

**케이블 결선** (본체 쪽 케이블 소켓 → 키보드 단자, 2026-11-08 전부 확인, 14가닥 정상): 1→9(+5V), 2→10, 3→6(D), 4→12(B), 5→13, 6→14, 7→15, 8·9→16(GND), 10→2, 11→3, 12→4, 13→5, 15→7(C), 16→8(A), 14 = 빈칸. 소켓 번호는 [`analysis/kbd_cable_socket_numbered.jpg`](analysis/kbd_cable_socket_numbered.jpg) 기준. J10 핀별 신호 표: [`docs/05-interface-pinouts.md`](docs/05-interface-pinouts.md) "키보드 단자 J10".

### 꽂는 방향 (J10)

그림: [`analysis/kbd_plug_direction.jpg`](analysis/kbd_plug_direction.jpg)

- J10 **케이스 반대쪽 끝 2핀 = GND**, **케이스 쪽 끝 왼쪽 핀(SIP·U80 반대쪽 줄) = +5V** (둘 다 슬롯 핀과 도통으로 확인)
- 케이블 커넥터는 **글자(JAE…) 면 쪽 줄의 양 끝**이 GND와 +5V
- 꽂는 법: 글자 면 줄을 J10 왼쪽 줄에, GND 끝을 케이스 반대쪽으로
- 꽂은 뒤 전원 켜기 전에 도통 확인: 키보드 단자 9 ↔ 슬롯1 25번 **통함**, 단자 16 ↔ 슬롯1 26번 **통함**, 단자 9 ↔ 단자 16 **안 통함**

### 기능키 줄과 CP/M F7 "WORKING" (2026-11-28, 롬 실행으로 확인)

**Disp**를 누르면 화면 맨 아래 줄에 기능키 줄이 뜨고, 누를 때마다 4묶음(BASIC 1 → BASIC 2 → CP/M → DOS)이 차례로 바뀝니다. **F1–F12**를 누르면 지금 보이는 낱말이 그대로 입력됩니다(U64 매크로). 4묶음 전체 표는 [`docs/17-operating-guide.md`](docs/17-operating-guide.md) 3절에 있습니다.

* CP/M 묶음(Disp를 **세 번째** 눌렀을 때): `1DIR 2ERA 3REN 4SAVE 5TYPE 6STAT 7WORKING 8.MAC 9.COM 10DDT 11COPY 12FORMAT`.
* CP/M이 부팅돼도 이 묶음이 저절로 나오지는 않습니다. 부팅 직후 아래 줄은 80컬럼 펌웨어의 빈 칸뿐이고, Disp를 눌러야 나옵니다. 어느 묶음이 보일지는 돌고 있는 프로그램과 상관없이 Disp를 누른 횟수로만 정해집니다.
* **F7 = `WORKING`**: 누르면 프롬프트에 `WORKING`이 입력됩니다(Return은 붙지 않음, SoftCard CP/M에서 `A>WORKING` 확인). Return을 치면 CP/M은 **`WORKING.COM`**을 찾지만, Microsoft SoftCard CP/M 2.20B 디스크에는 없어 `WORKING?` 오류가 납니다.
* 나머지 낱말(DIR·ERA·REN·SAVE·TYPE·STAT는 CP/M 내장 명령, COPY·FORMAT·DDT 등은 SoftCard 디스크의 프로그램)은 SoftCard CP/M과 맞습니다. **WORKING만 맞지 않으므로, HART 전용 CP/M 디스크에 `WORKING.COM`이 따로 들어 있었던 흔적**으로 봅니다(작업용 디스크 만들기나 작업 환경 설정용으로 추정, 롬에는 이름만 있어 내용은 알 수 없음).

### 조사 필요

- [ ] **HART 전용 디스켓 찾기**: CP/M F7의 `WORKING.COM`(위), 광고의 624KB 대용량 드라이브용 DOS 등. "정원컴퓨터", "ZPC-40", "HART 컴퓨터"로 수소문
- [ ] **안 눌리는 키 접점 청소**: 동작은 정상이고 일부 키만 스위치 접점 불량 (2026-11-08, 사용자 판단)
- [ ] **Ctrl+RESET 뒤 화면이 그대로인 이유**: "삑"은 나지만 로고 화면 유지. 디스크 대기/모드 선택 화면으로 추정 → 기능키·Return·Disp·Vdx로 넘어가는지 시험
- [ ] **Vdx 키**: Videx(Apple II용 80컬럼 카드 회사) 호환 80컬럼 화면 전환으로 추정. 눌러서 확인
- [ ] **본체에서 키보드를 스캔하는 회로**: J10 옆 74LS257 두 개(U80·U81)와 SIP 저항 어레이가 열 선을 읽는 것으로 추정. 스캔 순서를 만드는 칩, 키 코드로 바꾸는 주체(전용 회로인지, 한글용 6502 U64인지)는 미확인
- [x] **스캔이 실제로 도는지**: 74LS145 A·B·C·D 입력 44.7 / 94 / 105 / 46 kHz로 모두 움직임 (2026-11-08)
- [x] **RESET 키가 본체에 닿는지**: Ctrl+RESET에 "삑" (2026-11-08)
- [ ] **74LS03 추가 행과 단자 11의 용도**
- [ ] **키보드 부품면 저항 1개의 역할** ([위치](analysis/kbd_resistor_location.jpg))
- [ ] **초록·검정 선**: 키보드 단자 위쪽 패드에 직접 납땜된 2가닥. RESET 선이 아님(측정). 용도 미확인
- [x] **케이블 14가닥의 대응**: 위 "케이블 결선" (2026-11-08)
- [x] **실제 동작 시험**: 키 입력·Ctrl+RESET 동작 (2026-11-08). 한글 전환은 미시험

## 디스크 드라이브 (FDD)

이 절에는 **실물·사진·측정으로 확인한 것만** 적습니다. 추정과 검토는 [`docs/10-fdd-drive.md`](docs/10-fdd-drive.md)에 있습니다. 사진은 [`photos/fdd/`](photos/fdd/) (2026-11-19, 37장).

### 본체 쪽

| 항목 | 확인된 내용 | 근거 |
| --- | --- | --- |
| 컨트롤러 칩 | U16 74LS323, U18 82S129 계열 16핀 PROM("M" 라벨), U19 74LS174, U20 74LS259, U17 82S129(N82S129N, 2026-11-22 확정, U18과 /CE를 같이 씀) | 칩 표기 사진, 보드 도통, 덤프 |
| 드라이브 단자 | 20핀 2개: **J3 = 드라이브 1** (아래, U30 쪽), **J2 = 드라이브 2** (위) | 사용자 확인 (2026-11-08) |
| 핀 1 | 단자 **오른쪽 아래 = 1번 = GND** | 측정 (2026-11-08) |
| 동작 | 드라이브를 연결하고 켜면 모터가 돌고 헤드가 움직임("드르륵") | 사용자 관찰 (2026-11-08) |
| 주의 | 예전에 드라이브 케이블을 **뒤집어 꽂은 적 있음** | 사용자 |

### 같이 있는 드라이브: 금성통신 GFD-450A1

| 항목 | 확인된 내용 | 근거 (사진) |
| --- | --- | --- |
| 제조·모델 | **금성통신(GoldStar Tele-Electric Co., Ltd.) GFD-450A1**, 5¼" | 명판 (201337) |
| 기판 | S33238-Q2152-X1 1-X501, "Gold Star Tele-Electric" 실크, 손글씨 "A009" | 201229 |
| 인터페이스 | 20핀(2×10) 단자 J1에 리본 케이블 | 203100 |
| 기판 칩 | MC3470AP (Motorola, L8406), SN74LS125AN (TI), ULN2003A (8407), "ULN2046A" (8333, 로고 흐림), FS480504 모듈 (C44Z JAPAN) | 200507, 203005, 203021 |
| 전원부 | TIP32C, 220µF/16V 2개 | 203054 |
| 헤드 스테퍼 모터 | **Sankyo Seiki MSHF200B31**, DC 12V | 204120 |
| 스핀들 모터 | **Japan Servo DDF5-22F-39A**, DC 12V 0.79A, **300RPM** | 204307 |
| 보조 기판 | 섀시 옆면에 따로 붙은 작은 기판: SN74LS32N, SN74LS175N, 74LS86, 금속 캔 부품 1개. 선 10가닥 (실크 "I" 쪽 4, "O" 쪽 4, 가운데 2) | 204123 |
| 커넥터 J2·J3·J4 | 기판 섀시 쪽으로 핀이 나 있고 케이블이 꽂혀 있음. J4 = 5가닥 | 205317, 205323 |
| C4 자리 | 부품 없이 비어 있음(투명 테이프로 덮임). 대신 103 세라믹 콘덴서가 기판 패드와 섀시 나사 사이에 납땜됨 | 203046, 203100 |
| J1 납땜 | 실크 "10"·"20" 기준 11·12번 열의 두 핀이 납으로 이어져 있음 (전압은 미측정) | 203100 |
| 외관 | 탄 흔적 없음. C6 위·H1의 덩어리는 접착제·케이블 고정 | 사용자 확인 (2026-11-19) |

**제조사**: 명판의 금성통신(GoldStar Tele-Electric)은 가전을 만든 금성사(GoldStar Co.)와는 다른 럭키금성 계열사로, 통신·전산 장비를 만들었고 뒤에 LG정보통신이 되었습니다 (일반 자료 기준, 이 저장소에서 따로 검증한 것은 아님).

**부품 출처 (부품에 찍힌 표기 기준)**: 드라이브는 금성통신 제품이지만 주요 부품은 대부분 수입품입니다.

| 부품 | 표기 |
| --- | --- |
| 헤드 스테퍼 모터 | Sankyo Seiki MFG. Co., Ltd., JAPAN |
| 스핀들 모터 | Japan Servo Co., Ltd., TOKYO JAPAN |
| 모듈 FS480504 | C44Z JAPAN (역할은 미확인. 스핀들 모터 구동으로 추정 → docs/10) |
| 읽기 증폭기 | MC3470AP (Motorola 로고) |
| 로직 칩 | SN74LS125AN (TI 로고), SN74LS32N (TI 로고, MALAYSIA), SN74LS175N·74LS86 (제조사 로고 미판독) |

### 확인 안 된 것

- 이 드라이브가 **단면인지 양면인지**, **트랙 수(40/80)** — 헤드와 헤드 이동 나사 사진 필요 ([`analysis/fdd_track_pitch_shots.jpg`](analysis/fdd_track_pitch_shots.jpg))
- 보조 기판의 역할, J2·J3·J4 선이 가는 곳
- 광고의 **"624KB 대용량 디스크 드라이브"** 가 어떤 드라이브·방식인지 — 광고 문구 외에 확인된 자료 없음. GFD-450A1과의 관계도 미확인
- 남은 디스켓의 형식 (플럭스 덤프 전)

## 보드 요약

| 항목 | 내용 |
| --- | --- |
| 제조사 | Zung Won Co., Ltd. (서울). 부팅 화면에 "HART" 로고와 "Zung Won Co.,Ltd. 542-3675 SEOUL KOREA" 표시 |
| 메인 CPU | UM6502 (UMC, 8404). 소켓 실장. 클럭(Φ0)은 U33 74LS367 버퍼를 거쳐 따로 공급 |
| 보조 CPU | Sharp LH0080A (Z80A). CP/M 카드 내장형 추정 |
| 두 번째 6502 | UM6502. 화면 하단 기능키(F1–F12) 바 렌더링, 80컬럼 비디오, 한글 디스플레이 총괄 보조 CPU, 독립 동작 (U65 = 펌웨어) |
| DRAM | MN4164P-25 ×8 = 64KB |
| SRAM | HM6116LP-3 2KB (80컬럼 화면 버퍼 / VRAM) |
| ROM | 2764 ×4: "C/D8"($C000–$DFFF), "EF5"($E000–$FFFF), "VD5"(U64 펌웨어), "CHR P4"(문자 발생기) |
| 확장 슬롯 | 50핀 ×4 (Woo Young). 앞면 기준 왼쪽 줄 26–50, 오른쪽 줄 25–1 (측정 확인) |
| 칩 방향 | 가로 칩: 1번 핀 왼쪽 아래 / 세로 칩: 1번 핀 오른쪽 아래 (앞면, 슬롯 위쪽 기준) |
| 내장 I/O | 게임 포트, 카세트 IN/OUT, 스피커, 컴포지트 비디오(RCA), RGB 출력(5핀) |
| 내장 FDD | Apple Disk II 방식 컨트롤러(U16–U20, 슬롯 6 동작 확정). U17+U18 = P6 시퀀서 4비트 분할 짝(341-0028 호환). 앞면 왼쪽 위 20핀 단자 2개(J2·J3) = 드라이브 1·2 |
| 디스크 드라이브 | 금성통신 **GFD-450A1** (20핀 인터페이스). 확인된 내용은 위 "디스크 드라이브 (FDD)" 절 |
| IC 날짜 코드 | 8404 – 8509 (1984 – 1985년) |

## 디렉터리 구성

```
HART/
├── README.md                     이 문서
├── photos/
│   ├── README.md                 사진 목록과 설명
│   ├── overview/front/, back/    보드 전체 사진 (앞 3, 뒤 2)
│   ├── zoom/front/, back/        확대 사진 (앞 18 + add_20261107 9, 뒤 14)
│   ├── screen/                   모니터 화면 사진 (부팅 로고)
│   └── fdd/                      디스크 드라이브 GFD-450A1 분해 사진 (2026-11-19)
├── docs/
│   ├── 01-overview.md            분석 개요와 판독 범위
│   ├── 02-system-architecture.md 시스템 구성과 기능 블록
│   ├── 03-bom.md                 부품표 전체
│   ├── 04-open-questions.md      미확인 사항
│   ├── 05-interface-pinouts.md   슬롯·게임 포트 핀 배치, 소프트스위치 주소
│   ├── 06-next-steps.md          결선 확정 절차, 추가 촬영 가이드
│   ├── 07-back-trace-notes.md    뒷면 확대 사진 정합과 U64 핀맵
│   ├── 08-repair-log.md          수리 점검 기록 (날짜별 원자료)
│   ├── 09-verified-baseline.md   확인된 사항·정상 기준값·고장 시 점검 순서
│   ├── 10-fdd-drive.md           디스크 드라이브 GFD-450A1 기판 분석과 추정 (확인된 것은 README "디스크 드라이브" 절)
│   ├── 11-rom-dump-list.md       본체에서 뽑아 덤프할 ROM·PROM 11개 목록, 순서, 주의, 덤프 결과
│   ├── 12-memory-map.md          3개 CPU(메인 6502, Z80, 보조 6502) 및 비디오·FDD 메모리 맵과 주소 변환표
│   ├── 13-u64-interface.md       메인 6502 ↔ U64 연결: U64 키보드 스캔, U68 공유 80컬럼 화면(주소 배선 측정), SELECT·U62 스위치, U65 주소 정정
│   ├── 14-measure-todo.md        남은 도통 측정 목록과 방법 (다음 측정은 여기서 시작)
│   ├── 15-nets.md                측정된 넷과 논리식 (자동 생성: python tools/netmodel.py)
│   ├── 16-chip-placement.md      칩 자리·부품·노치 방향 표 (다시 꽂기용, 자동 생성: python tools/draw_chip_map.py)
│   ├── 17-operating-guide.md     실기 사용법: 켜기·RESET·키·기능키 4묶음·PR#3·PR#7 한글·CP/M
│   ├── 18-u50-replacement.md     U50 교체: 고장 근거, ATF16V8B 어댑터 배선, 논리식, 작업·시험 순서
│   ├── 19-predicted-circuit.md   남은 회로 예측
│   └── 20-hartlink.md            HARTLINK: Super Serial Card로 PC에서 메모리 읽기·쓰기·시험 (키보드 없이)
├── rom/                          ROM 덤프 이미지 (ROMReader로 읽음, SHA-1은 docs/11)
├── gal/                          고장 PROM 대체용 GAL 소스 (U50.pld = tools/u50_logic.py가 덤프에서 만듦, docs/18)
├── disasm/                       ROM/PROM 디스어셈블리 소스 및 분석 (6502 역어셈블리, P6 시퀀서, 폰트 등)
├── schematic/
│   ├── apple2-clone-schematic.html  인터랙티브 블록 회로도 + 배치도 + 부품표 + 측정된 넷·논리식
│   └── src/                      HTML 생성 스크립트 (gen.py + 템플릿)
├── analysis/                     분석·측정용 그림 (핀 번호, 정합 사진, Φ0 경로 등)
├── tools/                        사진 정합·그림 생성 스크립트 (Python, OpenCV, Pillow), netmodel.py (칩 핀 기능표 + 넷·논리식 추적)
└── data/
    ├── bom.csv                   부품 데이터 (배치 좌표 포함)
    ├── netlist.csv               측정으로 확인한 핀 단위 결선
    ├── back_zoom_registration.json      뒷면 확대 사진 → 뒷면 기준 사진 좌표
    ├── front_back_registration.json     뒷면 기준 사진 ↔ 앞면 기준 사진 좌표 (비아 정합)
    └── front_add_20261107_registration.json  추가 앞면 사진 → 앞면 기준 사진 좌표
```

## 관련 프로젝트: ROMReader

[mildstorm/ROMReader](https://github.com/mildstorm/ROMReader)는 이 보드의 ROM·PROM을 읽으려고 만든 ATmega128 기반 읽기 전용 ROM 리더입니다 (펌웨어 + PC 덤프 스크립트 `tools/romdump.py`).

| 무엇 | 어디 |
| --- | --- |
| 덤프할 칩 목록·순서·주의 (리더기가 따르는 기준) | 이 저장소 [`docs/11-rom-dump-list.md`](docs/11-rom-dump-list.md) |
| 칩 종류별 ZIF 결선·펌웨어·덤프 명령 | ROMReader [README](https://github.com/mildstorm/ROMReader#readme), `HART/zif-wiring.html` |
| 덤프 원본 | ROMReader `rom/HART/` |
| HART 분석용 사본 | 이 저장소 [`rom/`](rom/) (파일명·SHA-1 같음) |

새 칩을 덤프하면 ROMReader `rom/HART/`에 저장한 뒤 이 저장소 `rom/`에 복사하고, docs/11 "결과 기록" 표에 크기·SHA-1을 적습니다. ROMReader에는 다른 애플 II 호환기(고도, Malum) 덤프도 있지만 HART와는 관계없습니다.

## 회로도 보기

`schematic/apple2-clone-schematic.html`을 브라우저로 열면 됩니다. 부품을 누르면 정보가 나오고, 범례를 누르면 블록별로 강조됩니다.

부품 데이터를 고친 뒤 HTML을 다시 만들려면:

```sh
cd schematic/src
python3 gen.py   # 같은 폴더의 page.tpl.html을 읽어 HTML 생성
```

> `gen.py`의 입출력 경로가 작성 환경 기준(`/home/claude/...`)으로 되어 있으니 실행 전 경로를 고쳐 주세요.
