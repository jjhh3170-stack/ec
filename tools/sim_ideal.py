#!/usr/bin/env python3
"""
Ideal CCIA band-pass filter, simulated with ahkab (verified SPICE solver).
Topology:
  vs --Cin--> inv  (U1 - input)
  U1 + input = gnd
  U1 out = amp,  gain A0=1e6 via VCVS (amp = 1e6*(noninv - inv) = 1e6*(0 - V(inv)))
  Rf: inv-amp ; Cf: inv-amp (parallel feedback)
  amp --RP-- out ; CL: out-gnd ; RL: out-gnd
Values: Cin=68n, CL=15n, Rf=150k, Cf=10n, RP=10k, RL=100k
Measure H = V(out)/V(vs) over 1 Hz..100 kHz. Report peak gain, fL, fH, rejection.
"""
import sys
sys.path.insert(0, '.pylibs')
import numpy as np
from ahkab import circuit, ahkab

Cin=68e-9; CL=15e-9; Rf=150e3; Cf=10e-9; RP=10e3; RL=100e3; A0=1e6

c = circuit.Circuit('ideal_ccia')
gnd = c.get_ground_node()
# nodes: vs, inv, amp, out
c.add_vsource('V1', 'vs', gnd, dc_value=0, ac_value=1.0)
c.add_capacitor('Cin', 'vs', 'inv', Cin)
# feedback Rf || Cf between inv and amp
c.add_resistor('Rf', 'inv', 'amp', Rf)
c.add_capacitor('Cf', 'inv', 'amp', Cf)
# ideal amp: VCVS  amp = A0*(V(gnd)-V(inv)) = -A0*V(inv)
# ahkab add_vcvs(name, n1, n2, sn1, sn2, value): V(n1)-V(n2) = value*(V(sn1)-V(sn2))
c.add_vcvs('E1', 'amp', gnd, gnd, 'inv', A0)
# passive loaded LPF
c.add_resistor('RP', 'amp', 'out', RP)
c.add_capacitor('CL', 'out', gnd, CL)
c.add_resistor('RL', 'out', gnd, RL)

ac = ahkab.new_ac(start=1, stop=100e3, points=2000, sweep_type='LOG')
r = ahkab.run(c, ac)['ac']

f = np.array(r['f'])
vout = np.array(r['Vout'])
vvs  = np.array(r['Vvs'])
H = vout/vvs
mag = np.abs(H)

peak = mag.max()
ipk = mag.argmax()
fpeak = f[ipk]
thr = peak/np.sqrt(2)

# fL: lower crossing (rising edge below peak)
fL=None
for i in range(1,ipk+1):
    if mag[i-1] < thr <= mag[i]:
        # log-interp
        fL = f[i-1]*(f[i]/f[i-1])**((thr-mag[i-1])/(mag[i]-mag[i-1]))
        break
# fH: upper crossing (falling edge after peak)
fH=None
for i in range(ipk+1,len(f)):
    if mag[i-1] >= thr > mag[i]:
        fH = f[i-1]*(f[i]/f[i-1])**((thr-mag[i-1])/(mag[i]-mag[i-1]))
        break

def gat(freq):
    j = np.argmin(np.abs(f-freq))
    return mag[j]

g20 = gat(20.0); g10k = gat(10e3); g300 = gat(300.0)
import math
def db(x): return 20*math.log10(x) if x>0 else float('-inf')

print("=== IDEAL CCIA (ahkab) ===")
print(f"Cin=68n CL=15n  Rf=150k Cf=10n RP=10k RL=100k")
print(f"peak gain      = {peak:.3f} V/V  ({db(peak):.2f} dB) at {fpeak:.1f} Hz")
print(f"fL (-3dB rel)  = {fL:.1f} Hz" if fL else "fL not found")
print(f"fH (-3dB rel)  = {fH:.1f} Hz" if fH else "fH not found")
print(f"gain @20 Hz    = {g20:.4f} V/V -> rejection {db(peak)-db(g20):.2f} dB below peak")
print(f"gain @10 kHz   = {g10k:.4f} V/V -> rejection {db(peak)-db(g10k):.2f} dB below peak")
print(f"gain @300 Hz   = {g300:.3f} V/V ({db(g300):.2f} dB)")
print()
print("Targets: peak 4.5-6.5 | fL 70-130 | fH 900-1500 | rej>=12dB@20Hz&10kHz")
ok_pk = 4.5<=peak<=6.5
ok_fl = fL and 70<=fL<=130
ok_fh = fH and 900<=fH<=1500
ok_r20 = (db(peak)-db(g20))>=12
ok_r10k= (db(peak)-db(g10k))>=12
print(f"PASS? peak={ok_pk} fL={ok_fl} fH={ok_fh} rej20={ok_r20} rej10k={ok_r10k}")
