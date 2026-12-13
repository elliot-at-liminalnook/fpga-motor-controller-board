"""Common scales and captions for engineering evidence, all axes in board mm."""
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize,PowerNorm
from matplotlib.lines import Line2D
import numpy as np

INK='#142944'
QUIET='#435873'
TEAL='#006861'
GREY='#e8eef3'
FIRE=LinearSegmentedColormap.from_list('density',
       ['#142348','#115572','#018983','#73b673','#ffdc6b','#fa9140','#ba2945','#780026'])
BLUE=LinearSegmentedColormap.from_list('magnitude',
       ['#e7f4ed','#87cfb9','#2899a2','#255992','#301957'])

plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],
                     'font.size':10.5,'text.color':INK,'axes.labelcolor':QUIET,
                     'axes.edgecolor':'#bdc9d5','xtick.color':QUIET,'ytick.color':QUIET,
                     'axes.titlesize':13.,'axes.titleweight':'bold','figure.dpi':145,
                     'axes.facecolor':'white','image.interpolation':'nearest'})


def page(section,title,sub,revision,detail,height=9.3,width=13.6):
    f=plt.figure(figsize=(width,height))
    f.text(.043,.945,section.upper(),fontsize=10.3,color=TEAL,weight='bold')
    f.text(.957,.945,'REV B    /    DUAL H    /    ENGINEERING HOLD',fontsize=9.4,
           ha='right',color=QUIET,weight='bold')
    f.text(.043,.89,title,fontsize=22.5,weight='bold')
    f.text(.043,.853,sub,fontsize=11.5,color=QUIET)
    f.add_artist(Line2D([.043,.957],[.071,.071],transform=f.transFigure,color='#c3ccd7',lw=.8))
    f.text(.043,.037,detail,fontsize=9,color=QUIET)
    f.text(.957,.037,'PCB  '+revision[:12],ha='right',fontsize=9,color=QUIET,weight='bold')
    return f


def view(ax,grid,data,title,norm,cmap=FIRE,xlab='x (mm)',ylab='y (mm)'):
    assert data.shape==grid.shape
    im=ax.imshow(data,extent=grid.extent,norm=norm,cmap=cmap,origin='upper',aspect='equal')
    ax.tick_params(labelsize=9)
    ax.set_xlabel(xlab)
    ax.set_ylabel(ylab)
    ax.set_title(title,loc='left',pad=11,color=INK)
    ax.set_facecolor(GREY)
    return im


def scale(f,im,box,label,ticks=None):
    ax=f.add_axes(box)
    bar=f.colorbar(im,cax=ax,orientation='horizontal',ticks=ticks)
    bar.outline.set_visible(False)
    ax.tick_params(labelsize=9)
    ax.set_xlabel(label)
    return bar


def save(f,path):
    f.savefig(path,facecolor='white')
    plt.close(f)
    print(path,flush=True)
