* CCIA Ideal-amplifier filter - chosen values.
* Cin sets midband gain (|Cin/Cf|); CL sets the loaded LPF corner fH.
* Rf=150k, Cf=10n, RP=10k are fixed in the schematic.
* Design: fL = 1/(2*pi*Rf*Cf) = 106 Hz (set by Cf, in 70-130 Hz window)
*         fH = 1/(2*pi*(RP||RL)*CL); CL=15n -> ~1.17 kHz (in 0.9-1.5 kHz window)
*         peak gain ~ |Cin/Cf| * RL/(RP+RL); Cin=68n -> ~6.2 ideal, ~5.5 after pole overlap.
.param Cin=68n CL=15n RL=100k Ain=50m Freq=300
