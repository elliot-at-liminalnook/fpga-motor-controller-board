#!/usr/bin/env python3
"""Plot saved solutions without re-solving. All coordinates in board mm."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, colors
import numpy as np
from dc import FOIL, RHO, Z, ring_area


class Field:
    def __init__(self,folder,case):
        with np.load(folder/(case+'.npz')) as f:
            self.v=f['v']
            self.label=f['label']
            self.h=float(f['h'])
            self.x0=float(f['x0'])
            self.y0=float(f['y0'])
            self.xy=f['via_xy']
            self.barrel=f['barrel']
        _,ny,nx=self.label.shape
        self.extent=np.array([self.x0,self.x0+nx,self.y0+ny,self.y0])*self.h
        self.rev=(folder/'revision.txt').read_text().strip()
        with (folder/'results.csv').open() as f:
            self.row=next(r for r in csv.DictReader(f) if r['net']+'-'+r['case']==case and float(r['h_mm'])==self.h)

    def face(self,i):
        label=self.label[i]
        v=self.v[label]
        j=[]
        for axis in (1,0):
            ok=label>=0
            valid=ok.take(range(ok.shape[axis]-1),axis)&ok.take(range(1,ok.shape[axis]),axis)
            j.append(-np.diff(v,axis=axis)*valid/(RHO*self.h))
        return j

    def deposit(self,i):
        """Share each face loss equally between its two adjacent cells."""
        jx,jy=self.face(i)
        p=np.zeros(self.label[i].shape)
        for a,j in enumerate((jy,jx)):
            t=.0005*j**2*RHO*FOIL[i]*self.h**2
            for start in (0,1):
                sl=slice(start,start+t.shape[a])
                if a==0:
                    p[sl,:]+=t
                else:
                    p[:,sl]+=t
        return p

    def barrel_losses(self):
        areas=np.array([ring_area(d) for x,y,d in self.xy])
        return .001*RHO*self.barrel**2*np.diff(Z)[None,:]/areas[:,None]

    def balance(self):
        loss=sum(self.deposit(i).sum() for i in range(4))+self.barrel_losses().sum()
        assert abs(loss-float(self.row['W'])) < max(1e-8,loss*1e-6)
        return loss

    def density(self,i):
        return np.sqrt(self.deposit(i)/(.001*RHO*FOIL[i]*self.h**2))

    def image(self,ax,i,mode,vmax):
        if mode=='voltage':
            d=self.v[self.label[i]]-min(self.v)
        else:
            d=self.density(i)
        data=np.ma.array(d,mask=self.label[i]<0)
        return ax.imshow(data,extent=self.extent,interpolation='nearest',
                         cmap='inferno' if mode=='density' else 'viridis',vmin=0,vmax=vmax)

    def via_plot(self,ax,center=59.5):
        x,y,_=self.xy.T
        mask=(abs(x-center)<4)&(y>21.65)&(y<29.4)
        a=abs(self.barrel[mask,0])
        f=ax.scatter(x[mask],y[mask],c=a,s=130,cmap='inferno',norm=colors.Normalize(0,12),edgecolors='#30343b',linewidths=.6)
        for xx,yy,amp in zip(x[mask],y[mask],a):
            ax.text(xx,yy,f'{amp:.1f}',ha='center',va='center',fontsize=6,color='white' if amp<7 else '#152237')
        ax.set(xlim=(center-4,center+4),ylim=(29.7,21.2),aspect='equal')
        ax.set_title(f'Low side · peak {max(a):.2f} A')
        ax.add_patch(plt.Rectangle((center-3.23,24.99),1.35,4.6,fill=False,ls='--',ec='#475569'))
        return f


def compare(paths,out):
    fig,axes=plt.subplots(len(paths),4,figsize=(13,4.3*len(paths)),squeeze=False,layout='constrained')
    for folder,row in zip(paths,axes):
        field=Field(folder,'M1_PH_B-upper')
        total=field.balance()
        row[0].set_ylabel(f"{field.rev[:10]}   ·   {total:.2f} W   ·   Y (mm)")
        for i,ax,name in zip((0,2,3),row,('Front','Inner 2','Back')):
            im=field.image(ax,i,'density',350)
            ax.set_title(name+'   ·   '+f'{field.deposit(i).sum():.2f} W')
            ax.set(xlim=(52,67),ylim=(46,18))
        g=Field(folder,'GND-regen')
        assert field.rev==g.rev
        g.via_plot(row[-1])
        row[-1].set_xlabel(f'Front to inner 1, A   ·   {g.h:g} mm grid')
    fig.colorbar(im,ax=axes[:,:3],shrink=.75,extend='max',label='Current density (A/mm²)')
    fig.suptitle('Channel 1 phase B   /   High side to shunt at 60 A                         Return vias during two 60 A brake paths')
    fig.savefig(out/'phase.png',dpi=175)
    plt.close(fig)


def distribution(folder,out):
    for kind in ['battery','regen']:
        fig,axes=plt.subplots(2,2,figsize=(13,7.6),layout='constrained')
        for row,(net,i) in zip(axes,[('VBUS',2),('GND',1)]):
            a=Field(folder,net+'-'+kind)
            power=a.balance()
            for ax,mode in zip(row,['voltage','density']):
                voltage=mode=='voltage'
                vmax=max(a.v)-min(a.v) if voltage else 150.
                im=a.image(ax,i,mode,vmax)
                label='mV above minimum' if voltage else 'A/mm²'
                fig.colorbar(im,ax=ax,shrink=.75,extend='neither' if voltage else 'max',label=label)
                ax.set_title(f'{net}  ·  inner {i}   /   '+('Potential' if voltage else 'Current density'))
                ax.set(xlim=(0,300),ylim=(146,0))
            row[0].set_ylabel(f'{power:.2f} W all layers   ·   Y (mm)')
        fig.suptitle(f'{kind.capitalize()}   /   {float(a.row["amps"]):g} A   ·   {a.h:g} mm grid   ·   board {a.rev[:12]}   ·   copper at 100 °C')
        fig.savefig(out/(kind+'.png'),dpi=170)
        plt.close(fig)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('folders',type=Path,nargs='+')
    p.add_argument('--phase-only',action='store_true')
    options=p.parse_args()
    options.out.mkdir(parents=True,exist_ok=True)
    compare(options.folders,options.out)
    if not options.phase_only:
        distribution(options.folders[-1],options.out)
