"""Exercise the decision review in a temporary offline browser profile."""
import argparse
import subprocess as sp
from unittest.mock import patch
from . import view_probe
from .held import HERE,ROOT,need


def launch(width,height,dark=False,route='',capture=None,test=False,executable='chromium'):
    # Reuse the same network-disabled launcher as the FPGA trial viewer.
    with patch.object(view_probe,'DEST',ROOT/'docs/rev-c/decision.html'), \
         patch.object(view_probe,'VIEW',HERE/'studio'):
        view_probe.launch(width,height,dark,route,capture,test,executable)


def verify(browser='chromium'):
    print(sp.check_output([browser,'--version'],text=True).strip())
    for w,d in ((1370,False),(880,True),(736,False),(390,False),(320,True)):
        launch(w,995,d,test=True,executable=browser)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--browser',default='chromium')
    p.add_argument('--preview')
    p.add_argument('--route',default='')
    p.add_argument('--width',type=int,default=1360)
    p.add_argument('--height',type=int,default=1024)
    p.add_argument('--dark',action='store_true')
    a=p.parse_args()
    if a.preview:
        need(a.preview.isidentifier() and a.width>=300 and a.height>=200,'Preview inputs')
        base=HERE/'out/review'
        base.mkdir(parents=True,exist_ok=True)
        launch(a.width,a.height,a.dark,a.route,base/(a.preview+'.png'),executable=a.browser)
    else:verify(a.browser)
