#!/usr/bin/env python3
"""Stage ratios at 300 Hz and headroom/clipping prediction for the BJT final circuit."""
import sys, math
sys.path.insert(0,'.pylibs')
import numpy as np
import sim_bjt, bias2

R1,RC1,RE1,RE2=100e3,3.9e3,220,1.8e3
Cin=120e-9; CL=15e-9; RL=100e3

dc,solve_at=sim_bjt.run(R1,RC1,RE1,RE2,Cin,CL,RL,"final")

# Need node voltages at 300 Hz. Rebuild solver returning full node vector.
VT=0.025852
def full_solve(f):
    w=2*math.pi*f
    ic1=dc['IC1']; ic2=dc['IC2']
    gm1=ic1/VT; rpi1=200/gm1; ro1=100/ic1
    gm2=ic2/VT; rpi2=200/gm2; ro2=100/ic2
    R2=10e3; Rf=150e3; Cf=10e-9; Cout=10e-6; RP=10e3
    nodes=['vs','base','c1','e1','amp','nRP','out']; idx={n:i for i,n in enumerate(nodes)}; N=len(nodes)
    Y=np.zeros((N,N),dtype=complex); I=np.zeros(N,dtype=complex)
    def g(a,b,v):
        ia=idx.get(a); ib=idx.get(b)
        if ia is not None: Y[ia,ia]+=v
        if ib is not None: Y[ib,ib]+=v
        if ia is not None and ib is not None: Y[ia,ib]-=v; Y[ib,ia]-=v
    def res(a,b,R): g(a,b,1/R)
    def cap(a,b,C): g(a,b,1j*w*C)
    def gmst(nc,ne,nb,nbe,gm):
        for n,s in [(nc,1),(ne,-1)]:
            if n=='0':continue
            for m,sm in [(nb,1),(nbe,-1)]:
                if m=='0':continue
                Y[idx[n],idx[m]]+=s*sm*gm
    Rs=1e-3; res('vs','0',Rs); I[idx['vs']]+=1/Rs
    cap('vs','base',Cin); res('base','0',R2); res('base','0',R1); res('e1','0',RE1)
    res('0','c1',RC1); res('amp','0',RE2); res('base','amp',Rf); cap('base','amp',Cf)
    cap('amp','nRP',Cout); res('nRP','out',RP); cap('out','0',CL); res('out','0',RL)
    res('base','e1',rpi1); res('c1','e1',ro1); gmst('c1','e1','base','e1',gm1)
    res('c1','amp',rpi2); res('0','amp',ro2); gmst('0','amp','c1','amp',gm2)
    V=np.linalg.solve(Y,I)
    return {n:V[idx[n]] for n in nodes}

import cmath
V=full_solve(300.0)
def ratio(a,b):
    r=V[a]/V[b]; return abs(r), math.degrees(cmath.phase(r))
print("=== Stage ratios at 300 Hz (BJT final, Cin=120n) ===")
for name,(a,b) in [("V(c1)/V(base)",('c1','base')),("V(amp)/V(c1)",('amp','c1')),("V(amp)/V(vs)",('amp','vs')),("V(out)/V(vs)",('out','vs'))]:
    m,p=ratio(a,b); print(f"  {name:16s} mag={m:7.3f}  phase={p:7.1f} deg")

print()
print("=== Headroom / clipping prediction (from DC .op) ===")
# Q1 collector swing: c1 can swing between ~V(e1)+Vce,sat(~0.2) and VCC(9).
# Q2 follower output amp sits at VE2, swings down until Q2 cuts off or RE2 current runs out,
# up until Q1 (driving c1) saturates.
VE1=dc['VE1']; VC1=dc['VC1']; VE2=dc['VE2']
print(f"  V(e1)={VE1:.2f}  V(c1)={VC1:.2f}  V(amp=VE2)={VE2:.2f}  VCC=9")
print(f"  Q1 collector headroom up   = 9 - V(c1) = {9-VC1:.2f} V  (toward cutoff)")
print(f"  Q1 collector headroom down = V(c1) - (V(e1)+0.2) = {VC1-(VE1+0.2):.2f} V (toward sat)")
print(f"  Q2 emitter (amp) sits at {VE2:.2f} V; positive swing limited by Q1 c1 sat,")
print(f"    negative swing limited by Q2 cutoff / RE2 current {VE2/1.8e3*1e3:.2f} mA.")
# Gain ~5.3; at Ain=0.8 the ideal output would be ~0.8*5.3=4.24 Vpeak -> needs >4V swing.
G=5.35
for Ain in [0.05,0.3,0.8]:
    print(f"  Ain={Ain} -> ideal out peak ~ {Ain*G:.2f} V ; "
          f"{'OK' if Ain*G < min(9-VC1, VC1-(VE1+0.2), VE2) else 'CLIPS (exceeds available swing)'}")
