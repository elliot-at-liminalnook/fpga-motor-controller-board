"""Explicit edits to the first complete reserved-clock candidate, in mm."""
from layout import TOP,BOT
from paths import store
from design import OUT
import json


def change(pieces,n,layer,old,new):
    for path in old:
        for a,b in zip(path,path[1:]):
            edge=[n,layer,.16,*a,*b]
            if edge not in pieces:
                edge=[n,layer,.16,*b,*a]
            pieces.remove(edge)
    for path in new:
        pieces.extend([n,layer,.16,*a,*b] for a,b in zip(path,path[1:]))


def finish(src):
    p=list(src)
    # Split at the shared branch point. Remove the 100 um stub.
    a,b,c,d=(196.25,74.95),(194.85,76.35),(195.95,76.35),(195.4,75.8)
    change(p,'A_DRV_OK',TOP,[[a,b],[c,(195.45,75.85),(195.45,75.75)]],[[a,d,b],[c,d]])
    # Clear the encoder mounting tab and separate the data lane from the
    # two gate commands. Use spare width south of the connector.
    a,b=(221.15,153.45),(274.55,165.45)
    change(p,'BU_SD',TOP,[[a,(231.15,163.45),(272.55,163.45),b]],
           [[a,(231.55,163.85),(264.05,163.85),(264.45,163.45),(272.55,163.45),b]])
    a,b=(223.15,163.85),(268.85,163.85)
    change(p,'BU_PWMH',TOP,[[a,b]],[[a,(225.85,163.85),(226.85,164.85),
                                     (265.55,164.85),(266.55,163.85),b]])
    a,b=(222.75,164.25),(268.65,164.25)
    change(p,'BU_PWML',TOP,[[a,b]],[[a,(225.05,164.25),(226.45,165.65),
                                     (265.95,165.65),(267.35,164.25),b]])
    # AU data hole moved 0.20 mm west. Re-centre AV over the resulting web.
    a=(164.75,91.55)
    change(p,'AU_SD',BOT,[[a,(187.05,113.85),(187.05,113.83)]],
           [[a,(186.85,113.65),(186.85,113.83)]])
    a,b=(164.95,91.05),(188.55,117.25)
    change(p,'AV_SD',BOT,[[a,(187.25,113.35),(187.35,113.35),(187.649999,113.65),
                           (187.649999,116.35),b]],
           [[a,(187.5,113.60),(187.5,116.2),b]])
    # Keep the sampled outer edges clear of adjacent plane cutouts.
    a,b=(219.95,104.65),(241.25,125.95)
    change(p,'BU_MCLK',BOT,[[a,b]],[[a,(222.05,106.75),(222.25,106.75),
                                     (233.05,117.55),(233.05,117.75),b]])
    a,b=(191.25,125.95),(218.75,153.45)
    change(p,'BU_SD',BOT,[[a,b]],[[a,(215.55,150.25),(215.75,150.25),
                                   (218.75,153.25),b]])
    a,b=(145.55,167.05),(185.149999,127.45)
    change(p,'BW_SD',BOT,[[a,b]],[[a,(158.55,154.05),(158.55,153.90),
                                   (161.05,151.4),(161.2,151.4),b]])
    return p


if __name__=='__main__':
    import sys
    old,new=sys.argv[1:]
    store(OUT/(new+'-candidate.json'),finish(json.loads((OUT/(old+'-candidate.json')).read_text())))
