# 회로 배선 가이드 (LTspice에서 직접 그리기)

이 문서는 세 회로를 LTspice에서 정확히 그리는 방법을 한국어로 설명합니다.
`.asc` 초안 파일이 circuit/ 에 있지만, **반드시 LTspice에서 열어 배선(굵은 점)이
핀에 제대로 닿았는지 눈으로 확인**하세요. 손으로 쓴 .asc는 배선이 어긋날 수 있습니다.
노드 이름(net label)과 부품 이름은 아래 그대로 써야 채점 자동화가 됩니다.

공통 규칙
- 부품 배치: P (Component), R, C, G(ground), W(wire), N(net label)
- 값은 숫자 대신 중괄호 변수로: Rf=150k 같은 고정값은 숫자로, 선택값은 {Cin} {CL}
  {R1} {RC1} {RE1} {RE2} 처럼 중괄호로 넣고, 실제 값은 .inc 파일의 .param 이 정함.
- Meg = 10^6, M = milli(주의). 150k, 10n, 10u 처럼 쓰기.

---

## 1) CCIA_Ideal.asc  (이상적 증폭기 버전)

부품 목록
- Vs : voltage source,  Value = SINE(0 {Ain} {Freq})  +  AC 1
       (우클릭 Advanced 에서 SINE 설정하고, Small signal AC analysis 의 AC Amplitude=1)
- Cin : capacitor, {Cin}
- Cf  : capacitor, 10n
- Rf  : resistor, 150k
- RP  : resistor, 10k
- CL  : capacitor, {CL}
- RL  : resistor, {RL}
- U1  : IdealAmp  (P -> 상단 폴더 목록이 아니라 "Schematic Directory" 선택 후 IdealAmp 배치.
        circuit/ 폴더에 IdealAmp.asy 가 있어야 목록에 뜸)

연결 (노드 이름)
  vs  --- Vs(+) 단자
  Vs(-) --- GND
  vs --- Cin 왼쪽
  Cin 오른쪽 --- inv   (여기가 U1 의 - 입력)
  U1 - 입력(invin) --- inv
  U1 + 입력(noninvin) --- GND
  U1 출력(out) --- amp
  Rf: inv  ---- amp   (피드백 저항, inv 와 amp 사이에 가로로)
  Cf: inv  ---- amp   (Rf 와 병렬, 바로 위에)
  amp --- RP 왼쪽
  RP 오른쪽 --- out
  CL: out --- GND
  RL: out --- GND

네트 라벨 붙일 곳: vs, inv, amp, out  (N 눌러서)

SPICE 지시문 (텍스트로, . 키):
  .include CCIA_Ideal_values.inc
  .lib IdealAmp.lib
  .ac dec 200 1 100k
  .options meascplxfmt=cartesian
  .meas ac Gpk MAX mag(V(out)/V(vs))
  .meas ac fL WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) RISE=1
  .meas ac fH WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) FALL=1
  .meas ac BW PARAM fH-fL

---

## 2) CCIA_BJT_Initial.asc  (BJT 버전, 조정 전)

이상적 버전에서 U1(IdealAmp)만 떼고, 그 자리에 분압 바이어스 CE-CC 2단 증폭기를 넣음.
필터 부분(Cin, Rf, Cf, RP, CL, RL)과 노드 이름은 그대로 유지.

부품 목록 (추가)
- Q1, Q2 : npn 심볼 배치 후, 각각 Ctrl+우클릭 -> Value 를 QCOURSE 로 변경
- R1  : resistor, {R1}      (9V -> base)
- R2  : resistor, 10k       (base -> GND)
- RC1 : resistor, {RC1}     (9V -> c1)
- RE1 : resistor, {RE1}     (e1 -> GND, 바이패스 커패시터 없음!)
- RE2 : resistor, {RE2}     (amp -> GND)
- Cout: capacitor, 10u      (amp -> RP 왼쪽. 즉 피드백은 Cout "앞"(amp)에서 가져감)
- VCC : voltage source, 9   (9V 전원; 심볼 하나 두고 vcc 라벨)
- Vs, Cin, Rf, Cf, RP, CL, RL : 이상적 버전과 동일

