* CCIA BJT filter - FINAL values (after Cin retuning).
* Same bias resistors as the initial circuit (DC operating point unchanged).
* Cin increased to 150n to pull the lower edge fL back down into 70-130 Hz,
* because the transistor input resistance (R1||R2||[rpi+(1+b)RE1] ~ 7-8k) is far
* lower than the ideal inverting node, which raised fL in the initial run.
* CL kept the same as the ideal design (15n) so both circuits share CL.
* NOTE: 150n is the starting pick; confirm fL in LTspice .ac and, if fL is still
* above 130 Hz or below 70 Hz, try 120n/100n and re-run.
.param R1=100k RC1=3.9k RE1=220 RE2=1.8k Cin=150n CL=15n RL=100k Ain=50m Freq=300
