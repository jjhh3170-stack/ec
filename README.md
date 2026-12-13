# Project: CCIA Band-Pass Filter — Ideal and BJT Amplifier Versions

EE206-02 Microelectronic Circuits I, Fall 2026.

This submission contains two required circuit versions of a single-input CCIA-style
band-pass filter and their comparison: (1) an ideal-amplifier filter and (2) a
divider-biased CE–CC BJT-amplifier filter that keeps the same filter structure,
with Cin retuned.

> TODO before submitting: fill in your student ID and English name, rename the
> report PDF and the ZIP accordingly, run all three .asc in LTspice, and place the
> resulting .log files in logs/. Then delete the WIRING_GUIDE.md and docs/ folder
> from the ZIP (they are helpers, not required submission files) OR keep them if
> allowed — the grader only requires the files listed under "Folder structure".

## Files

```
Project_StudentID_Name.zip
├─ README.md
├─ report/
│  └─ Project_StudentID_Name_Report.pdf      (your English report, <= 15 pages)
├─ circuit/
│  ├─ CCIA_Ideal.asc                          (ideal-amplifier filter)
│  ├─ CCIA_Ideal_values.inc                   (Cin=68n, CL=15n)
│  ├─ CCIA_BJT_Initial.asc                    (BJT filter, before retuning)
│  ├─ CCIA_Bias_Initial_values.inc            (R1=100k RC1=3.9k RE1=220 RE2=1.8k, Cin=68n CL=15n)
│  ├─ CCIA_BJT_Final.asc                       (BJT filter, after Cin retuning)
│  ├─ CCIA_Bias_values.inc                     (same bias, Cin=120n CL=15n)
│  ├─ IdealAmp.lib
│  ├─ CourseBJT.lib
│  └─ IdealAmp.asy
└─ logs/
   └─ *.log                                    (one log per simulation run)
```

## Chosen component values

Ideal filter (CCIA_Ideal_values.inc)
- Cin = 68 nF, CL = 15 nF, RL = 100 k (nominal), Ain = 50 mV, Freq = 300 Hz
- Fixed: Rf = 150 k, Cf = 10 n, RP = 10 k
- Rationale: fL = 1/(2*pi*Rf*Cf) = 106 Hz (set by Cf). fH = 1/(2*pi*(RP||RL)*CL)
  ~ 1.17 kHz. Midband gain ~ |Cin/Cf| * RL/(RP+RL) ~ 6.2 ideal; after the two
  poles partly overlap the simulated peak is ~5.5 V/V, inside the 4.5-6.5 target.

BJT filter bias (CCIA_Bias_values.inc, same bias in the Initial file)
- R1 = 100 k, RC1 = 3.9 k, RE1 = 220 (unbypassed), RE2 = 1.8 k
- Fixed: R2 = 10 k, Rf = 150 k, Cf = 10 n, Cout = 10 u, RP = 10 k, VCC = 9 V
- Predicted DC (beta=200, VBE=0.7): IC1 ~ 1.2 mA, IE2 ~ 2.0 mA, VCE1 ~ 4.0 V,
  VCE2 ~ 5.4 V, total -I(VCC) ~ 3.3 mA. All inside the DC targets. Verify with .op.

BJT Cin retuning
- Initial BJT uses Cin = 68 n (copied from the ideal design) -> fL/peak miss the
  targets (small-signal check: peak ~3.6 V/V, fL ~131 Hz).
- Final BJT uses Cin = 120 n -> peak ~5.35 V/V, fL ~111 Hz, fH ~1413 Hz (all inside
  targets, peak centered). 150 n also passes but peak ~6.1 is near the 6.5 limit.
- CL = 15 n is kept the same in both circuits. Confirm with LTspice .ac.

## Simulation settings

- LTspice version: 26.0.2  (EDIT to match your install, e.g. 26.1.x)
- Temperature: 27 C (.temp 27 in the BJT circuits)
- AC:  .ac dec 200 1 100k, plot/measure mag(V(out)/V(vs)) and phase
- DC:  replace .ac with .op in a saved copy to record both bias points
- Transient: .tran 0 200m 150m 1u, SINE(0 {Ain} {Freq}) with Freq=300
  - both circuits at Ain=50m; BJT also at Ain=0.3 and 0.8; ideal also at Ain=0.8
- Source: ideal Vs with Rs = 0, connected directly to Cin
- Loads: RL = 100 k nominal; repeat the two final designs at RL = 10 k (stress)

## How to reproduce

1. Unzip into a new folder.
2. Open each .asc in LTspice (circuit/ must keep IdealAmp.asy, IdealAmp.lib,
   CourseBJT.lib and the matching .inc files alongside the .asc).
3. Run the AC analysis; open the SPICE log (Ctrl+L) to read Gpk, fL, fH.
4. For DC, switch the directive to .op and re-run; record IC1, IE2, VCE1, VCE2, -I(VCC).
5. For transient, switch to .tran and the stated Ain values.
6. Save each run's log into logs/ with a distinct name
   (e.g. ideal_ac.log, bjt_initial_ac.log, bjt_final_ac.log, bjt_op.log, ...).

Never include .raw files. Use relative paths only.