연결 (노드 이름)
  vs --- Vs(+),  Vs(-) --- GND
  vs --- Cin 왼쪽
  Cin 오른쪽 --- base
  R1: vcc --- base
  R2: base --- GND
  Q1 base --- base
  Q1 collector --- c1
  Q1 emitter --- e1
  RE1: e1 --- GND        (바이패스 커패시터 절대 넣지 말 것)
  RC1: vcc --- c1
  Q2 base --- c1         (직접 결합: Q1 컬렉터가 Q2 베이스를 바로 구동)
  Q2 collector --- vcc
  Q2 emitter --- amp
  RE2: amp --- GND
  Rf: base --- amp       (피드백: amp 에서 base 로)
  Cf: base --- amp       (Rf 와 병렬)
  Cout: amp --- (RP 왼쪽 노드)
  RP: (Cout 오른쪽) --- out
  CL: out --- GND
  RL: out --- GND
  VCC: vcc --- GND(-)    (9V DC 소스, +가 vcc, -가 GND)

네트 라벨: vs, base, c1, e1, amp, out, vcc

SPICE 지시문:
  .include CCIA_Bias_Initial_values.inc
  .include CourseBJT.lib
  .temp 27
  .ac dec 200 1 100k
  .options meascplxfmt=cartesian
  .meas ac Gpk MAX mag(V(out)/V(vs))
  .meas ac fL WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) RISE=1
  .meas ac fH WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) FALL=1

주의: 이 "초기" 회로는 Cin=68n(이상적과 동일)이라 fL 이 목표(70-130Hz)보다
높게(약 200-300Hz) 나올 것. 이것이 "조정 전" 상태이고, Final 에서 Cin 을 키워 고침.

---

## 3) CCIA_BJT_Final.asc  (BJT 버전, 조정 후)

회로는 Initial 과 100% 동일. **차이는 .inc 파일 하나뿐**:
  .include CCIA_Bias_values.inc   (Cin=150n 으로 조정됨)

가장 쉬운 방법: CCIA_BJT_Initial.asc 를 "다른 이름으로 저장" -> CCIA_BJT_Final.asc,
그리고 .include 줄의 파일명만 CCIA_Bias_Initial_values.inc -> CCIA_Bias_values.inc 로 변경.

조정 후 LTspice .ac 에서 fL 이 70-130Hz 안에 들어오는지 확인.
만약 fL 이 아직 범위 밖이면 CCIA_Bias_values.inc 의 Cin 을 120n/100n 등으로 바꿔 재실행.

---

## 바이어스 검증용 .op 실행 방법 (DC 동작점)

BJT 회로에서 .ac 줄을 주석 처리(;) 하거나 지우고, 대신 .op 를 넣어 실행.
(제출 시엔 .ac 버전과 별개로 .op 실행 로그를 따로 저장해서 logs/ 에 넣기)

확인할 값 (CCIA_Bias_values.inc = R1=100k RC1=3.9k RE1=220 RE2=1.8k 기준, 손계산 예측):
  IC1  ~ 1.2 mA   (목표 0.8-1.5)
  IE2  ~ 2.0 mA   (목표 1.0-3.0,  -Ie(Q2) 로 양수 크기 확인)
  VCE1 ~ 4.0 V    (= V(c1)-V(e1), 목표 3.0-5.5)
  VCE2 ~ 5.4 V    (= V(vcc)-V(amp), 목표 3.5-6.5)
  -I(VCC) ~ 3.3 mA (목표 <= 4.0)
LTspice 실제값이 손계산과 10% 정도 달라도 목표 범위 안이면 통과.
크게 다르면 배선이나 QCOURSE 모델 지정(Value=QCOURSE)을 다시 확인.
