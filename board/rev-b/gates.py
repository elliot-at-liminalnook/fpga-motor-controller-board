"""Pin order for the gate packages. Individual input names are part of the pin log."""
from design import G,V
from catalog import PW14,SOT6


def gh(b,tag,nets):
    n=len(nets)
    part=f'BM{n:02d}B-GHS-TBT'
    return b.add(tag,'J',part,'JST',part+'(LF)(SN)',
                 f'Connector_JST:JST_GH_{part}_1x{n:02d}-1MP_P1.25mm_Vertical',
                 'JST GH top-entry header drawing. Design-assigned signals. Floating hold-down tabs',
                 [f'P{i+1}a' for i in range(n)]+['MP:MPa'],nets+[None])


def protect(b,tag,*nets):
    """Four independent clamps. The numbers in the package do not follow the signal order."""
    a,d,c,e=nets
    b.ic(tag,'TPD4E1U06DBVR',SOT6,'SLVSBQ9E p3 six-pin DBV',
         'D1+a GNDp D2+a D2-a NCx D1-a',[a,G,c,e,None,d])


def package(b,tag,num,names,nets):
    b.ic(tag,f'SN74HCS{num}PWR',PW14,'SN74HCS'+num+' p3 PW pin functions',
         names,nets)
    b.bypass(tag)


def inv(b,tag,*gates):
    assert 0<len(gates)<=6
    (a,y),(d,e),(f,h),(i,j),(k,m),(n,r)=list(gates)+[(G,None)]*(6-len(gates))
    package(b,tag,'14','1Ai 1Yo 2Ai 2Yo 3Ai 3Yo GNDp 4Yo 4Ai 5Yo 5Ai 6Yo 6Ai VCCp',
            [a,y,d,e,f,h,G,j,i,m,k,r,n,V])


def and4(b,tag,first,second=None):
    (a,c,d,e,y)=first
    (f,h,i,j,k)=second or (G,G,G,G,None)
    package(b,tag,'21','1Ai 1Bi NC1x 1Ci 1Di 1Yo GNDp 2Yo 2Ai 2Bi NC2x 2Ci 2Di VCCp',
            [a,c,None,d,e,y,G,k,f,h,None,i,j,V])


def triple(b,tag,num,*gates):
    assert 0<len(gates)<=3 and num in ('11','27')
    (a,c,d,y),(f,h,i,k),(r,s,t,m)=list(gates)+[(G,G,G,None)]*(3-len(gates))
    package(b,tag,num,'1Ai 1Bi 2Ai 2Bi 2Ci 2Yo GNDp 3Yo 3Ai 3Bi 3Ci 1Yo 1Ci VCCp',
            [a,c,f,h,i,k,G,m,r,s,t,y,d,V])


def memory(b,tag,first,second):
    # /CLR, D, CLK, Q, /Q. All asynchronous presets tied inactive.
    cl1,d1,c1,q1,n1=first
    cl2,d2,c2,q2,n2=second
    package(b,tag,'74','1CLRni 1Di 1CLKi 1PREni 1Qo 1Qno GNDp 2Qno 2Qo 2PREni 2CLKi 2Di 2CLRni VCCp',
            [cl1,d1,c1,V,q1,n1,G,n2,q2,V,c2,d2,cl2,V])
