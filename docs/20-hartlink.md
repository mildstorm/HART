# 20. HARTLINK: Super Serial Card로 PC에서 시험하기

키보드 접점이 나빠 모니터 명령을 치기 어려워서 만든 도구입니다. PC가 시리얼로 HART 메모리를 읽고 쓰고, 시험 결과는 `logs/hartlink-<날짜>.log`에 남습니다. 디스켓은 필요 없습니다. Apple에서 칠 것은 `IN#2` 한 줄뿐입니다.

| 파일 | 내용 |
| --- | --- |
| [`tools/hartlink/agent.a65`](../tools/hartlink/agent.a65) | Apple 쪽 에이전트(6502, 389바이트, `$0800`). 어셈블: `xa -o agent.bin -l agent.lbl agent.a65` |
| [`tools/hartlink/hartlink.py`](../tools/hartlink/hartlink.py) | PC 쪽 도구(pyserial): 부트스트랩, 읽기·쓰기·호출, 시험 |
| [`tools/hartlink/sim.py`](../tools/hartlink/sim.py) | 장비 없이 확인: py65로 실제 모니터 롬(U46)에 부트스트랩을 쳐 넣고 프로토콜·접근 주소 검사 |

## 1. 준비물과 연결

* Super Serial Card(SSC). HART 내장 슬롯 3·6·7을 피해 **슬롯 2**에 꽂습니다(다른 슬롯이면 `--slot`).
  * 전원을 끄고 꽂습니다.
  * 카드 금속 단자 25(+5V)·26(GND)이 슬롯 25·26과 맞는지 확인합니다.
  * 켜기 전에 +5V–GND 단락 검사를 합니다.
* SSC 26핀 → DB25/DB9 케이블, PC 쪽 **RS-232 레벨** USB-시리얼 어댑터(TTL 어댑터 안 됨). 점퍼 블록 방향(MODEM/TERMINAL)에 따라 널모뎀 필요.
* SSC DIP 스위치 (이 카드, 2026-12-09 사진 `20261209_195227`. ON = 스위치 번호가 인쇄된 쪽으로 판단, 첫 접속으로 확인 예정):

  | 스위치 | 설정 | 뜻 |
  | --- | --- | --- |
  | SW1-1~4 | OFF OFF OFF ON | 9600bps (원래 ON OFF OFF ON = 300bps, SW1-1을 바꿈) |
  | SW1-5·6 | ON ON | 통신(모뎀) 모드 |
  | SW1-7 / SW2-7 | ON / OFF | CTS = 4·20번 핀 |
  | SW2-1 | ON | 정지 비트 1 |
  | SW2-6 | **OFF** | 인터럽트 안 냄 (원래 ON → 바꿈: II+에는 IRQ 처리 루틴이 없음) |
  | 점퍼 블록 | 화살표 → TERMINAL | 카드 안에서 널모뎀 → PC와 직결 케이블 |
* PC: Python 3, `pip install pyserial`.

## 2. 사용법

1. HART를 켜고 BASIC `]`까지 갑니다(Ctrl+RESET → Vdx).
2. Alpha Lock을 켜고 `IN#2` Return. 이제 SSC로 들어오는 글자가 키 입력이 됩니다.
3. PC에서 부트스트랩합니다:
   ```
   python tools/hartlink/hartlink.py --port COM5 boot
   ```
   * PC가 `CALL-151`, 에이전트 16진수 41줄, `800G`를 칩니다.
   * 에이전트가 `HARTLINK1`로 답하면, PC가 `$0800`을 다시 읽어 모든 바이트를 확인합니다.
   * 줄은 40글자 미만으로, 글자 사이 4ms, 줄 사이 0.3초로 보냅니다. 화면 스크롤 중에 글자를 잃지 않게 하려는 것입니다.
4. 시험:
   ```
   python tools/hartlink/hartlink.py --port COM5 test all
   ```
   개별 명령: `ping`, `read C300 8`, `write D000 AA 55`, `call 300`, `dump D000 1000 d000.bin`.

에이전트가 돌기 시작하면 HART 화면과 키보드는 쓰지 않습니다. 끝낼 때는 Ctrl+RESET을 누릅니다.

## 3. 에이전트가 지키는 것

롬 창 판정(E11)이 깨끗하도록 만들었습니다.

