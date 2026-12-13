#!/usr/bin/env python3
"""
BJT CCIA band-pass filter: DC operating point + small-signal AC frequency response.
Uses the Gummel-Poon-ish DC solver (from bias2) for the operating point, then builds
a linearized small-signal model (hybrid-pi) and solves the AC transfer V(out)/V(vs)
with a nodal MNA sweep in Python. QCOURSE: IS=1e-14 BF=200 VAF=100.

Topology (AC, caps = impedance 1/(jwC)):
  vs --Cin-- base
  R1: vcc(ac gnd)-base   R2: base-gnd
  Q1: base,c1,e1   RE1: e1-gnd   RC1: vcc(ac gnd)-c1
  Q2: base=c1, coll=vcc(ac gnd), emit=amp   RE2: amp-gnd
  Rf: base-amp   Cf: base-amp
  Cout: amp-nRP ; RP: nRP-out ; CL: out-gnd ; RL: out-gnd
Small-signal BJT (hybrid-pi): gm=IC/VT, rpi=beta/gm, ro=VAF/IC.
"""
import sys, math, cmath
sys.path.insert(0,'.pylibs')
import bias2  # reuse DC solver

VT=0.025852
def hybrid_pi(ic):
    gm=ic/VT; rpi=200.0/gm; ro=(100.0)/ic
    return gm,rpi,ro

def run(R1,RC1,RE1,RE2,Cin,CL, RL=100e3, label=""):
    dc=bias2.solve(R1,RC1,RE1,RE2)
    ic1=dc['IC1']; ic2=dc['IC2']
    gm1,rpi1,ro1=hybrid_pi(ic1)
    gm2,rpi2,ro2=hybrid_pi(ic2)
    # fixed
    R2=10e3; Rf=150e3; Cf=10e-9; Cout=10e-6; RP=10e3; VCC_ac=0.0
    # Node list (ac ground = 0): vs, base, c1, e1, amp, nRP, out
    # plus internal: Q1 base-emitter across rpi uses (base,e1); Q2 (c1,amp)
    nodes=['vs','base','c1','e1','amp','nRP','out']
    idx={n:i for i,n in enumerate(nodes)}
    N=len(nodes)
    def solve_at(f):
        w=2*math.pi*f
        import numpy as np
        Y=np.zeros((N,N),dtype=complex)
        I=np.zeros(N,dtype=complex)
        def g(a,b,val):
            ia=idx[a] if a!='0' else None
            ib=idx[b] if b!='0' else None
            if ia is not None: Y[ia,ia]+=val
            if ib is not None: Y[ib,ib]+=val
            if ia is not None and ib is not None:
                Y[ia,ib]-=val; Y[ib,ia]-=val
        def cap(a,b,C): g(a,b,1j*w*C)
        def res(a,b,R): g(a,b,1.0/R)
        # source: ideal V=1 at vs -> enforce by large conductance to a fixed node later;
        # use MNA with voltage source via Norton: treat vs as known. We'll fix V(vs)=1.
        # Simpler: add source resistor tiny Rs to drive vs. Use Rs=1e-3 from a 1V behind it.
        Rs=1e-3
        # current source into vs node of 1/Rs (Norton of 1V with Rs)
        res('vs','0',Rs); I[idx['vs']]+=1.0/Rs
        # passives
        cap('vs','base',Cin)
        res('base','0',R2)
        res('base','0',R1)   # R1 to vcc(ac gnd)=0
        res('e1','0',RE1)
        res('0','c1',RC1)    # RC1 to vcc=0
        res('amp','0',RE2)
        res('base','amp',Rf)
        cap('base','amp',Cf)
        cap('amp','nRP',Cout)
        res('nRP','out',RP)
        cap('out','0',CL)
        res('out','0',RL)
        # Q1 hybrid-pi: rpi between base-e1; gm*vbe from c1->e1; ro c1-e1
        res('base','e1',rpi1)
        res('c1','e1',ro1)
        # VCCS: I(c1->e1) = gm1*(V(base)-V(e1))
        gm_stamp(Y,idx,'c1','e1','base','e1',gm1)
        # Q2 hybrid-pi: rpi between c1(base of Q2)-amp ; gm from vcc(0)->amp ; ro vcc(0)-amp
        res('c1','amp',rpi2)
        res('0','amp',ro2)
        gm_stamp(Y,idx,'0','amp','c1','amp',gm2)
        V=np.linalg.solve(Y,I)
        return V[idx['out']], V[idx['vs']]
    return dc, solve_at

