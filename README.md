# HART: 정원컴퓨터 Apple II 호환기 분석·수리·에뮬레이션

1984–85년 서울 정원컴퓨터(Zung Won)가 만든 **HART**(S/N 506267)를 고치고, 회로와 롬을 분석해, STM32 보드에서 똑같이 돌아가게 만드는 저장소입니다.

<p align="center"><a href="photos/ad/20261113_063659_HART-magazine-ad_Zungwon.jpg"><img src="photos/ad/20261113_063659_HART-magazine-ad_Zungwon.jpg" height="420" alt="HART 당시 잡지 광고 (주식회사 정원컴퓨터)"></a> <a href="photos/ad/20211008_075758_HART-and-Royal-V64cp_catalog-ad.jpg"><img src="photos/ad/20211008_075758_HART-and-Royal-V64cp_catalog-ad.jpg" height="420" alt="판매 광고: 정원 HART (왼쪽)와 로얄 V-64cp"></a> <a href="photos/ad/hart2-640_comart2_HART-magazine-ad_v2.jpg"><img src="photos/ad/hart2-640_comart2_HART-magazine-ad_v2.jpg" height="420" alt="HART 잡지 광고 (사양 표가 있는 판)"></a></p>

당시 광고: 한글 40×24 롬 내장, Dual CPU(CP/M·APPLE), 80컬럼 Auto Videx, 95키 키보드, 624KB 대용량 디스크 접속. 표준시스템 765,000원.

| 앞면 | 뒷면 | 켠 화면 |
| --- | --- | --- |
| <a href="photos/overview/front/202813_front-flat_layout-ref.jpg"><img src="photos/overview/front/202813_front-flat_layout-ref.jpg" width="280" alt="HART 보드 앞면"></a> | <a href="photos/overview/back/203240_back-flat_registration-ref.jpg"><img src="photos/overview/back/203240_back-flat_registration-ref.jpg" width="280" alt="HART 보드 뒷면"></a> | <a href="photos/screen/20261118_200334_boot-logo_green-monitor.jpg"><img src="photos/screen/20261118_200334_boot-logo_green-monitor.jpg" width="280" alt="HART 부팅 화면"></a> |

다른 사진: [`photos/README.md`](photos/README.md)

## 한눈에

**HART는** Apple II+ 호환기에 두 가지를 더한 기계입니다.

* **Z80**: SoftCard 호환 CP/M 카드가 보드에 들어 있음.
* **보조 6502 (U64)**: 키보드 스캔, 80컬럼 화면(U68), 기능키 줄, 한글 글꼴을 맡음.
* 일반 Apple II에서 카드로 꽂던 것 넷이 보드에 내장: 랭귀지 카드(슬롯 0), 80컬럼(슬롯 3), 디스크 컨트롤러(슬롯 6), 한글 40×24(슬롯 7). 남은 확장 슬롯 4개 = Apple 슬롯 1·2·4·5.

**지금 상태** (2026-12-10)

