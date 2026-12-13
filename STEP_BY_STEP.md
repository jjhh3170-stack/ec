# 따라 하기: LTspice 전체 작업 (처음부터 끝까지)

목표 숫자(파이썬 교차검증값)는 네가 뽑은 LTspice 값이 맞는지 확인하는 기준이야.
±10% 안쪽이면 정상.

================================================================
PART A — CCIA_Ideal.asc (이상적 버전)
================================================================
목표: peak ~5.67 V/V, fL ~91 Hz, fH ~1364 Hz

1. LTspice 실행 -> File > New Schematic. 바로 Ctrl+S 로
   받은 폴더의 circuit/ 안에 CCIA_Ideal.asc 로 저장(라이브러리와 같은 폴더여야 함).

2. 부품 배치 (단축키 누르고 클릭, ESC로 종료, 우클릭으로 값 입력)
   - F2 -> "voltage" 검색 -> 전압원 Vs 배치
   - C 눌러 커패시터 2개: Cin, Cf
   - R 눌러 저항 3개: Rf, RP, RL
   - C 눌러 커패시터 1개: CL
   - F2 -> 왼쪽 위 폴더아이콘 "Schematic Directory" 선택 -> IdealAmp 배치 (U1)
   - G 눌러 접지(GND) 여러 개

3. 값 입력 (부품 우클릭)
   Vs : 우클릭 > Advanced
        Functions=SINE, DC offset=0, Amplitude={Ain}, Freq={Freq}
        Small signal AC analysis: AC Amplitude=1
   Cin={Cin}   Cf=10n   Rf=150k   RP=10k   CL={CL}   RL={RL}

4. 배선 (W키) + 노드 이름 (N키)
   Vs(+) - Cin왼쪽            [N: 이 선에 vs]
   Vs(-) - GND
   Cin오른쪽 - U1 아래핀(-)   [N: inv]
   U1 위핀(+) - GND
   U1 출력(오른쪽) - amp선     [N: amp]
   Rf: inv - amp  (가로)
   Cf: inv - amp  (Rf와 병렬)
   amp - RP왼쪽
   RP오른쪽 - out선            [N: out]
   CL: out - GND
   RL: out - GND

5. SPICE 지시문 ( . 키 -> SPICE directive, 한 줄씩)
   .include CCIA_Ideal_values.inc
   .lib IdealAmp.lib
   .ac dec 200 1 100k
   .options meascplxfmt=cartesian
   .meas ac Gpk MAX mag(V(out)/V(vs))
   .meas ac fL WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) RISE=1
   .meas ac fH WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) FALL=1

6. Ctrl+S 저장 -> Alt+R 실행 -> 그래프 창에서 회로의 out 선 클릭
   (전달함수는 그래프 우클릭 > Add Trace > V(out)/V(vs))
7. Ctrl+L 로그 열어 gpk, fl, fh 값 기록. 로그를 logs/ideal_ac.log 로 저장.

================================================================
PART B — CCIA_BJT_Initial.asc (BJT 조정 전)
================================================================
목표 DC: IC1~1.21mA, IE2~2.0mA, VCE1~4.0V, VCE2~5.4V, -I(VCC)~3.3mA
목표 AC(Cin=68n): peak~3.6, fL~131, fH~1463  (일부러 스펙 못 맞춤 = 조정 전)

1. New Schematic -> circuit/CCIA_BJT_Initial.asc 로 저장.
2. 이상적 회로에서 U1(IdealAmp)만 빼고, 그 자리에 CE-CC 2단을 넣는다고 생각.
   필터부(Cin, Rf, Cf, RP, CL, RL)와 노드이름은 동일하게 유지.
3. 부품 추가
   - F2 -> "npn" 검색 -> Q1, Q2 배치. 각각 Ctrl+우클릭 -> Value 를 QCOURSE 로.
   - R: R1, R2, RC1, RE1, RE2
   - C: Cout
   - F2 -> "voltage" -> VCC (DC 전원)
