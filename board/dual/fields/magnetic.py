"""Closed-current magnetic energy in a nonmagnetic medium.

Lengths in mm, currents in A and quadratic result in nH for 1 A.
Spatial FFT is only an accelerator for the open-boundary Neumann sum.
No electromagnetic or skin-effect frequency dependence is solved here.
"""
import numpy as np
from scipy.fft import next_fast_len, rfft2


def vertical(a,b,c,d,r):
    """Double integral 1/distance for parallel z segments, including sign."""
    def F(x):
        return x*np.arcsinh(x/r)-np.hypot(x,r)
    return F(b-c)-F(a-c)-F(b-d)+F(a-d)


class Current:
    def __init__(self,h,shape,origin):
        self.h=h
        self.shape=shape
        self.origin=np.asarray(origin)  # coordinates of first cell centre
        self.xy={}
        self.z=[]
        self.net=np.zeros(3)

    def plane(self,height,radius):
        key=(height,radius)
        if key not in self.xy:
            self.xy[key]=np.zeros((2,*self.shape))
        return self.xy[key]

    def post(self,point,a,b,amps,radius):
        self.z.append([*point,a,b,amps,radius])
        self.net[2]+=amps*(b-a)

    def segment(self,a,b,amps,height,radius):
        # Apply cloud-in-cell weights to a line of midpoint samples.
        a,b=np.asarray(a),np.asarray(b)
        ds=b-a
        n=max(1,int(np.ceil(2*np.linalg.norm(ds)/self.h)))
        points=a+((np.arange(n)+.5)/n)[:,None]*ds
        self.deposit(points,amps*ds/n,height,radius)
        self.net[:2]+=amps*ds

    def deposit(self,points,moment,height,radius):
        grid=self.plane(height,radius)
        scaled=(points-self.origin)/self.h
        base=np.floor(scaled).astype(np.int32)
        rem=scaled-base
        for j in range(2):
            for i in range(2):
                x,y=(base+[i,j]).T
                weight=np.prod(np.where([i,j],rem,1-rem),axis=1)
                add=weight[:,None]*moment
                # A barrel may intersect the cropped boundary. Retain
                # the entire moment on the last half cell in that case.
                if np.any((scaled<-.500001)|(scaled>np.array(self.shape[::-1])-.499999)):
                    raise ValueError('current extends outside integration box')
                x=x.clip(0,self.shape[1]-1)
                y=y.clip(0,self.shape[0]-1)
                for k in range(2):
                    np.add.at(grid[k],(y,x),add[:,k])

    def horizontal_nh(self):
        # Zero-pad both axes past twice the support to avoid image loops.
        ny,nx=(next_fast_len(2*n,real=True) for n in self.shape)
        y,x=(np.minimum(np.arange(n),n-np.arange(n))*self.h for n in (ny,nx))
        rho2=y[:,None]**2+x**2
        spec={key:rfft2(array,s=(ny,nx),axes=(-2,-1)) for key,array in self.xy.items()}
        # Parseval on a real FFT. Count the interior half spectrum twice.
        weight=np.full(nx//2+1,2.)
        weight[0]=1
        if not nx%2:
            weight[-1]=1
        total=0.
        for i,((z1,r1),g) in enumerate(spec.items()):
            for j,((z2,r2),f) in enumerate(spec.items()):
                if j>i:
                    break
                kernel=1/np.sqrt(rho2+(z1-z2)**2+(r1*r1+r2*r2)/2)
                interaction=(g[0]*f[0].conj()+g[1]*f[1].conj()).real
                total+=(1 if i==j else 2)*np.sum(interaction*rfft2(kernel).real*weight)
        return .1*total/(nx*ny)

    def vertical_nh(self):
        if not self.z:
            return 0.
        posts=np.asarray(self.z)
        x,y,a,b,amp,r=posts.T
        total=0.
        for start in range(0,len(posts),96):
            u,v,c,d,other,s=posts[start:start+96].T[:,:,None]
            dist=np.sqrt((x-u)**2+(y-v)**2+(r*r+s*s)/2)
            total+=np.sum(vertical(a,b,c,d,dist)*amp*other)
        return .1*total

    def inductance(self):
        # The vector sum for every closed circuit must vanish, including
        # the internal path from a device lead to each pad contact cell.
        if np.linalg.norm(self.net)>2e-5:
            raise ArithmeticError(f'open current path, residual A mm {self.net}')
        xy,z=self.horizontal_nh(),self.vertical_nh()
        return float(xy),float(z)