* 코드·변수·버퍼는 `$0800–$0BFF`에만 둡니다. 0페이지는 쓰지 않고, 스택은 `$01xx`입니다. A10·A9 = 11인 주소(U62를 끌 수 있는 주소, [13](13-u64-interface.md) 3.8)는 PC가 시킬 때만 접근합니다.
* 화면, 키보드·창 래치(`$C000–$C00F`), 카드 롬(`$Cn00`, `$C800`), `$CFFF`는 건드리지 않습니다.
* 읽기·쓰기는 자기 수정 `LDA abs`·`STA abs` 한 번이라서, 시킨 주소에 정확히 한 번만 접근합니다(색인 주소 방식의 헛읽기 없음).
* 6551을 직접 다루고 롬 루틴은 부르지 않습니다. 시작할 때 명령 레지스터를 `$0B`(에코·인터럽트 끔)로 쓰고, 보율은 카드 설정을 그대로 씁니다.
* `sim.py`가 이것을 확인합니다. 약 98만 번의 접근 중 시킨 주소, `$0000–$01FF`, `$0800–$0BFF`, 6551 말고는 없습니다.

## 4. 프로토콜

| PC → Apple | 답 |
| --- | --- |
| `P` | `K` |
| `V` | `HARTLINK1\r\n` |
| `R` lo hi n | n바이트(n = 0이면 256)를 먼저 모두 읽은 뒤 보내고, 합(하위 8비트)을 붙임 |
| `W` lo hi v | 한 번 쓰고 `K` |
| `B` lo hi n 데이터 | n바이트를 쓰고 합을 보냄 |
| `J` lo hi a x y | `JSR`, 돌아오면 `K` a x y p |

## 5. 시험

| 이름 | 확인하는 것 |
| --- | --- |
| `e11` | 2026-12-09 모니터 읽기를 화면 출력 없이 다시 함: `CFFF` → `C800`(꺼짐) → `C300` → `C800`(켜짐) → `C600`·`C700`·`C100`·`D000`·`E000`. 표준 Apple 동작(에뮬레이터와 같음)과 U51 덤프 예상 중 어느 쪽인지 판정 ([14](14-measure-todo.md) E11) |
| `u62` | 80컬럼 확장 롬(U62)을 끄는 것이 `$CFFF`뿐인지(Apple 방식), A10·A9 = 11 접근(`$0600` 읽기, `$067B` 쓰기, `$0E00`, `$CE00`)도 끄는지(측정 회로) — 3.8절 모순 (B) |
| `lc` | 랭귀지 카드(U49 + U50 GAL): ROM/RAM 전환, 뱅크 1·2, 쓰기 보호, 두 번 읽기 규칙 |
| `roms` | 슬롯 3·6·7 페이지, 80컬럼 확장 롬 `$C800–$CDFF`, `$D000–$FFFF` 전체를 덤프 파일과 바이트 단위로 비교 |

## 6. 첫 실기 결과 (2026-12-09, COM17 FTDI, 9600bps, 슬롯 2, 드라이브 없음)

`IN#2` 뒤 `boot` 한 번에 에이전트가 올라가고 389바이트 모두 확인됨. 로그: `logs/hartlink-2026-12-09.log`.

| 시험 | 결과 |
| --- | --- |
| `e11` | 표준 Apple + Videx식과 모두 일치. 옛 사슬 계산(핀 15 = U62)의 예상은 안 맞음 → 아래 전수 읽기로 원인 판정: **덤프는 맞고 U51 핀 15 배선 기록이 틀림** |
| `u62` | `$0600`·`$067B`·`$0E00`·`$CC00` → 켜진 채, `$CE00`·`$CFFE`·`$CFFF` → 꺼짐 → **U62는 `$CE00–$CFFF` 접근으로 꺼짐** (Apple II 카드는 보통 `$CFFF`만) |
| `lc` | 전 항목 OK: 뱅크 1·2, 쓰기 보호, 두 번 읽기 규칙 → **U50 GAL 정상** |
| `roms` | 슬롯 3·6·7, `$C800–$CDFF`, `$D000–$DFFF`, `$E000–$FFFF` 모두 덤프와 일치 |

이어서 `python tools/hartlink/probe_window.py --port COM17`로 창 래치(`$C002` 열기, `$C000` 닫기) × U62 네 상태에서 16개 페이지를 읽음 → [`data/hartlink_window_probe.json`](../data/hartlink_window_probe.json). 원래 U51·U36 덤프로 계산하면 U51 핀 15 = "U62 켜짐 AND `$C800–$CFFF`"일 때 60칸 모두 맞음(측정 기록대로면 16칸 어긋남).

결과 반영: [13](13-u64-interface.md) 3.8, [14](14-measure-todo.md) E11, STM32 `BoardBus::expansionOff = $CE00`, 창 = `$D000–$EFFF`만.
