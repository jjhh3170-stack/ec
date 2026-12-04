Project
Single-input CCIA: ideal and BJT amplifier versions
TWO REQUIRED VERSIONS: complete the ideal-amplifier filter AND the BJT-amplifier filter.
Replace the ideal amplifier with the divider-biased CE-CC amplifier, retain the filter
structure, and retune Cin. Compare both versions in one report and include both in the ZIP.
Revision 19 November 2026: an ideal source with Rs=0 and RE1 limited to 220/270 ohms.
Connect Vs directly to Cin. Do not add source resistance. Use the supplied CourseBJT.lib.
Draw the schematics yourself, as required by the project slides.
This starter supplies the model, symbol, and values files in circuit/. It intentionally
contains no completed .asc files, report, or simulation logs. Create these yourself.
Save your three circuits as CCIA_Ideal.asc, CCIA_BJT_Initial.asc, and CCIA_BJT_Final.asc.
Keep their model, symbol, and values files in the same circuit/ folder.
Initial values deliberately miss the final specification. The slides define the assignment.

DEVICE PLACEMENT AND MODEL SETUP
- First save your schematic in circuit/, beside IdealAmp.asy and the two .lib files.
- Q1/Q2: place npn symbols. Ctrl+right-click each and set Value to QCOURSE.
  Add the directive .include CourseBJT.lib to each BJT schematic.
- U1: open the Component dialog, select Schematic Directory, and place IdealAmp.
  Add .lib IdealAmp.lib. Connect the minus input to inv, the plus input to ground,
  and the output to amp. Use the supplied symbol/model without changing them.
- Include the matching values file in each circuit:
  CCIA_Ideal.asc       : .include CCIA_Ideal_values.inc
  CCIA_BJT_Initial.asc : .include CCIA_Bias_Initial_values.inc
  CCIA_BJT_Final.asc   : .include CCIA_Bias_values.inc
- Set chosen values only in these .inc files with .param lines. Use parameter
  references in the schematic, such as {Cin} and {R1}. Preserve the exact component
  names and node labels shown in the slides. Copy the ideal Cin and CL into the
  initial BJT values file before retuning the final BJT circuit.

ARCHITECTURE AND FIXED CONSTRAINTS
Q1: common-emitter gain stage. Q2: directly coupled emitter follower.
R1 goes from 9 V to Q1 base. R2=10k goes from Q1 base to ground.
Rf=150k and Cf=10n connect from Q2 emitter amp to Q1 base, before Cout and RP.
Rf also carries DC current. Include it in the loaded-divider calculation.
Use the supplied QCOURSE model at 27 C, VCC=9 V,
R2=10k, Rf=150k, Cf=10n,
Cout=10u and RP=10k fixed. Keep RE1 unbypassed and retain the shown connections.
Use RL=100k nominal and 10k for the load stress test. No additional stages or capacitors.
The project is single-input only. No differential circuit or extra output buffer is required.

DESIGN CHOICES
Choose R1 from 82k, 100k, 120k, 150k.
Choose RC1 from 3.3k, 3.9k, 4.7k; RE1 from 220, 270; RE2 from 1.8k, 2.2k, 2.7k.
Ideal circuit Cin: 56n, 68n or 82n. CL: 15n or 18n.
The BJT circuit first copies the ideal circuit Cin and CL. Then choose Cin from 82n, 100n, 120n or 150n.
Use the same final CL in both circuits. Recheck the ideal circuit if CL changes.
The allowed ranges do not make every combination a passing design. Meet both DC and AC targets.

BIAS DESIGN
Predict the DC voltages and currents, then verify with .op. For the first estimate,
assume beta=200 and VBE=0.7 V for both transistors, as stated in the project slides.
At DC: (9-VB1)/R1 + (VE2-VB1)/Rf = VB1/R2 + IB1.
At c1: (9-VC1)/RC1 = IC1 + IB2. Q2 base voltage equals VC1.
IE2 = VE2/RE2 + (VE2-VB1)/Rf. Cout is open at DC.
Targets: IC1=0.8 to 1.5 mA, IE2=1 to 3 mA, VCE1=3 to 5.5 V, VCE2=3.5 to 6.5 V.
Total DC supply current -I(VCC) must be at most 4 mA. Both devices must be forward active.
VCE1=V(c1,e1); VCE2=V(vcc,amp). In LTspice use -Ie(Q2) for the positive emitter-current magnitude.

