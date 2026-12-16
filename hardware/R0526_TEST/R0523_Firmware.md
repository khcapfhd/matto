# HiPOWER-V EX R0.5.23 | 펌웨어 호환성 검토
**기존 Debug HEX를 통합보드에 쓰지 말 것.** 82C55를 제거한 보드에서 기존 버스 신호가 릴레이와 부저 구동단에 전달된다. 소스·HEX·전기 설계는 변경하지 않았다. 이 패키지는 검토 기록이며 배포 펌웨어가 없다.

## 분석 대상과 신뢰 범위
외부 ZIP은 exfirmware(V2.1), 내부 경로는 exfirmware(V2.0)/sourcecode/trunk/MOV.R1이다. backup 및 내부의 구버전 압축본은 기준에서 제외했다. firmware_review/Images.csv에 이미지별 경로, 시각, SHA256이 있다. 2026-11-29 Debug ELF의 플래시 영역과 HEX가 주소별 42,834바이트 모두 일치한다. Debug LSS에서 읽은 39,748바이트도 같은 주소에서 모두 일치한다. 별도 elf 폴더의 ELF는 42,714바이트로 다르다. Release HEX는 2020년 자료이며 Release ELF 확장자 파일의 실제 형식은 Intel HEX다. 현장 탑재본 또는 소스 재빌드 일치 여부는 미확인이다.

## 우선 수정할 출력
src/config/conf_board.h 61~74행, ASF의 user_board/init.c 66~68행, src/Device/82c55.c 11~31행, src/main.c 85~111행, src/Application/Core.c 238~250행을 함께 확인했다. Debug LSS의 0x953C에서 IO82C55_Init, 0x393E에서 IO82C55_Write 호출을 확인했다. 초기화와 주기 출력을 모두 변경해야 한다.

|U9|기존 버스|통합보드 연결|
|---|---|---|
|PK1 88번|RST|NC|
|PK2 87번|RD|OR_R → K4|
|PK3 86번|WR|OR_FFO → K6|
|PK4 85번|CS|OR_FFC → K7|
|PK5 84번|A0|OR_FF → K8|
|PK6 83번|A1|BUZZER_EN|

구형 CS/RD/WR 출력 레벨과 변화가 의도하지 않은 구동으로 이어질 수 있다. 실제 접점 동작은 시험하지 않았다. K5는 R221을 거치는 전원 계통으로 별도 검토한다. Core.c 149~182행의 IO_B_RELAY_F와 IO_B_RELAY_FF는 서로 다른 상태다. 고장 및 운전 상태의 접점 의미를 확인하기 전 하나로 합치지 않는다.

## 입력, 표시 및 통신
- PK7은 R269를 거치는 활성 Low ADC_FAULT_GPIO다. 소스에서 PINK 입력 및 해당 고장 처리 경로를 확인하지 못했다. 기존 PB6 모터 고장과 별도다. 신규 입력의 순간 고장 기록, 두 ADC 값의 무효 처리, 고장 해제 후 자동 재기동 방지를 검증해야 한다. PH3는 R276 미실장으로 EN과 단절된다.
- PC0~5 직접 LED 출력 구현은 미확인이다. main.c 90행은 PC0/1 방향만 설정한다. Device.h 62~63행은 비트 3 녹색, 4 적색이며 보드 PC3은 적색, PC4는 녹색이다. 기존 버퍼를 그대로 출력하면 색이 바뀐다.
- ADC SV=0은 PF3 U13, PV=1은 PF2 U12와 대응한다. DAC 피드백은 PF5, BLDC는 PF7이다. PF6 LCD 대비 채널은 보드에서 NC다. [ATmega2560 데이터시트 13.3.6](https://www.microchip.com/bin/mchp/product-ds.ATmega2560.pdf#page=85)의 JTAG 겸용 PF4/5/7은 제공된 HIGH 0xD1 기준으로 JTAG 점유가 없다. 신규 보드에는 별도 읽기 검증이 필요하다.
- LCD PA0~7, PL0~5는 대응한다. 기존 82C55 쓰기도 PA를 사용한다. PK0은 신규 LCD 전원 스위치에 연결된다. KeyScan의 PE4 STOP은 메뉴에서 ESC로도 쓰인다. PE5는 FUNC이고 하드웨어 SW1과 별개다. STOP 6초 조건은 기존 하드웨어 모델 검토 사항이다.
- firmware_review/FW_MCU.csv는 U9 100개 위치를 담은 정적 대조표다. 핀 대응만으로 극성, 시간, 보정값 또는 실제 동작을 보장할 수 없다.

## 후속 검증
현장 탑재 파일 식별 → K4~K8 접점의 정상·고장·정전 상태표 확인 → 직접 GPIO 초기화와 주기 출력, LED, PK7 처리 수정 → 격리된 모의 부하에서 전원 투입·리셋·고장·복귀 시 출력 검증 순으로 진행한다. 원본 압축 파일과 실행 이미지는 재배포하지 않는다.
KiCad ERC 0건, DRC 51건, 미배선 485건, 회로도 대조 27건. LF1 4개 핀 보류. J105는 A형으로 실물 방향 미확인. AC 및 열 검토 보류 유지. CLI 설정 레지스트리 접근 경고가 있었으나 보고서가 생성됐다. R0.5.22 대비 회로도와 PCB 버전 표기만 변경했다.

## 기존 장치의 퓨즈 읽기 기록
제공된 ISP 화면에서 ATmega2560 서명 0x1E9801, Target Voltage 4.5 V, Read registers OK를 확인했다. 이 기록은 화면에 연결된 장치에 한정한다. 신규 보드에 기록한 값은 아니다.

|바이트|읽은 값|해석|
|---|---|---|
|EXTENDED|0xFC|BODLEVEL 100, 저전압 리셋 공칭 4.3 V|
|HIGH|0xD1|JTAG 및 OCD 꺼짐, ISP 사용, WDT 항상 켜기 해제, 칩 지우기 때 EEPROM 보존, 부트 영역 4096워드, 리셋 후 애플리케이션 시작|
|LOW|0xE0|외부 클록 입력, 초기 8분주 해제, 클록 출력 해제, SUT 10|

[Microchip ATmega2560 데이터시트](https://www.microchip.com/bin/mchp/product-ds.ATmega2560.pdf) 기준으로 Y2 SCO105-16MHz 출력 → U9 XTAL1과 클록 방식이 맞는다. 퓨즈만으로 실제 클록 주파수나 실행 중 분주 상태는 확인할 수 없다. WDT는 소프트웨어에서 켤 수 있다. EESAVE는 펌웨어가 쓰는 EEPROM 데이터의 버전 호환성을 보장하지 않는다.
화면의 4.5 V는 16 MHz 사양의 전압 하한이다. 실물 U9 전원 핀에서 부하 및 기동 시 최저값을 확인하기 전까지 동작 여유는 미확정이다. 82C55 출력 충돌 및 PK7 보호 입력 문제는 여전히 남는다.
