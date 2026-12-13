#!/usr/bin/env python3
"""
CCIA BJT DC bias: full 4-unknown Newton solve with numerical Jacobian + damping.
Unknowns x = [VB1, VE1, VC1, VE2].
Model QCOURSE: IS=1e-14, BF=200, VAF=100.
Nodes / KCL residuals (currents, sign = net into node should be 0):

Transistor currents (forward active, Early on IC):
  Q1: vbe1=VB1-VE1, vbc1=VB1-VC1 ; ic1 = IS*(exp(vbe1/VT)-1)*(1+vce1/VAF), ib1=IS/BF*(exp(vbe1/VT)-1)
  Q2: vbe2=VC1-VE2 ; ic2 = IS*(exp(vbe2/VT)-1)*(1+vce2/VAF), ib2=IS/BF*(exp(vbe2/VT)-1)
      (Q2 base node = VC1, collector = VCC)

KCL:
 f0 base(VB1):  (VCC-VB1)/R1 + (VE2-VB1)/Rf - VB1/R2 - ib1 = 0
 f1 e1(VE1):    ie1 - VE1/RE1 = 0                       (ie1=ic1+ib1 flows into RE1)
 f2 c1(VC1):    (VCC-VC1)/RC1 - ic1 - ib2 = 0           (current into c1 node)
 f3 amp(VE2):   ie2 - VE2/RE2 - (VE2-VB1)/Rf = 0        (ie2=ic2+ib2)
"""
import math

VCC=9.0; R2=10e3; Rf=150e3; IS=1e-14; BF=200.0; VAF=100.0; VT=0.025852

def expm1c(v):
    x=min(v/VT,100.0)
    return math.exp(x)-1.0

def currents(x):
    VB1,VE1,VC1,VE2=x
    vbe1=VB1-VE1; vce1=VC1-VE1
    e1=expm1c(vbe1)
    early1=1.0+max(vce1,0.0)/VAF
    ic1=IS*e1*early1 if vbe1>0 else 0.0
    ib1=IS/BF*e1 if vbe1>0 else 0.0
    ie1=ic1+ib1
    vbe2=VC1-VE2; vce2=VCC-VE2
    e2=expm1c(vbe2)
    early2=1.0+max(vce2,0.0)/VAF
    ic2=IS*e2*early2 if vbe2>0 else 0.0
    ib2=IS/BF*e2 if vbe2>0 else 0.0
    ie2=ic2+ib2
    return ic1,ib1,ie1,ic2,ib2,ie2

def resid(x,R1,RC1,RE1,RE2):
    VB1,VE1,VC1,VE2=x
    ic1,ib1,ie1,ic2,ib2,ie2=currents(x)
    f0=(VCC-VB1)/R1 + (VE2-VB1)/Rf - VB1/R2 - ib1
    f1=ie1 - VE1/RE1
    f2=(VCC-VC1)/RC1 - ic1 - ib2
    f3=ie2 - VE2/RE2 - (VE2-VB1)/Rf
    return [f0,f1,f2,f3]

def jac(x,R1,RC1,RE1,RE2):
    n=4; J=[[0]*n for _ in range(n)]
    f0=resid(x,R1,RC1,RE1,RE2)
    for j in range(n):
        dx=1e-7*max(1.0,abs(x[j]))
        xp=list(x); xp[j]+=dx
        fp=resid(xp,R1,RC1,RE1,RE2)
        for i in range(n):
            J[i][j]=(fp[i]-f0[i])/dx
    return J,f0

def lin_solve(A,b):
    n=len(b); M=[row[:]+[b[i]] for i,row in enumerate(A)]
    for c in range(n):
        p=max(range(c,n),key=lambda r:abs(M[r][c]))
        M[c],M[p]=M[p],M[c]
        pv=M[c][c]
        if abs(pv)<1e-30: pv=1e-30
        for r in range(n):
            if r!=c:
                f=M[r][c]/pv
                for k in range(c,n+1): M[r][k]-=f*M[c][k]
    return [M[i][n]/M[i][i] for i in range(n)]

