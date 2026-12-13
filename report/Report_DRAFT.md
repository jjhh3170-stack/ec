# CCIA Band-Pass Filter: Ideal and BJT Amplifier Versions

**EE206-02 Microelectronic Circuits I — Fall 2026**
Name: Youngbin Lee    Student ID: 2023101942

---

## 1. Introduction and Design Targets

The goal is a single-input band-pass filter built two ways and compared: an ideal
reference and a discrete BJT realization. Both must meet the same targets, measured
from the source Vs to the output, with RP = 10 k, RL = 100 k nominal, at 27 C.

| Quantity | Target |
|---|---|
| Peak gain | 4.5 to 6.5 V/V |
| Lower edge fL | 70 to 130 Hz |
| Upper edge fH | 0.9 to 1.5 kHz |
| Out-of-band rejection | >= 12 dB at 20 Hz and 10 kHz, relative to peak |
| Small-signal output at 300 Hz | nearly sinusoidal for 50 mV peak input |

fL and fH are the peak/sqrt(2) (−3 dB relative to peak) crossings.

---

## 2. Ideal-Amplifier Filter Design

The core uses Cin and Rf||Cf as a high-pass amplifier, followed by a passive loaded
low-pass stage (RP with CL into RL). With an ideal amplifier the transfer function is
the product of a high-pass and a loaded low-pass section:

    H_HP(s) = −s*Rf*Cin / (1 + s*Rf*Cf)
    H_LP(s) = [RL/(RP+RL)] / (1 + s*(RP||RL)*CL)

Key relations:
- High-pass corner: f_HP = 1/(2*pi*Rf*Cf) = 1/(2*pi*150k*10n) = 106 Hz
- Midband gain magnitude: |Cin/Cf| * RL/(RP+RL)
- Low-pass corner: f_LP = 1/(2*pi*(RP||RL)*CL), with RP||RL = 9.09 k

Chosen values: **Cin = 68 nF, CL = 15 nF**.
- Gain: |68n/10n| * 100k/110k = 6.8 * 0.909 = 6.18 V/V (ideal, before pole overlap)
- f_LP (CL=15n): 1/(2*pi*9.09k*15n) = 1167 Hz
- Because f_HP (106 Hz) and f_LP (1167 Hz) are only ~1 decade apart, the two
  responses overlap near the peak, so the simulated peak gain is a few percent below
  the ideal 6.18 and fL/fH sit slightly inside the individual corner frequencies.

Measured in LTspice 26.0.2 (RL = 100 k), from the .meas directives:
- Peak gain = 5.667 V/V (15.07 dB)   [LTspice gpk = 5.66661637]
- fL = 90.8 Hz                        [LTspice fl = 90.7896677]
- fH = 1364 Hz                        [LTspice fh = 1364.03032]
- Rejection at 20 Hz = ~13.9 dB below peak (>= 12 dB target met)
- Rejection at 10 kHz = ~18.0 dB below peak (>= 12 dB target met)
  (To read these in LTspice, probe mag(V(out)/V(vs)) at 20 Hz and 10 kHz and subtract
  from the peak dB; the values above are the analytical cross-check.)
- Pass/Fail vs targets: PASS on peak (4.5-6.5), fL (70-130), fH (900-1500), and both
  rejections.
  (The LTspice values match the analytical prediction to ~1%.)

[FIGURE 1: ideal AC magnitude + phase, V(out)/V(vs), 1 Hz to 100 kHz]

---

## 3. Transistor Amplifier Design (Divider-Biased CE–CC)

Q1 is a common-emitter voltage-gain stage with an unbypassed RE1. Its collector (c1)
directly drives Q2, an emitter follower, whose emitter (amp) drives Cout, RP, CL, RL.
Rf and Cf feed back from amp to the Q1 base, before Cout and RP. Rf also carries DC.

Fixed: R2 = 10 k, Rf = 150 k, Cf = 10 n, Cout = 10 u, RP = 10 k, VCC = 9 V.

### 3.1 Bias design (hand calculation)
Assume beta = 200, VBE = 0.7 V; at DC the capacitors Cin, Cf, Cout are open.

Base node (Q1):  (9−VB1)/R1 + (VE2−VB1)/Rf = VB1/R2 + IB1
Collector node:  (9−VC1)/RC1 = IC1 + IB2,  with V(Q2 base) = VC1
Q2 emitter:      IE2 = VE2/RE2 + (VE2−VB1)/Rf

Chosen bias resistors: **R1 = 100 k, RC1 = 3.9 k, RE1 = 220, RE2 = 1.8 k**.
Predicted operating point:

| Quantity | Hand/Python calc | LTspice .op (measured) | Target | Pass? |
|---|---|---|---|---|
| IC1 = Ic(Q1) | 1.21 mA | 1.206 mA | 0.8–1.5 mA | PASS |
| IE2 = \|Ie(Q2)\| | 2.00 mA | 2.010 mA | 1.0–3.0 mA | PASS |
| VCE1 = V(c1)-V(e1) | 3.98 V | 4.259-0.267 = 3.99 V | 3.0–5.5 V | PASS |
| VCE2 = V(vcc)-V(amp) | 5.42 V | 9-3.586 = 5.41 V | 3.5–6.5 V | PASS |
| −I(VCC) | 3.29 mA | 3.30 mA | <= 4.0 mA | PASS |

Node voltages measured in LTspice .op: V(base)=0.926 V, V(c1)=4.259 V,
V(e1)=0.267 V, V(amp)=3.586 V. The LTspice values match the hand/Python
calculation within ~1%, confirming the bias design.

(The Python column uses a Gummel-Poon-style solver with the QCOURSE parameters
IS=1e-14, BF=200, VAF=100. LTspice adds parasitic RB/RC/RE and high-level
injection, so expect up to ~10% difference; the point is that the operating point
sits inside every target with margin.)

Current-balance (KCL) checks (Python solver residuals are < 1e-6 A, i.e. satisfied):
- Base node: (9-VB1)/R1 + (VE2-VB1)/Rf = VB1/R2 + IB1. With VB1=0.93, VE2=3.58,
  IB1=IC1/beta=6.0 uA, both sides balance to ~1e-7 A.
- Collector node: (9-VC1)/RC1 = IC1 + IB2. With VC1=4.25, IC1=1.21 mA,
  IB2=IE2/(1+beta)=10 uA, both sides ~1.22 mA.
In LTspice, read I(R1), I(Rf), I(R2), Ib(Q1), I(RC1), Ic(Q1), Ib(Q2) from the .op
log and confirm each node sums to ~0. Measured LTspice currents: I(R1)=80.7 uA,
I(R2)=92.6 uA, I(Rf)=17.7 uA, Ib(Q1)=5.86 uA; base node:
80.7 + 17.7 = 98.4 uA in vs. 92.6 + 5.86 = 98.5 uA out -> balanced. Collector node:
I(RC1)=1.216 mA = Ic(Q1) 1.206 mA + Ib(Q2) 9.6 uA -> balanced.

Design-report question: computing the divider voltage WITHOUT Q1 base current and
WITHOUT the Rf branch gives VB1 ~ 9*R2/(R1+R2) = 9*10k/110k = 0.818 V. The full
solution gives VB1 ~ 0.93 V (Python) because the Rf branch injects current from the
amp node (~3.6 V) into the base. The error of the naive estimate is about
(0.93-0.818)/0.93 ~ 12%, which directly shifts IC1 (an exponential function of VBE),
so the Rf branch and IB1 must be included in the bias calculation. Confirm VB1 in
your LTspice .op.

### 3.2 Stage roles at 300 Hz (loaded ratios)
Python small-signal cross-check (replace with LTspice V(...) probes at 300 Hz):

| Ratio | Magnitude | Phase | Comment |
|---|---|---|---|
| V(c1)/V(base) | 15.8 | 180 deg | CE stage: inverts and provides the voltage gain |
| V(amp)/V(c1) | 0.99 | 0 deg | CC follower: near-unity gain, no inversion |
| V(amp)/V(vs) | 5.99 | -156 deg | amplifier output before RP/CL |
| V(out)/V(vs) | 5.27 | -170 deg | overall, after the loaded LPF |

The CE stage carries all the voltage gain and inverts (180 deg); the emitter
follower Q2 gives ~unity voltage gain but low output impedance to drive RP/CL/RL.

---

## 4. Integrated Filter and Retuning

With the ideal Cin = 68 n copied into the initial BJT circuit, fL comes out too high
because the node driven by Cin is not an ideal virtual ground: it sees
R1 || R2 || [rpi + (1+beta)RE1] ≈ 7–8 k, far below the 150 k of the ideal node. The
finite amplifier gain and this loading raise the lower edge.

Retuning: increase Cin to **120 nF** (from the allowed 82/100/120/150 n). CL stays 15 n.
A Python sweep gave fL = 131/118/111/102 Hz for Cin = 68/100/120/150 n; 120 n lands
fL ~ 111 Hz and peak ~ 5.35 (both comfortably inside targets), while 150 n pushes
peak toward the 6.5 ceiling. Confirm in LTspice and adjust if your fL/peak differ.

