"""A transverse cut estimate versus the integrated nonuniform field in the same band."""
import math
import numpy as np
import shapely as s


def widths(g,axis,at):
    """Integrate oriented edge crossings of parallel lines through polygon rings."""
    if g.is_empty:
        return np.zeros(len(at))
    assert np.all(np.diff(at)>0)
    rings=s.get_rings(s.get_parts(s.orient_polygons(g)))
    xy,r=s.get_coordinates(rings,return_index=True)
    a=xy[:-1][r[:-1]==r[1:]]
    b=xy[1:][r[:-1]==r[1:]]
    x,y=a[:,axis],a[:,1-axis]
    dx=b[:,axis]-x
    dy=b[:,1-axis]-y
    start=np.searchsorted(at,np.minimum(x,x+dx))
    count=np.searchsorted(at,np.maximum(x,x+dx))-start
    idx=np.repeat(np.arange(len(a)),count)
    k=start[idx]+np.arange(len(idx))-(np.cumsum(count)-count)[idx]
    at_y=y[idx]+(at[k]-x[idx])*dy[idx]/dx[idx]
    result=np.bincount(k,weights=at_y*np.sign(dx[idx])*(2*axis-1),minlength=len(at))
    assert result.min()>-1.e-7,result.min()
    return np.maximum(0,result)


def narrow(m,proc,axis,start,end,step=.1):
    """Adapt layoutcheck.link's 0.1 mm midpoint method to the B metal."""
    assert end>start
    count=max(1,int(round((end-start)/step)))
    step=(end-start)/count
    at=start+step*(np.arange(count)+.5)
    w=np.stack([widths(g,axis,at) for g in m.layers],axis=1)
    a=w.sum(axis=1)*proc.foil
    assert (a>0).all()
    j=np.argmin(a)
    return proc.rho*step*np.sum(1/a),a[j],at[j],w[j]


def fraction(x,z):
    """Exact fraction of the area to the left of z for linear triangle x."""
    a,b,c=np.sort(x,axis=1).T
    val=np.zeros(len(x))
    val[c<=z]=1.
    lo=(a<z)&(z<=b)&(z<c)
    hi=(b<z)&(z<c)
    val[lo]=(z-a[lo])**2/((b[lo]-a[lo])*(c[lo]-a[lo]))
    val[hi]=1-(c[hi]-z)**2/((c[hi]-b[hi])*(c[hi]-a[hi]))
    assert (val>=-1.e-11).all() and (val<=1+1.e-11).all()
    return val


def band(sol,axis,start,end):
    """Energy-equivalent resistance. Retain transverse and plated-hole loss."""
    m=sol.n
    p=sol.mat.proc
    sel=(m.xy[:,axis]>=start)&(m.xy[:,axis]<end)
    w=sol.barrel_w[sel].sum()
    flux=0.
    radial=0.
    pad=0.
    linear=0.
    def ramp(x):
        return np.clip((x-start)/(end-start),0.,1.)
    # An active terminal must be outside. Zero net injection does
    # not preclude current passing through a floating contact.
    inactive=sol.rhs[m.contacts]==0.
    for name,land,free in zip(m.smt,m.pads,inactive):
        lo,hi=land.bounds[axis::2]
        if not free:
            assert lo>=end-1.e-6 or hi<=start+1.e-6,(m.m.net,name,lo,hi,start,end)
    for name,(i,_) in m.posts.items():
        x,r=m.xy[i,axis],m.diam[i]*.5
        assert x-r>=end-1.e-6 or x+r<=start+1.e-6,(name,x,r)
    for sheet in m.sheets:
        grid=sheet.mesh
        x=grid.pts[:,axis][grid.tri]
        a,j=sol.fields(sheet)
        inside=fraction(x,end)-fraction(x,start)
        assert inside.min()>-1.e-9
        size=inside*a*p.foil
        w+=np.dot(size,np.einsum('ij,ij->i',j,j))*p.rho*.001
        flux+=np.dot(size,j[:,axis])/(end-start)
        # A hole is one equipotential per layer. Recover currents
        # at individual perimeter nodes. For each reaction, the radial
        # path goes from the hole center to the edge node. Its signed
        # length in the slice accounts for the motion through that
        # ideal conductor. The voltage is constant along that length.
        load=sol.reactions(sheet,j)
        ring=(grid.tag>=0)&(grid.tag<len(m.xy))
        weight=ramp(grid.pts[:,axis])
        radial+=np.dot(load[ring],weight[ring]-ramp(m.xy[grid.tag[ring],axis]))
        face=grid.tag>=len(m.xy)
        if np.any(face):
            # All the pads of an open port have net zero reaction
            # together. Its arbitrary origin term therefore cancels.
            off=inactive[grid.tag[face]-len(m.xy)]
            pad+=load[face][off]@weight[face][off]
        # Separate nodal projection. A linear ramp at triangle nodes
        # integrates exactly in the discrete weak form, including the
        # two rows of triangles cut by the start and end planes.
        linear-=load@weight
    sign=np.sign(linear+radial+pad)
    assert math.isclose(abs(linear+radial+pad),sol.total,abs_tol=2.e-5,rel_tol=2.e-7),(
        m.m.net,axis,start,end,linear,radial,pad,sol.total)
    return (w*1.e3/sol.total**2,sign*(flux+radial+pad),sign*pad,sign*flux,
            sign*radial,sign*(linear-flux))


def compare(sol,cut):
    axis,a,b=cut
    key=sol.n.m.net
    r,minimum,pos,layer=narrow(sol.n.m,sol.mat.proc,*cut)
    finer,*_=narrow(sol.n.m,sol.mat.proc,*cut,step=.025)
    result,through,pad,foil,radial,edge=band(sol,*cut)
    # Check the directly clipped foil plus ideal circumferential
    # transfers independently from the exact discrete flux identity.
    rel=abs(through/sol.total-1)
    assert rel<.03,(key,cut,through,sol.total,foil,radial,edge)
    return ['xy'[axis],a,b,r,finer,result,through,result/r,minimum,pos,*layer,pad,foil,radial,edge]