def solve(R1,RC1,RE1,RE2):
    x=[0.75,0.02,5.0,4.0]
    for it in range(300):
        J,f=jac(x,R1,RC1,RE1,RE2)
        try: dx=lin_solve(J,[-v for v in f])
        except Exception: break
        # damping: limit voltage step to 0.1V
        m=max(abs(d) for d in dx)
        lam=1.0
        if m>0.1: lam=0.1/m
        xn=[x[i]+lam*dx[i] for i in range(4)]
        if max(abs(xn[i]-x[i]) for i in range(4))<1e-11:
            x=xn; break
        x=xn
    ic1,ib1,ie1,ic2,ib2,ie2=currents(x)
    VB1,VE1,VC1,VE2=x
    I_R1=(VCC-VB1)/R1; I_RC1=(VCC-VC1)/RC1
    Isupply=I_R1+I_RC1+ic2
    return dict(VB1=VB1,VE1=VE1,VC1=VC1,VE2=VE2,IC1=ic1,IB1=ib1,IE1=ie1,
                IC2=ic2,IB2=ib2,IE2=ie2,VCE1=VC1-VE1,VCE2=VCC-VE2,
                Isupply=Isupply,vbe1=VB1-VE1,vbe2=VC1-VE2,
                resid=max(abs(v) for v in resid(x,R1,RC1,RE1,RE2)))

R1s=[82e3,100e3,120e3,150e3]; RC1s=[3.3e3,3.9e3,4.7e3]
RE1s=[220,270]; RE2s=[1.8e3,2.2e3,2.7e3]

def passes(r):
    return (0.8e-3<=r['IC1']<=1.5e-3 and 1.0e-3<=r['IE2']<=3.0e-3
            and 3.0<=r['VCE1']<=5.5 and 3.5<=r['VCE2']<=6.5
            and r['Isupply']<=4.0e-3 and r['resid']<1e-6)

if __name__=='__main__':
    res=[]
    for R1 in R1s:
     for RC1 in RC1s:
      for RE1 in RE1s:
       for RE2 in RE2s:
        r=solve(R1,RC1,RE1,RE2); r.update(R1=R1,RC1=RC1,RE1=RE1,RE2=RE2); res.append(r)
    ok=[r for r in res if passes(r)]
    print(f"Total {len(res)}  Passing {len(ok)}\n")
    def sc(r): return abs(r['IC1']-1.15e-3)+abs(r['IE2']-2.0e-3)+abs(r['VCE1']-4.25)*2e-4+abs(r['VCE2']-5.0)*2e-4
    ok.sort(key=sc)
    hdr=f"{'R1':>5}{'RC1':>6}{'RE1':>5}{'RE2':>6} |{'IC1':>6}{'IE2':>6}{'VCE1':>6}{'VCE2':>6}{'Isup':>6}{'VB1':>6}{'VE2':>6}"
    print(hdr)
    for r in ok:
        print(f"{r['R1']/1e3:>4.0f}k{r['RC1']/1e3:>5.1f}k{r['RE1']:>5.0f}{r['RE2']/1e3:>5.1f}k |"
              f"{r['IC1']*1e3:>6.2f}{r['IE2']*1e3:>6.2f}{r['VCE1']:>6.2f}{r['VCE2']:>6.2f}"
              f"{r['Isupply']*1e3:>6.2f}{r['VB1']:>6.3f}{r['VE2']:>6.2f}")
    if not ok:
        print("None passed. All results:")
        for r in res:
            print(f"R1={r['R1']/1e3:.0f}k RC1={r['RC1']/1e3:.1f}k RE1={r['RE1']:.0f} RE2={r['RE2']/1e3:.1f}k -> "
                  f"IC1={r['IC1']*1e3:.3f} IE2={r['IE2']*1e3:.3f} VCE1={r['VCE1']:.2f} VCE2={r['VCE2']:.2f} "
                  f"VB1={r['VB1']:.3f} Isup={r['Isupply']*1e3:.2f} resid={r['resid']:.1e}")
