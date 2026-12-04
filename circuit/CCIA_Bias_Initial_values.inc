* CCIA BJT filter - INITIAL values (before Cin retuning).
* Bias resistors chosen from the allowed sets (screened for DC targets).
* Cin and CL are COPIED FROM THE IDEAL circuit here (Cin=68n, CL=15n),
* so this initial BJT run deliberately shows the filter BEFORE retuning:
* the low input impedance of the transistor stage pushes fL too high.
* Predicted DC (hand calc, beta=200, VBE=0.7): IC1~1.2mA, IE2~2.0mA,
* VCE1~4.0V, VCE2~5.4V, -I(VCC)~3.3mA.  Verify with .op in LTspice.
.param R1=100k RC1=3.9k RE1=220 RE2=1.8k Cin=68n CL=15n RL=100k Ain=50m Freq=300
