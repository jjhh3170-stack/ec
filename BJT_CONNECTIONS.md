# BJT 회로 연결표 (CCIA_BJT_Initial.asc / Final.asc 공통)

이 표대로 각 핀을 해당 노드(net)에 연결하면 회로가 완성돼.
"핀 A ── 핀 B" 는 그 둘을 선(W)으로 잇고, 같은 노드이름이면 한 점으로 모이는 것.

## 노드(net) 목록
vs, base, c1, e1, amp, out, vcc, 0(GND)

## 부품별 핀 연결
```
Vs    : + 핀 ── vs        ,  − 핀 ── GND
Cin   : 왼쪽 ── vs        ,  오른쪽 ── base
R1    : 윗쪽 ── vcc       ,  아랫쪽 ── base
R2    : 윗쪽 ── base      ,  아랫쪽 ── GND
Q1    : Base ── base      ,  Collector ── c1  ,  Emitter ── e1
RC1   : 윗쪽 ── vcc       ,  아랫쪽 ── c1
RE1   : 윗쪽 ── e1        ,  아랫쪽 ── GND        (바이패스 커패시터 없음)
Q2    : Base ── c1        ,  Collector ── vcc ,  Emitter ── amp
RE2   : 윗쪽 ── amp       ,  아랫쪽 ── GND
Rf    : 한쪽 ── base      ,  반대쪽 ── amp        (피드백)
Cf    : 한쪽 ── base      ,  반대쪽 ── amp        (Rf와 병렬)
Cout  : 한쪽 ── amp       ,  반대쪽 ── (RP 왼쪽, 이름없는 중간노드)
RP    : 왼쪽 ── (Cout 오른쪽)  ,  오른쪽 ── out
CL    : 윗쪽 ── out       ,  아랫쪽 ── GND
RL    : 윗쪽 ── out       ,  아랫쪽 ── GND
VCC   : + 핀 ── vcc       ,  − 핀 ── GND  ,  값 9
```

## 핵심 포인트 (꼭 확인)
- Q1 컬렉터(c1)와 Q2 베이스는 **같은 노드 c1** (직접 결합). 둘을 선으로 이어 c1 라벨.
- RC1 은 vcc 에서 c1 로 (Q1 부하).
- Q2 컬렉터는 vcc 에 바로. Q2 이미터가 amp.
- Rf/Cf 피드백은 amp 에서 base 로 (Cout/RP 보다 앞, 즉 amp 노드에서).
- RE1 에는 절대 커패시터 병렬로 넣지 말 것.
- VCC 전압원은 9V, + 를 vcc 노드, − 를 GND.

## 트랜지스터 모델 지정
Q1, Q2 심볼 배치 후 각각:
  Mac: Q 심볼 위에서 Ctrl+클릭(또는 우클릭) → Value 를 QCOURSE 로 입력.
  (심볼 옆 글자가 NPN 에서 QCOURSE 로 바뀌면 성공)
그리고 .include CourseBJT.lib 지시문이 있어야 함.

## 지시문 (빈 곳에 . 키로)
.include CCIA_Bias_Initial_values.inc   (Final 은 CCIA_Bias_values.inc)
.include CourseBJT.lib
.temp 27
.ac dec 200 1 100k
.options meascplxfmt=cartesian
.meas ac Gpk MAX mag(V(out)/V(vs))
.meas ac fL WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) RISE=1
.meas ac fH WHEN mag(V(out)/V(vs))=Gpk/sqrt(2) FALL=1

## 목표값 (맞으면 성공)
Initial (Cin=68n): DC IC1~1.21mA, IE2~2.0mA, VCE1~4.0V, VCE2~5.4V, -I(VCC)~3.3mA
                   AC peak~3.6, fL~131, fH~1463  (일부러 스펙 못맞춤 = 조정 전)
Final (Cin=120n):  같은 DC, AC peak~5.35, fL~111, fH~1413  (스펙 통과)