| 분야 | 상태 | 자세히 |
| --- | --- | --- |
| 수리 | **끝남.** 켜짐·화면·키보드·80컬럼·한글·RAM 정상. 키 몇 개 접점 청소만 남음 | [04](docs/04-repair-log.md) |
| 분석 | 롬·PROM 11개와 프린터 카드 롬 덤프·역어셈블 끝. 주요 회로 측정 끝 | [11](docs/11-rom-dump-list.md) · [09](docs/09-u64-interface.md) |
| 에뮬레이터 | STM32F769I-DISCO에서 실기처럼 동작 (로고·80컬럼·한글·CP/M·프린터) | [STM32F769I-DISCO](https://github.com/mildstorm/STM32F769I-DISCO) `TARGET=HART` |
| 남은 일 | 디스켓 부팅, 컬러 모니터, 스피커, 실기 CP/M, 키 청소 | [06](docs/06-measure-todo.md) |

> **전원 선 색이 관례와 다릅니다: 빨강 = +12V, 주황 = +5V.** 재는 곳: [`analysis/power_reference.jpg`](analysis/power_reference.jpg)
>
> **고장 나면 먼저 [03. 정상 기준값과 고장 점검](docs/03-verified-baseline.md).**

## 문서 안내

| 분류 | 문서 | 이럴 때 봄 |
| --- | --- | --- |
| **쓰기** | [01. 실기 사용법](docs/01-operating-guide.md) | 켜기, RESET, 키, 기능키, 80컬럼, 한글, CP/M |
| | [02. HARTLINK](docs/02-hartlink.md) | PC에서 시리얼로 실기 메모리를 읽고 시험 |
| **고치기** | [03. 정상 기준값과 고장 점검](docs/03-verified-baseline.md) | 이상할 때 제일 먼저. 정상 측정값, 점검 순서, 측정 실수 |
| | [04. 수리 기록](docs/04-repair-log.md) | 무엇이 고장 났고 어떻게 고쳤나 |
| | [05. U50 교체](docs/05-u50-replacement.md) | 고장 PROM을 GAL로 바꾼 방법 |
| | [06. 남은 일](docs/06-measure-todo.md) | 다음에 할 일, 확인 끝난 것 |
| **구조** | [07. 시스템 구성](docs/07-system-architecture.md) | 전체 그림, 기능 블록 |
| | [08. 메모리 맵](docs/08-memory-map.md) | 어느 주소에 무엇이 있나 (CPU 3개) |
| | [09. U64 연결](docs/09-u64-interface.md) | 보조 CPU, 80컬럼 화면, 롬 창, 키보드, 한글이 도는 방식 |
| | [10. 핀 배치](docs/10-interface-pinouts.md) | 슬롯 번호와 핀, 키보드, FDD 단자, 전원 |
| | [11. 롬 덤프](docs/11-rom-dump-list.md) | 롬 11개 + JEC 프린터 카드의 내용, SHA-1 |
| | [12. 디스크 드라이브](docs/12-fdd-drive.md) | 드라이브 GFD-450A1, 624KB 대용량 FDD |
| **자료** | [13. 부품표](docs/13-bom.md) | IC 85개와 부품 |
| | [14. 칩 배치](docs/14-chip-placement.md) | 칩을 뺐다가 다시 꽂을 때 |
| | [15. 측정된 넷](docs/15-nets.md) | 도통으로 확인한 배선과 논리식 (자동 생성) |
| | [notes/](docs/notes/) | 옛 작업 노트 (뒷면 추적, 회로 예측) |

번호는 읽는 순서입니다 (2026-12-10에 다시 매김). 같은 표가 [`docs/README.md`](docs/README.md)에도 있습니다.

## 보드 요약

| 항목 | 내용 |
| --- | --- |
| 제조 | Zung Won Co., Ltd. (서울). IC 날짜 8404–8509 (1984–85년) |
| CPU | 메인 UM6502, 보조 UM6502(U64, 펌웨어 U65), Z80A(Sharp LH0080A) |
| 메모리 | DRAM 64KB (MN4164 ×8), 공유 화면 RAM 2KB (U68, HM6116) |
| 롬 | 2764 ×4: U45 `$C000–$DFFF`, U46 `$E000–$FFFF`, U65 보조 CPU, U70 문자. PROM 82S129 ×6, 82S123 ×1 |
| 슬롯 | 50핀 ×4 (Woo Young). 실물 1·2·3·4 = Apple 1·2·4·5 |
| 입출력 | 키보드 ZPC-40(매트릭스 직접 스캔), FDD 20핀 ×2, 게임 포트, 카세트, 스피커, 컴포지트 비디오, RGB |
| 표기 | 보드에 실크 번호가 없어 U1–U85, J1–J10은 분석용으로 붙인 번호 |

## 폴더

| 폴더 | 내용 |
| --- | --- |
| [`docs/`](docs/) | 위 문서들 |
| [`photos/`](photos/) | 보드·화면·드라이브·키보드·카드 사진 |
| [`rom/`](rom/) · [`disasm/`](disasm/) | 롬 덤프와 역어셈블 |
| [`data/`](data/) | 부품 좌표(`bom.csv`), 측정 배선(`netlist.csv`), 사진 정합 |
| [`analysis/`](analysis/) | 측정용 그림 (핀 번호, 재는 곳) |
| [`schematic/`](schematic/) | 블록 회로도 HTML (`apple2-clone-schematic.html`을 브라우저로). 다시 만들기: `schematic/src`에서 `python3 gen.py` (스크립트 안 입출력 경로 `/home/claude/...`를 먼저 고칠 것) |
| [`gal/`](gal/) | U50 대체 GAL 소스 |
| [`tools/`](tools/) | 분석 스크립트, HARTLINK(`tools/hartlink/`) |

## 관련 저장소

* [STM32F769I-DISCO](https://github.com/mildstorm/STM32F769I-DISCO): HART 에뮬레이터 (`TARGET=HART`). 이 저장소의 측정 결과를 반영함.
* [ROMReader](https://github.com/mildstorm/ROMReader): 롬 덤프용 리더. 덤프 원본은 그쪽 `rom/HART/`, 사본은 이 저장소 [`rom/`](rom/).
