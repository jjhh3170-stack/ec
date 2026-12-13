* CCIA BJT filter - FINAL values (after Cin retuning).
* Same bias resistors as the initial circuit (DC operating point unchanged).
* Cin increased from 68n (ideal copy) to 120n to pull the lower edge fL back down
* into 70-130 Hz, because the transistor input resistance
* (R1||R2||[rpi+(1+b)RE1] ~ 7-8k) is far lower than the ideal inverting node,
* which raised fL in the initial run.
* CL kept the same as the ideal design (15n) so both circuits share CL.
* Python small-signal check (hybrid-pi): Cin=120n -> peak~5.35 V/V, fL~111 Hz,
* fH~1413 Hz (all inside targets, peak centered). 150n also passes but peak~6.1
* sits near the 6.5 upper limit, so 120n is the safer pick. Confirm in LTspice .ac.
.param R1=100k RC1=3.9k RE1=220 RE2=1.8k Cin=120n CL=15n RL=100k Ain=50m Freq=300
