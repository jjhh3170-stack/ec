# 제출 체크리스트 (이거대로만 하면 끝)

## 1. 보고서 PDF 만들기
- report/Report_DRAFT.md 를 Word(또는 Google Docs/한글)에 붙여넣기
- [YOUR] / [FIGURE] 표시된 곳에:
  - [YOUR]  : LTspice 에서 뽑은 실제 숫자로 교체 (파이썬 교차검증값은 이미 옆에 적혀 있음)
  - [FIGURE]: LTspice 그래프/파형 캡처 이미지 삽입
- 맨 위에 본인 이름/학번 기입, 영어로 작성
- 본문 15쪽 이내 (표지/참고문헌/부록 제외)
- File > Export as PDF -> 이름: Project_StudentID_Name_Report.pdf
- 이 PDF 를 report/ 폴더에 넣기

## 2. logs/ 채우기
각 시뮬레이션 실행마다 Ctrl+L 로그를 저장(이름 다르게):
  ideal_ac.log, ideal_ac_RL10k.log, ideal_tran_50m.log, ideal_tran_0p8.log,
  bjt_op.log, bjt_initial_ac.log, bjt_final_ac.log, bjt_final_ac_RL10k.log,
  bjt_final_tran_50m.log, bjt_final_tran_0p3.log, bjt_final_tran_0p8.log
PUT_YOUR_LOGS_HERE.txt 는 삭제.

## 3. ZIP 에 넣을 것 (정확히 이 구조)
```
Project_StudentID_Name.zip
├─ README.md                         (학번/이름/LTspice버전 기입하고 포함)
├─ report/Project_StudentID_Name_Report.pdf
├─ circuit/
│  ├─ CCIA_Ideal.asc
│  ├─ CCIA_Ideal_values.inc
│  ├─ CCIA_BJT_Initial.asc
│  ├─ CCIA_Bias_Initial_values.inc
│  ├─ CCIA_BJT_Final.asc
│  ├─ CCIA_Bias_values.inc
│  ├─ IdealAmp.lib
│  ├─ CourseBJT.lib
│  └─ IdealAmp.asy
└─ logs/ (위 .log 들)
```

## 4. ZIP 에서 빼야 할 것 (제출물 아님!)
- WIRING_GUIDE.md, STEP_BY_STEP.md, SUBMISSION_CHECKLIST.md  (헬퍼 문서)
- docs/  (과제 PDF, 매뉴얼)
- tools/ (파이썬 교차검증 스크립트)
- .raw 파일 전부 (절대 금지)
- PUT_YOUR_LOGS_HERE.txt, Report_DRAFT.md (최종 PDF만 넣음)

## 5. 업로드 전 검증 (과제가 요구함)
- 만든 ZIP 을 "새 폴더"에 압축 해제
- LTspice 로 circuit/ 의 .asc 3개를 열어 각각 실행 -> 에러 없이 돌아가는지 확인
- 상대경로라 circuit/ 안에 .inc/.lib/.asy 가 같이 있어야 함(위 구조대로면 OK)

## 6. 제출
- e-Campus > Assignments > Project 에 ZIP 업로드
- 파일명: Project_학번_영문이름.zip (띄어쓰기 없이)
- 마감: 2026-12-13 (일) 23:59

## 참고: 목표 vs 파이썬 교차검증값
| 항목 | 이상적 | BJT final(Cin=120n) | 목표 |
|---|---|---|---|
| peak gain | 5.67 | 5.35 | 4.5-6.5 |
| fL | 91 Hz | 111 Hz | 70-130 |
| fH | 1364 Hz | 1413 Hz | 900-1500 |
| 감쇠@20Hz | 13.9 dB | 15.7 dB | >=12 |
| 감쇠@10kHz | 18.0 dB | 17.8 dB | >=12 |
| DC(BJT) | - | IC1 1.21mA, IE2 2.0mA, VCE1 3.98V, VCE2 5.42V, Isup 3.29mA | 전부 범위내 |
네 LTspice 값이 이와 ±10% 안쪽이면 정상. 벗어나면 배선/값/모델 재확인.