4. 값
   R1={R1} R2=10k RC1={RC1} RE1={RE1} RE2={RE2} Cout=10u VCC=9
   Vs/Cin/Rf/Cf/RP/CL/RL = 이상적과 동일 (Cin={Cin})
5. 배선 (노드 이름 반드시 이렇게)
   Vs(+) - [vs] - Cin - [base]
   R1: vcc - base        R2: base - GND
   Q1: base / collector=[c1] / emitter=[e1]
   RE1: e1 - GND         RC1: vcc - c1
   Q2: base=c1 / collector=vcc / emitter=[amp]
   RE2: amp - GND
   Rf: base - amp        Cf: base - amp (병렬)
   Cout: amp - (RP왼쪽)  RP: - [out]
   CL: out-GND           RL: out-GND
   VCC 심볼: vcc - GND, 값 9
   ※ RE1 에 바이패스 커패시터 절대 넣지 말 것. Q1 컬렉터가 Q2 베이스 직결.
6. 지시문
   .include CCIA_Bias_Initial_values.inc
   .include CourseBJT.lib
   .temp 27
   .ac dec 200 1 100k
   .options meascplxfmt=cartesian
   .meas ac Gpk MAX mag(V(out)/V(vs))
   .meas ac fL WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) RISE=1
   .meas ac fH WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) FALL=1
7. 실행 -> V(out)/V(vs) 확인 -> logs/bjt_initial_ac.log 저장.

   [DC 동작점 확인] 같은 회로에서 .ac 줄을 ; 로 주석 처리하고 아래 추가:
     .op
   실행 후 노드에 마우스 올려 DC 전압 확인(또는 로그). 기록할 값:
     IC1=Ic(Q1), IE2=-Ie(Q2), VCE1=V(c1)-V(e1), VCE2=V(vcc)-V(amp), -I(VCC)
   로그를 logs/bjt_op.log 로 저장. 끝나면 .op 를 다시 ; 주석, .ac 복구.

================================================================
PART C — CCIA_BJT_Final.asc (BJT 조정 후)
================================================================
목표 AC(Cin=120n): peak~5.35, fL~111, fH~1413 (스펙 통과)

1. PART B 회로를 File > Save As -> circuit/CCIA_BJT_Final.asc
2. 지시문의 .include 줄 하나만 변경:
   .include CCIA_Bias_Initial_values.inc  ->  .include CCIA_Bias_values.inc
   (CCIA_Bias_values.inc 는 Cin=120n 으로 되어 있음)
3. 실행 -> logs/bjt_final_ac.log 저장.
4. [부하 스트레스] CCIA_Bias_values.inc 에서 RL=100k 를 RL=10k 로 잠깐 바꿔 실행,
   logs/bjt_final_ac_RL10k.log 저장. 끝나면 RL=100k 로 되돌림.
   (이상적 버전도 RL=10k 로 한 번 더 돌려 logs/ideal_ac_RL10k.log 저장)

================================================================
PART D — Transient (.tran) 파형
================================================================
각 회로에서 .ac 줄 대신:
   .tran 0 200m 150m 1u
로 바꿔 실행하고 V(vs)(또는 V(in))와 V(out)을 각각 프로브, 파형 캡처.
Ain/Freq 는 .inc 의 .param 이 정함(기본 Ain=50m Freq=300).
큰 신호 테스트는 .inc 에서 Ain 값을 바꿔 재실행:
  - 이상적: Ain=50m, Ain=0.8
  - BJT final: Ain=50m, Ain=0.3, Ain=0.8  (0.8에서 음의 반파 클리핑 보일 것)
각 run 파형을 보고서용으로 캡처(그림). 로그도 distinct 이름으로 logs/ 에.

================================================================
팁
================================================================
- 값이 백만배 틀리면 Meg 대신 M(=milli) 썼는지 확인.
- .ac 그래프가 비면 Vs 의 AC Amplitude=1 확인.
- npn 이 모델 못 찾으면 Value=QCOURSE, .include CourseBJT.lib 확인.
- floating/conduction path 에러면 GND 와 배선 연결점(굵은 점) 확인.