def gm_stamp(Y,idx,nc,ne,nb,nbe,gm):
    # current from nc to ne = gm*(V(nb)-V(nbe)); '0' = ground (skip rows/cols)
    for (n,s) in [(nc,+1),(ne,-1)]:
        if n=='0': continue
        for (m,sm) in [(nb,+1),(nbe,-1)]:
            if m=='0': continue
            Y[idx[n],idx[m]]+=s*sm*gm

def analyze(R1,RC1,RE1,RE2,Cin,CL,RL,label):
    import numpy as np
    dc,solve_at=run(R1,RC1,RE1,RE2,Cin,CL,RL,label)
    fs=np.logspace(0,5,1500)
    mag=[]
    for f in fs:
        vout,vvs=solve_at(f)
        mag.append(abs(vout/vvs))
    mag=np.array(mag)
    peak=mag.max(); ipk=mag.argmax(); fpk=fs[ipk]; thr=peak/math.sqrt(2)
    fL=fH=None
    for i in range(1,ipk+1):
        if mag[i-1]<thr<=mag[i]:
            fL=fs[i-1]*(fs[i]/fs[i-1])**((thr-mag[i-1])/(mag[i]-mag[i-1]));break
    for i in range(ipk+1,len(fs)):
        if mag[i-1]>=thr>mag[i]:
            fH=fs[i-1]*(fs[i]/fs[i-1])**((thr-mag[i-1])/(mag[i]-mag[i-1]));break
    def gat(fr):
        j=np.argmin(np.abs(fs-fr));return mag[j]
    def db(x):return 20*math.log10(x) if x>0 else -999
    print(f"=== BJT {label}  (RL={RL/1e3:.0f}k, Cin={Cin*1e9:.0f}n, CL={CL*1e9:.0f}n) ===")
    print(f"  DC: IC1={dc['IC1']*1e3:.3f}mA IE2={dc['IE2']*1e3:.3f}mA VCE1={dc['VCE1']:.2f}V "
          f"VCE2={dc['VCE2']:.2f}V Isup={dc['Isupply']*1e3:.2f}mA")
    print(f"  AC: peak={peak:.3f} V/V ({db(peak):.2f}dB) @ {fpk:.0f}Hz  fL={fL and round(fL,1)}  fH={fH and round(fH,1)}")
    print(f"      g20={gat(20):.4f}(rej {db(peak)-db(gat(20)):.1f}dB) g10k={gat(10e3):.4f}"
          f"(rej {db(peak)-db(gat(10e3)):.1f}dB) g300={gat(300):.3f}")
    return dict(dc=dc,peak=peak,fpk=fpk,fL=fL,fH=fH,g300=gat(300),g20=gat(20),g10k=gat(10e3))

if __name__=='__main__':
    R1,RC1,RE1,RE2=100e3,3.9e3,220,1.8e3
    print(">>> INITIAL (Cin=68n copied from ideal)")
    analyze(R1,RC1,RE1,RE2,68e-9,15e-9,100e3,"Initial")
    print()
    print(">>> FINAL (Cin retuned)")
    for cin in [100e-9,120e-9,150e-9]:
        analyze(R1,RC1,RE1,RE2,cin,15e-9,100e3,f"Final Cin={cin*1e9:.0f}n")
    print()
    print(">>> FINAL at RL=10k stress (Cin=150n)")
    analyze(R1,RC1,RE1,RE2,150e-9,15e-9,10e3,"Final RL=10k")
