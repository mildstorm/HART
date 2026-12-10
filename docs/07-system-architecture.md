# 07. 시스템 구성

일반 Apple II와 달리 CPU가 세 개이고, 세 CPU가 각각 따로 동작합니다 (2026-11-06 측정 확인).

- U30 6502: 메인 CPU. Apple II 프로그램 실행
- U2 Z80: CP/M 실행
- U64 6502: 화면(로고·기능키 줄·80컬럼)과 키보드를 독립적으로 담당, 한글 글꼴(U65 안)도 이쪽에 있음. U30과 데이터 버스(D7 불통), Z80과 주소 버스를 공유하지 않고, 클럭도 U30과 다름

## 블록 다이어그램

```mermaid
flowchart LR
  CLK["클럭/타이밍<br/>X1 14.318MHz, U72-U75, U49"] -->|Φ0/Φ1, 7M, Q3| CPU
  CLK -->|RAS/CAS/AX| RAM
  CPU["메인 CPU U30 UM6502<br/>버퍼 U29, U31-U33"] --> AB(("A0-A15"))
  CPU <--> DB(("D0-D7"))
  Z80["Z80 서브시스템 U2<br/>U1, U4-U15"] -.DMA/RDY.-> CPU
  Z80 -.-> AB
  Z80 <-.-> DB
  AB --> DEC["주소 디코드<br/>74LS138×3, 139×3, 82S129×4"]
  DEC --> ROM["시스템 ROM<br/>2764 C/D8, EF5"]
  DEC --> IO["내장 I/O<br/>게임 포트, 카세트, 스피커"]
  DEC --> SLOT["확장 슬롯 ×4"]
  DEC --> FDC["내장 FDD 컨트롤러<br/>U16-U20 → J2/J3"]
  AB --> RAM["DRAM 64KB<br/>MN4164×8, MUX 74LS153×4"]
  RAM <--> DB
  ROM --> DB
  RAM -->|비디오 데이터| VID["비디오<br/>VD5, CHR P4, 6116, 74LS166/273"]
  VID --> OUT["Q1 → J7 컴포지트(RCA)<br/>J6 RGB 5핀"]
  U64["U64 두 번째 6502<br/>화면·키보드·한글 글꼴 (독립 동작)"] -.-> VID
  SLOT <--> DB
```

점선은 결선 확인이 필요한 연결입니다. 인터랙티브 버전은 [`schematic/apple2-clone-schematic.html`](../schematic/apple2-clone-schematic.html)에 있으며, 3개 CPU 및 비디오/FDD 통합 주소 체계는 [**08. 메모리 맵 (08-memory-map.md)**](08-memory-map.md)에 상세히 정리되어 있습니다.

## 블록별 구성