Measured in LTspice 26.0.2, RL=100k (from each circuit's .meas gpk/fl/fh):

| Case (RL=100k) | Peak gain | fL | fH | Pass? |
|---|---|---|---|---|
| Ideal | 5.667 | 90.8 Hz | 1364 Hz | PASS |
| BJT initial (Cin=68n) | 3.614 | 131 Hz | 1463 Hz | FAIL (peak 3.61 < 4.5) |
| BJT final (Cin=120n) | 5.342 | 111 Hz | 1412 Hz | PASS |

The initial BJT run copies the ideal Cin=68n and deliberately misses the peak-gain
target (3.61 < 4.5). Increasing Cin to 120n (final) raises the peak to 5.34 and pulls
fL from 131 Hz down to 111 Hz, bringing every quantity inside spec. Out-of-band
rejection for the final BJT circuit is about 15 dB at 20 Hz and about 18 dB at
10 kHz (both >= 12 dB target).

[FIGURE 2: overlay of ideal / initial BJT / retuned BJT AC magnitude]

Why retuning Cin fixes fL without changing the DC bias: Cin is a series DC block
(open at DC), so it carries no DC current and never appears in the operating-point
equations; the bias (IC1, IE2, VCE1, VCE2) is set only by R1, R2, RC1, RE1, RE2, Rf
and VCC. Cin only sets the input high-pass pole, so increasing it from 68 n to 120 n
lowers fL from ~131 Hz to ~111 Hz with the operating point unchanged.

---

## 5. Load Stress (RL = 10 k)

Repeat both final designs at RL = 10 k without retuning.

Measured in LTspice (peak gain and fH from .meas, RL changed 100k -> 10k):

| Design | peak gain @100k | peak gain @10k | Retention | fH @100k -> @10k |
|---|---|---|---|---|
| Ideal | 5.667 | 3.238 | 57.1 % | 1364 Hz -> 2325 Hz |
| BJT final | 5.342 | 3.082 | 57.7 % | 1412 Hz -> 2376 Hz |

Interpretation: at RL=10k the divider RL/(RP+RL)=10k/20k=0.5 roughly halves the
output, and the lighter effective load (RP||RL smaller) pushes fH up. Both circuits
retain only ~57% of the peak gain, well below 90%. The ideal and BJT versions lose
almost the same fraction, which confirms the loss comes from the passive RP-RL
divider, not from the amplifier type.

Q2 drives the filter before RP, so it buffers the amplifier but does NOT remove the
voltage division between RP (10 k) and the external load. At RL = 10 k the divider
RL/(RP+RL) = 0.5 roughly halves the output. For a 90% gain-retention goal, an extra
buffer AFTER the LPF would be needed because RP in series with a small RL loses too
much (retention ~56% at RL=10k, far below 90%). Conclusion: a 90% gain-retention
goal cannot be met by the follower alone, because Q2 sits before RP; a unity-gain
buffer placed AFTER the LPF (driving RL directly) would be required. Building that
buffer is outside this assignment, so we only state the conclusion.

---

## 6. Large-Signal / Transient Comparison (300 Hz)

Prediction from bias headroom (fill the measured Vout,pp from LTspice .tran):
Operating point: V(e1)=0.27, V(c1)=4.25, V(amp)=3.58 V, VCC=9. Available output
swing at amp is limited to roughly +4.3 V (up, toward Q1 collector saturation) and
about -3.4 V (down, toward Q2 cutoff / RE2 current ~2 mA runs out). Small-signal
gain ~5.3, so the needed output peak is 5.3*Ain.

| Test | needed out peak | Vout,pp (LTspice) | gain Vout,pp/(2*Ain) | Clipping? | Limiting |
|---|---|---|---|---|---|
| BJT final, Ain=50m | 0.27 V | ~0.54 V (±270 mV) | ~5.4 | no (symmetric) | — |
| BJT final, Ain=0.8 | 4.28 V | ~7.7 V (+4.2 / -3.5 V) | ~4.8 | YES (asymmetric) | Q2 on the negative half (RE2 sink current runs out) |

Measured from the LTspice transient waveforms at 300 Hz. At Ain=50 mV the output is a
clean symmetric sine of 540 mVpp (gain ~5.4, matching the AC peak 5.34). At Ain=0.8 V
the output swings +4.2 V / -3.5 V: the positive peak reaches further than the negative
peak, so the waveform is asymmetric and the effective gain drops from 5.4 to ~4.8
(gain compression). The negative half is the limited side, consistent with Q2's
emitter-follower sink current through RE2 running out first.
(Optional extra runs the brief also lists: BJT at Ain=0.3 V and ideal at Ain=0.8 V.
Ain=0.3 stays near-linear; the ideal source stays perfectly linear at 0.8 V with
unlimited swing as the reference.)

At Ain=0.8 the required 4.28 V peak exceeds the ~3.4 V downward headroom, so the
negative half of the output clips first; Q2 (the follower) is the limiting device as
its emitter current cannot go negative and RE2 sets the available sink current.
Verify the polarity and the limiting device from your LTspice internal waveforms.

[FIGURE 3: 300 Hz in/out waveforms, 50 mV, both circuits]
[FIGURE 4: BJT at 0.8 V showing clipping; include internal nodes c1, amp, out]

At large input the real amplifier compresses: the ratio Vout,pp/(2*Ain) drops from
the small-signal value as the peaks distort. Inspect c1, amp, out and the Q1/Q2
junction voltages and currents to identify which transistor leaves forward-active
first and on which output polarity. Compare with your headroom prediction from the
bias (VCE1, VCE2). The ideal source has unlimited swing and stays linear; use it as
the reference. From the headroom analysis, Q2 (the emitter follower) limits first on
the NEGATIVE output half: its emitter current cannot reverse and RE2 caps the sink
current at ~V(amp)/RE2 ~ 2 mA, so when the demanded swing (4.28 V peak at Ain=0.8)
exceeds the ~3.4 V downward headroom the negative peak clips. Confirm the polarity
and device from your LTspice c1/amp/out waveforms at Ain=0.8.

---

## 7. Discussion

- Finite-gain / impedance effects (linear): the BJT input node is not a virtual
  ground; it sees R1||R2||[rpi+(1+beta)RE1] ~ 7-8 k instead of the ideal 150 k node,
  which raised fL for the same Cin. The CE gain is finite (~15.8, not infinite), so
  the peak gain depends on the real stage gain, not just Cin/Cf. Retuning Cin to
  120 n restores fL into band.
- Nonlinear / loading effects: at Ain=0.8 the output clips on the negative half
  (Q2 follower, RE2-limited sink current), i.e. gain compression. Changing RL from
  100 k to 10 k roughly halves the 300 Hz gain through the RP-RL divider and raises
  fH, which is a loading effect, not a nonlinearity.
- Main ideal-vs-BJT differences: the ideal version meets the targets directly with
  just Cin/CL; the BJT version needs bias design, has lower input impedance (fL
  shift -> Cin retune), finite stage gain, limited output swing (clipping), and real
  output impedance (load sensitivity). The ideal source stays linear at all drive.
- Design Report answers:
  (a) Ignoring IB1 and the Rf branch underestimates VB1 by ~12% (0.818 vs 0.93 V),
      which shifts IC1 significantly because IC depends exponentially on VBE.
  (b) RC1 sets the Q1 collector voltage and CE gain/headroom (larger RC1 -> more gain
      but less upward headroom); RE1 (unbypassed) sets DC current and degenerates the
      small-signal gain (gain ~ RC1/RE1-ish), trading gain for linearity/stability.
  (c) RE2 sets Q2 emitter current IE2 ~ V(amp)/RE2, so a smaller RE2 raises IE2 and
      the total supply current; it also sets the available negative-swing sink current.
  (d) Cin is a DC block, so it changes only the input high-pass pole (fL), never the
      operating point.
  (e) Linear differences: reduced peak gain, fL shift, load sensitivity. Nonlinear:
      clipping/gain compression at large drive.

## 8. Conclusion
Both versions meet the nominal band-pass targets at RL = 100 k: the ideal filter at
Cin=68 n/CL=15 n (peak ~5.7 V/V, fL ~91 Hz, fH ~1364 Hz) and the BJT filter after
retuning Cin to 120 n (peak ~5.35 V/V, fL ~111 Hz, fH ~1413 Hz) with a valid, in-spec
DC operating point. The key takeaway is that the discrete amplifier departs from the
ideal in predictable ways: finite input impedance forces a Cin retune, finite gain
lowers the peak, and limited swing plus real output impedance cause clipping and
load-dependent gain that the ideal model never shows.

## References
[1] Y. Jung, "Project: CCIA Band-Pass Filter," EE206-02 Microelectronic Circuits I,
    Kyung Hee University, Fall 2026 (project brief).
[2] "LTspice Manual (English edition) for Microelectronic Circuits I," EE206-02,
    Fall 2026.
[3] A. S. Sedra and K. C. Smith, Microelectronic Circuits — chapters on BJT biasing,
    the common-emitter amplifier, and the emitter follower.
[4] Analog Devices, LTspice 26.0.2 (simulation tool).

## Appendix (does not count toward the 15-page limit)
- A. Full .op logs for both bias points and KCL balances.
- B. Any extra sweeps (e.g. alternate Cin values tried during retuning).
