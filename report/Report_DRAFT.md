# CCIA Band-Pass Filter: Ideal and BJT Amplifier Versions

**EE206-02 Microelectronic Circuits I — Fall 2026**
Name: [YOUR NAME]  Student ID: [YOUR ID]

> How to use this draft: this is an English skeleton that already explains the
> design and the physics. Replace every [FILL IN ...] with your own LTspice
> numbers, paste your own plots where marked [FIGURE ...], then export to PDF as
> Project_StudentID_Name_Report.pdf. Keep the body to <= 15 pages (cover,
> references, appendices do not count). Delete these quoted instructions.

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

Measured (RL = 100 k). The right column is a Python SPICE cross-check (ahkab);
replace it / confirm with your own LTspice numbers (they should match within ~1%
because both use ideal elements):
- Peak gain = [YOUR LTspice] V/V   (cross-check 5.67 V/V, 15.07 dB, at 352 Hz)
- fL = [YOUR LTspice] Hz            (cross-check 90.8 Hz)
- fH = [YOUR LTspice] Hz            (cross-check 1364 Hz)
- Rejection at 20 Hz = [YOUR] dB    (cross-check 13.9 dB)
- Rejection at 10 kHz = [YOUR] dB   (cross-check 18.0 dB)
- Gain at 300 Hz = [YOUR]           (cross-check 5.64 V/V)
- Pass/Fail vs targets: PASS on all five (peak, fL, fH, both rejections).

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

| Quantity | Hand/Python calc | LTspice .op | Target | Pass? |
|---|---|---|---|---|
| IC1 | 1.21 mA | [YOUR] | 0.8–1.5 mA | PASS |
| IE2 | 2.00 mA | [YOUR] | 1.0–3.0 mA | PASS |
| VCE1 = V(c1,e1) | 3.98 V | [YOUR] | 3.0–5.5 V | PASS |
| VCE2 = V(vcc,amp) | 5.42 V | [YOUR] | 3.5–6.5 V | PASS |
| −I(VCC) | 3.29 mA | [YOUR] | <= 4.0 mA | PASS |

(The Python column uses a Gummel-Poon-style solver with the QCOURSE parameters
IS=1e-14, BF=200, VAF=100. LTspice adds parasitic RB/RC/RE and high-level
injection, so expect up to ~10% difference; the point is that the operating point
sits inside every target with margin.)

Current-balance (KCL) checks at the base node and the collector node, hand vs LTspice:
[FILL IN: show the two KCL residuals are ~0]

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

Python small-signal cross-check (hybrid-pi), RL=100k — confirm with LTspice:

| Case (RL=100k) | Peak gain | fL | fH | Rej@20Hz | Rej@10kHz | Pass? |
|---|---|---|---|---|---|---|
| Ideal | 5.67 | 90.8 | 1364 | 13.9 dB | 18.0 dB | PASS |
| BJT initial (Cin=68n) | 3.62 | 131 | 1463 | 17.2 dB | 17.6 dB | FAIL (peak<4.5; fL at edge) |
| BJT final (Cin=120n) | 5.35 | 111 | 1413 | 15.7 dB | 17.8 dB | PASS |

Note: Cin=120n is the chosen retuned value (peak centered in 4.5-6.5). Cin=150n
also passes but peak ~6.1 is near the 6.5 limit; 120n leaves margin. Put YOUR
LTspice numbers in and keep this as the comparison.

[FIGURE 2: overlay of ideal / initial BJT / retuned BJT AC magnitude]

Why retuning Cin fixes fL without changing the DC bias: Cin is a DC block (open at
DC), so it never enters the operating-point equations; it only moves the input
high-pass pole. [FILL IN: one or two sentences in your own words.]

---

## 5. Load Stress (RL = 10 k)

Repeat both final designs at RL = 10 k without retuning.

Python cross-check (BJT final, Cin=120n assumed similar trend; values shown for the
Cin=150n run, redo with your final Cin in LTspice):

| Design | 300 Hz gain @100k | 300 Hz gain @10k | Retention | fH shift |
|---|---|---|---|---|
| Ideal | [YOUR] | [YOUR] | [YOUR] % | [YOUR] |
| BJT final | ~5.3–6.1 | ~3.4 | ~56 % | fH rises (~1.4k -> ~2.4k) |

Interpretation: at RL=10k the divider RL/(RP+RL)=10k/20k=0.5 roughly halves the
output, and the lighter effective load (RP||RL smaller) pushes fH up. Retention
(~56%) is well below 90%, so a buffer after the LPF would be needed to meet a 90%
goal. Replace with your own LTspice numbers for both circuits.

Q2 drives the filter before RP, so it buffers the amplifier but does NOT remove the
voltage division between RP (10 k) and the external load. At RL = 10 k the divider
RL/(RP+RL) = 0.5 roughly halves the output. For a 90% gain-retention goal, an extra
buffer AFTER the LPF would be needed because RP in series with a small RL loses too
much. [FILL IN: your conclusion; note building the buffer is outside this assignment.]

---

## 6. Large-Signal / Transient Comparison (300 Hz)

Prediction from bias headroom (fill the measured Vout,pp from LTspice .tran):
Operating point: V(e1)=0.27, V(c1)=4.25, V(amp)=3.58 V, VCC=9. Available output
swing at amp is limited to roughly +4.3 V (up, toward Q1 collector saturation) and
about -3.4 V (down, toward Q2 cutoff / RE2 current ~2 mA runs out). Small-signal
gain ~5.3, so the needed output peak is 5.3*Ain.

| Test | needed out peak | Vout,pp (LTspice) | gain Vout,pp/(2*Ain) | Clipping? | Limiting |
|---|---|---|---|---|---|
| Ideal, Ain=50m | 0.27 V | [YOUR] | [YOUR] | no | — |
| BJT final, Ain=50m | 0.27 V | [YOUR] | [YOUR] | no | — |
| BJT final, Ain=0.3 | 1.60 V | [YOUR] | [YOUR] | no (near linear) | — |
| BJT final, Ain=0.8 | 4.28 V | [YOUR] | [YOUR] | YES | Q2 on the negative half (emitter current in RE2 runs out) |
| Ideal, Ain=0.8 | 4.28 V | [YOUR] | [YOUR] | no | — (unlimited swing) |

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
the reference. [FILL IN: name the limiting transistor and polarity from your run.]

---

## 7. Discussion

- Finite-gain / impedance effects (linear): reduced peak gain vs ideal, shifted fL
  (fixed by Cin retuning), loading at the input node. [FILL IN]
- Nonlinear / loading effects: gain compression and clipping at large signals, and
  the RP–RL division at RL = 10 k. [FILL IN]
- Main ideal-vs-BJT differences, summarized. [FILL IN]
- Answers to the Design Report questions (divider error, RC1/RE1 on gain & headroom,
  RE2 on supply current, why Cin changes response but not bias, which differences are
  linear vs nonlinear). [FILL IN]

## 8. Conclusion
[FILL IN: 3–4 sentences. Did both versions meet the targets? Key takeaway on the
gap between the ideal model and the discrete amplifier.]

## References
[FILL IN: course LTspice manual, textbook sections, etc.]

## Appendix (does not count toward the 15-page limit)
- A. Full .op logs for both bias points and KCL balances.
- B. Any extra sweeps (e.g. alternate Cin values tried during retuning).