REQUIRED SIMULATIONS
Bias: replace .ac with .op in a saved copy. Record both transistor bias points and KCL balances.
AC: .ac dec 200 1 100k. Plot V(out)/V(vs) for gain and phase.
Use ideal, initial transistor and retuned transistor at 100k; also both final designs at 10k.
At 300 Hz measure V(c1)/V(base), V(amp)/V(c1), and V(amp)/V(vs).
Transient: .tran 0 200m 150m 1u. Both circuits: Ain=50m, Freq=300.
Also test transistor Ain=0.3 and 0.8, and ideal Ain=0.8. Identify the limiting transistor and polarity.
Pulse tests, ringing analysis, loop-gain measurement, phase margin and compensation design are not student tasks.

IDEAL MODEL
IdealAmp uses A0=1e6 with infinite input resistance and zero output resistance.
It has no bandwidth, rail, slew-rate, current or noise limits.

SUBMISSION
Deadline: December 13th (Sunday), 11:59 pm.
Submit ONE ZIP file to the Project assignment in the e-Campus Assignments tab:
Project_StudentID_Name.zip

Put the English report PDF INSIDE report/ in this ZIP:
Project_StudentID_Name_Report.pdf
The report is at most 15 pages EXCLUDING the cover, references, and appendices.
Do not upload the PDF as a separate submission file.

StudentID is your full student number. Write Name in English with no spaces.
Example: Project_2023123456_HongGildong.zip
Package README.md, report/, circuit/, and logs/ at the ZIP root, as shown below.

REPORT CONTENTS
- Design: name/ID, both final schematics, component choices, and brief ideal-filter
  and transistor-bias calculations.
- DC: operating points, supply current, current-balance checks, and a comparison of
  calculations with LTspice. Confirm the bias targets.
- AC: magnitude/phase plots for ideal, initial BJT, and retuned BJT at 100k, plus both
  final circuits at 10k. Summarize peak gain, fL, fH, rejection, 300 Hz gain, CE/CC
  stage ratios, and nominal pass/fail results. Explain retuning.
- Transient: 300 Hz input/output waveforms for both final circuits at 50m peak,
  BJT at 0.3 and 0.8 V peak, and ideal at 0.8 V peak. Summarize output Vpp and gain
  compression. Use representative internal waveforms to explain clipping/headroom.
- Discussion: loading, the need for a buffer after the LPF, the Design Report
  questions, and the main ideal-versus-BJT differences.
Use your own results with readable axes, units, trace labels, and brief captions.
Include references and follow the specified simulation conditions.

REQUIRED SUBMISSION FOLDER STRUCTURE
```text
Project_StudentID_Name.zip
├─ README.md
├─ report/
│  └─ Project_StudentID_Name_Report.pdf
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
└─ logs/
   └─ *.log
```
Every file shown is required in the final submission. logs/ must hold the .log file
of each simulation run used in your report. Give different runs distinct log names.
Update this README.md to identify your files and simulation settings, including
your LTspice version. Waveform data or plot exports are optional.
Never include .raw files or instructor solutions. Use relative paths, unzip into
a new folder, and run each .asc before uploading. Keep the main figures and
explanations in the report PDF inside the ZIP.

INSTRUCTOR QUALIFICATION
All 1,728 final component/load combinations were screened in LTspice using the Tian probe.
Minimum phase margin: 63.7 degrees. Minimum gain margin: 35.2 dB.
Qualification applies to the supplied model at 27 C and the exact stated connections.
Meet the DC and filter requirements separately. Stability analysis is not a student task.
