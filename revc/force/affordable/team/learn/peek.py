import sys, numpy as np
d=np.load(sys.argv[1])
seg=d["seg"]; kinds=d["kinds"]; o=0
for (dev,job,m),k,mat in zip(seg,kinds,d["mats"]):
    s=slice(o,o+m); o+=m
    f=d["force"][s]; r=d["request"][s]; iq=d["iq"][s]
    print(dev,mat,k,job,m,"fmax %.3f"%f.max(),"trip",d["trip"][s].max(),"rms(f-req) %.4f"%np.sqrt(np.mean((f-r)**2)),"iq range %.3f %.3f"%(iq.min(),iq.max()))