| 블록 | 부품 | 내용 |
| --- | --- | --- |
| 메인 CPU | U30 UM6502(소켓), U29 74LS245, U31–U33 74LS367, R1 | 1.023MHz. 74LS367은 Apple II의 8T97 대체. U33 버퍼 하나는 CPU 클럭(Φ0) 공급용 (아래 "측정으로 확인한 결선") |
| Z80 서브시스템 | U2 LH0080A, U1 74LS373, U4 74LS244, U5 82S123, U6–U7 74LS367, U8 74LS163, U9–U15 | CP/M 실행용 (실제 CP/M 디스크 구동은 미확인). 버스 공유 방식(SoftCard식 DMA 여부)은 미확인. **U5 = Z80→6502 주소 변환표 (덤프로 확인, 2026-11-22)**: Microsoft SoftCard와 같은 매핑 ($0–$A → +$1000, $B→$D, $C→$E, $D→$F, $E→$C, $F→$0) |
| 두 번째 6502 | U64 UM6502 | 한글 표시(글꼴은 U65 안), 화면 하단 기능키(F1–F12) 바 렌더링, 80컬럼 비디오를 총괄 제어하는 보조 CPU, 독립 동작 (확인). U65 롬이 U64 전용 펌웨어 |
| DRAM | U39–U42, U52–U55 MN4164, U43/44/56/57 74LS153 | 64KB. CPU/비디오 주소와 ROW/COL을 멀티플렉싱 |
| 시스템 ROM | U45 "C/D8", U46 "EF5", U63 74LS245 | **$C000–$FFFF 16KB (2026-11-23 덤프 분석 확정)**. U45 = $C000–$DFFF (내장 슬롯 ROM: $C300·$C800 Videx 80컬럼, $C600 Disk II 부트 + $D000–$DFFF Applesoft BASIC 전반부). U46 = $E000–$FFFF ($E000–$F7FF Applesoft BASIC 후반부 + $F800–$FFFF Autostart Monitor, 슬롯 6 즉시 부팅 개조 포함) |
| 비디오 | U65 "VD5", U70 "CHR P4", U68 HM6116, U66 74LS374, U67 74LS245, U69 74LS273, U71 74LS166, U82 74LS393, U85 74S153, 74LS157/257 다수 | **U65 = U64 보조 CPU 펌웨어 (확인)** (화면 초기화, Apple/CPM 기능키 바 라벨). **U70 = 문자 발생 ROM (확인)** (영문 Normal/Inverse, 뱅크 2·3 = 저해상도·고해상도 그래픽 패턴, 한글 없음). **한글 글꼴은 U65 안에 있음** (오프셋 `$1780` + 코드×8, 2026-11-27). **U68 6116 = 80컬럼 화면 버퍼 / VRAM (2KB 확정)**, 메인 `$E000–$E7FF`와 공유 — 주소 MUX U47·U58·U59(74LS157), SELECT = U51 O2 (측정 2026-11-24, [09](09-u64-interface.md)). 출력은 컴포지트(J7, 케이스 표기 VIDEO, Q1 버퍼)와 **RGB 5핀(J6, 케이스 표기 RGB)** 두 가지 |
| 클럭/타이밍 | X1 + 트리머 콘덴서, U72 74LS04, U73/U49 74LS175, U75 74LS195, U76 74LS109, U74 74LS08, U60/U61/U62/U78 | 14.31818MHz(추정)에서 7M, 3.58M, Q3, Φ0/Φ1, RAS/CAS 생성 |
| 주소 디코드 | U21/U35/U77 74LS139, U22–U24 74LS138, U34 74LS00, U48 74LS02, U36/U38/U50/U51 82S129, U25 74LS259 | ROM CS, C0xx 내부 I/O, I/O SELECT, DEVICE SELECT |
| 내장 I/O | U27 NE558, U28 74LS251, U3 LM339, U26 74LS74, Q2, J4/J5/J8/J9 | 게임 포트(Apple II H13/H14 상당), 카세트(3.5mm 잭 ×2, 케이스 표기 CASSETTE), 스피커(J8, Q2 구동) |
| 확장 슬롯 | SL1–SL4 | 50핀 ×4. 실물 슬롯 1·2·3·4 = Apple 슬롯 1·2·4·5 (41번 DEVICE SELECT = U23 Y1·Y2·Y4·Y5, 2026-12-10 도통). Apple 슬롯 0·3·6·7은 내장이라 실물 슬롯이 없음 ([10](10-interface-pinouts.md)) |
| 내장 FDD 컨트롤러 | U16 74LS323, U17/U18 82S129 PROM, U19 74LS174, U20 74LS259, J2·J3 (20핀 ×2) | **슬롯 6 동작 확정 ($C600 부트 ROM 내장)**. **U17·U18은 Disk II 16-섹터 시퀀서(P6 PROM, 341-0028 호환)의 상위/하위 4비트 분할 짝 확정** (U17 상위 4비트 제어신호 + U18 하위 4비트 다음 상태). J2·J3 = 드라이브 1·2 단자 |
| 전원 | J1 5핀 | +5V, GND, ±12V, −5V 추정 |

## 클럭 배선 (2026-11-07 측정)

자세한 측정값은 [`04-repair-log.md`](04-repair-log.md), 핀 단위 기록은 [`data/netlist.csv`](../data/netlist.csv).

### 클럭(Φ0) 배선: CPU용과 슬롯용이 따로

원래 Apple II는 CPU 핀 37과 슬롯 핀 40이 같은 선이지만, 이 보드는 **CPU 클럭을 별도 버퍼로 따로 공급**합니다.

```
(타이밍 회로, 출처 미확인) → U33 74LS367 핀 4 → 핀 5 ──┬─→ U30 핀 37 (Φ0 입력)
                                                       └─ R1 1kΩ → GND (풀다운)

(타이밍 회로) → 슬롯 1–4 핀 40 (Φ0) ── U78 74LS74 핀 1(/CLR1), U1 74LS373 핀 11(LE)
```

- U33 핀 1(/G1) ≈ 0.17V → 버퍼 켜짐. U33 핀 4·5, U30 핀 37 모두 약 1MHz (테스터)
- U30 핀 37 ↔ 슬롯 핀 40은 도통되지 않는 것이 정상 구조
- U30 핀 37 경로: 뒷면 선 → 핀 3·4 사이 → 비아 → 앞면 → R1 신호쪽 다리 → 앞면 선 다발 → U33 핀 5

칩 방향(1번 핀 위치)과 슬롯 핀 방향은 [10](10-interface-pinouts.md), 칩 자리는 [14](14-chip-placement.md)에 있습니다. 앞면·뒷면 사진은 비아 205개로 맞춰 두었습니다(평균 오차 약 2px): [`analysis/back_on_front.jpg`](../analysis/back_on_front.jpg), [`data/front_back_registration.json`](../data/front_back_registration.json).

## Apple II 레퍼런스와의 대응

| 기능 | Apple II 원본 | 이 보드 |
| --- | --- | --- |
| 주소 버퍼 | 8T97 ×3 | 74LS367 ×3 |
| 비디오 카운터 | 74LS161 ×4 | 74LS393 |
| 소프트스위치 | F14 74LS259 | U25 74LS259 |
| 패들 타이머 | H13 558 | U27 NE558 |
| 게임 입력 MUX | H14 74LS251 | U28 74LS251 |
| 카세트 입력 | K13 741 | U3 LM339 |
| DRAM | 4116 ×24 (48KB, +12V/−5V 필요) | 4164 ×8 (64KB, +5V 단일) |
| ROM | 2316 ×6 | 2764 ×2 |
