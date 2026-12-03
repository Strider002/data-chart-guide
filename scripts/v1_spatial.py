"""Three-dimensional examples with matched alternate camera views."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from scipy.signal import periodogram
from scipy.spatial import Delaunay
from scipy.stats import chi2

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, LINE, MUTED, RED, TEAL, save_example
from v1_exploration import emit


def spatial_axes(*, square=False):
    fig=plt.figure(figsize=FIGURE_SIZE)
    ax=fig.add_axes([.07,.085,.79,.87],projection="3d",proj_type="ortho")
    ax.view_init(elev=27,azim=-58)
    ax.set_box_aspect((1,1,1 if square else .74))
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.pane.set_facecolor("#f2f6fa")
        axis.pane.set_edgecolor(LINE)
        axis.set_tick_params(labelsize=10,pad=1)
        axis.labelpad=7
        axis.set_major_locator(MaxNLocator(nbins=5))
    return fig,ax


def colorbar(fig, image, label):
    axis=fig.add_axes([.88,.28,.02,.47])
    bar=fig.colorbar(image,cax=axis)
    bar.ax.tick_params(labelsize=9)
    bar.set_label(label,fontsize=11)


def scatter3():
    rng=np.random.default_rng(129)
    groups=np.repeat(np.arange(3),38)
    values=np.array([[-1.1,.2,1.4],[.9,1.4,-.7],[.7,-1.4,-.2]])[groups]+rng.normal(0,.49,(len(groups),3))
    fig,ax=spatial_axes(square=True)
    for i,(c,marker) in enumerate(zip([BLUE,TEAL,GOLD],["o","s","^"])):
        ax.scatter(*values[groups==i].T,color=c,marker=marker,s=26,depthshade=False,alpha=.80,label=f"组 {i+1}")
    ax.set(xlabel="变量 A",ylabel="变量 B",zlabel="变量 C",xlim=(-3,3),ylim=(-3,3),zlim=(-3,3))
    ax.legend(frameon=False,loc="upper left",fontsize=10)
    emit("scatter-3d",fig,["组","变量 A","变量 B","变量 C"],groups+1,*values.T)


def errors3():
    rng=np.random.default_rng(108)
    center=np.array([[1.5,1,2.6],[2.7,4,2.4],[3.8,2.5,3.8],[5.4,4.7,4.5],[4.6,1.2,4.9]])
    repeated=center[:,None,:]+rng.normal(0,.75,(len(center),12,3))
    mean=repeated.mean(axis=1)
    sd=repeated.std(axis=1,ddof=1)
    fig,ax=spatial_axes(square=True)
    for i,(point,spread) in enumerate(zip(mean,sd),1):
        ax.scatter(*point,color=BLUE,marker="o",s=31,depthshade=False)
        ax.errorbar(*point,xerr=spread[0],yerr=spread[1],zerr=spread[2],fmt="none",
                    ecolor=TEAL,elinewidth=1.4,capsize=2.0)
        ax.text(*(point+np.array([.02,.03,.23])),str(i),color=INK,fontsize=10)
    limits = (np.floor((mean-sd).min()), np.ceil((mean+sd).max()))
    ax.set(xlabel="x（毫米）",ylabel="y（毫米）",zlabel="z（毫米）",xlim=limits,ylim=limits,zlim=limits)
    save_example("coordinate-errors-3d",fig,["测点","重复","x（毫米）","y（毫米）","z（毫米）"],
                 ((point,g,*values) for point,block in enumerate(repeated,1) for g,values in enumerate(block,1)))


def ellipsoid3():
    rng=np.random.default_rng(918)
    transform=np.array([[1.2,.7,.3],[0,.9,.6],[.3,0,1.0]])
    x=rng.normal(size=(160,3))@transform
    mu=x.mean(axis=0)
    eig,v=np.linalg.eigh(np.cov(x,rowvar=False))
    u,t=np.meshgrid(np.linspace(0,2*np.pi,43),np.linspace(0,np.pi,24))
    surface=np.stack((np.cos(u)*np.sin(t),np.sin(u)*np.sin(t),np.cos(t)),axis=-1)
    surface=(surface*np.sqrt(eig*chi2.ppf(.95,3)))@v.T+mu
    fig,ax=spatial_axes(square=True)
    ax.scatter(*x.T,color=BLUE,s=9,alpha=.48,depthshade=False)
    ax.plot_wireframe(*np.moveaxis(surface,-1,0),rstride=3,cstride=4,color=TEAL,linewidth=.65,alpha=.7)
    ax.set(xlabel="变量 A",ylabel="变量 B",zlabel="变量 C",xlim=(-5,5),ylim=(-5,5),zlim=(-5,5))
    emit("covariance-ellipsoid",fig,["变量 A","变量 B","变量 C"],*x.T)


def ecdf_surface():
    rng=np.random.default_rng(97)
    x=rng.multivariate_normal([0,0],[[1,.56],[.56,1]],145)
    grid=np.linspace(-2.8,2.8,32)
    u,v=np.meshgrid(grid,grid)
    cumulative=((x[:,0]<=u[...,None])&(x[:,1]<=v[...,None])).mean(axis=-1)
    fig,ax=spatial_axes()
    image=ax.plot_surface(u,v,cumulative,cmap="viridis",vmin=0,vmax=1,linewidth=.15)
    colorbar(fig,image,"累计比例")
    ax.set(xlabel="A 的阈值",ylabel="B 的阈值",zlabel="联合累计比例",zlim=(0,1.05))
    emit("ecdf-surface",fig,["变量 A","变量 B"],*x.T)


def response_surface():
    rng=np.random.default_rng(918)
    x,y=rng.uniform(-2,2,(2,75))
    target=7.5-.63*x**2-.82*y**2+.62*x*y+.55*x-.27*y+rng.normal(0,.24,len(x))

    def design(a,b):
        return np.column_stack((np.ones(a.size),a.ravel(),b.ravel(),(a*a).ravel(),(b*b).ravel(),(a*b).ravel()))

    coef=np.linalg.lstsq(design(x,y),target,rcond=None)[0]
    xx,yy=np.meshgrid(np.linspace(-2,2,37),np.linspace(-2,2,37))
    z=(design(xx,yy)@coef).reshape(xx.shape)
    covered = Delaunay(np.c_[x, y]).find_simplex(np.c_[xx.ravel(), yy.ravel()]) >= 0
    z = np.where(covered.reshape(xx.shape), z, np.nan)
    floor=min(0,np.nanmin(z))
    fig,ax=spatial_axes()
    image=ax.plot_surface(xx,yy,z,cmap="viridis",alpha=.75,rstride=2,cstride=2)
    ax.contour(xx,yy,z,zdir="z",offset=floor,cmap="viridis",linewidths=.9)
    ax.scatter(x,y,target,color=INK,s=8,depthshade=False,alpha=.55)
    ax.set(xlabel="因子 A（编码）",ylabel="因子 B（编码）",zlabel="预测响应",zlim=(floor,np.nanmax(z)+.6))
    colorbar(fig,image,"拟合响应")
    emit("response-surface",fig,["因子 A","因子 B","观测响应"],x,y,target)


def triangulated_surface():
    rng=np.random.default_rng(69)
    x=rng.uniform(-2.5,2.5,93)
    y=rng.uniform(-2.5,2.5,93)
    z=3.2*np.exp(-((x-.7)**2+(y+.6)**2)/1.5)-1.25*np.exp(-((x+1.25)**2+(y-1.15)**2)/.7)+.3*x
    fig,ax=spatial_axes()
    image=ax.plot_trisurf(x,y,z,cmap="viridis",linewidth=.35,edgecolor="#b3c4c3",antialiased=True)
    ax.set(xlabel="东向距离（米）",ylabel="北向距离（米）",zlabel="相对高程（米）",
           xlim=(-2.5,2.5),ylim=(-2.5,2.5))
    colorbar(fig,image,"高程（米）")
    emit("triangulated-surface",fig,["东向距离（米）","北向距离（米）","高程（米）"],x,y,z)


def space_time():
    t=np.linspace(0,25,60)
    paths=[]
    for i in range(3):
        angle=.15*t+1.9*i
        r=1.5+.12*t+.25*i
        x=r*np.cos(angle)+.55*i
        y=r*np.sin(angle)+.42*i
        if i==1:
            dwell=(t>=10)&(t<=15)
            first=np.flatnonzero(dwell)[0]
            x[dwell]=x[first]
            y[dwell]=y[first]
        paths.append((x,y))
    fig,ax=spatial_axes()
    for i,(x,y) in enumerate(paths):
        c=[BLUE,TEAL,GOLD][i]
        ax.plot(x,y,t,color=c,linestyle=["-","--",":"][i],lw=1.9,label=f"对象 {i+1}")
        ax.scatter(x[0],y[0],t[0],marker="o",color=c,s=25,depthshade=False)
    extent = float(np.ceil(np.max(np.abs(paths))))
    ax.set(xlabel="东向位置（米）",ylabel="北向位置（米）",zlabel="时间（秒）",
           xlim=(-extent,extent),ylim=(-extent,extent))
    ax.legend(frameon=False,loc="upper left",fontsize=10)
    save_example("space-time-trajectory",fig,["对象","时间（秒）","东向（米）","北向（米）"],
                 ((i+1,n,a,b) for i,(x,y) in enumerate(paths) for n,a,b in zip(t,x,y)))


def spectral_waterfall():
    rng=np.random.default_rng(293)
    t=np.arange(128)
    fig,ax=spatial_axes()
    rows=[]
    colors=plt.get_cmap("viridis")(np.linspace(.16,.82,7))
    for i in range(7):
        x=np.sin(2*np.pi*(.075+.022*i)*t)+.36*np.sin(2*np.pi*.32*t)+rng.normal(0,.22,len(t))
        f,p=periodogram(x,window="hann",scaling="density")
        ax.plot(f,np.full(len(f),i+1),p,color=colors[i],lw=1.55)
        rows.extend((i+1,a,b) for a,b in zip(f,p))
    ax.set(xlabel="频率（周次 / 样本）",ylabel="窗口序号",zlabel="功率谱密度",ylim=(.5,7.5))
    save_example("spectral-waterfall",fig,["窗口","频率","谱密度"],rows)


def tetrahedral():
    rng=np.random.default_rng(732)
    mix=np.vstack([rng.dirichlet([5,3,1.25,1.25],65),rng.dirichlet([1.3,1.8,4,4],65)])
    groups=np.repeat([0,1],65)
    vertices=np.array([[0,0,0],[1,0,0],[.5,np.sqrt(3)/2,0],[.5,np.sqrt(3)/6,np.sqrt(2/3)]])
    positions=mix@vertices
    fig,ax=spatial_axes(square=True)
    for i in range(4):
        for j in range(i+1,4):
            ax.plot(*vertices[[i,j]].T,color=MUTED,linewidth=.95,alpha=.76)
        ax.text(*(vertices[i]+[0,0,.025]),"ABCD"[i],fontsize=13,color=INK)
    for i,(color,shape) in enumerate(zip((BLUE,TEAL),("o","s"))):
        ax.scatter(*positions[groups==i].T,color=color,marker=shape,s=18,alpha=.59,depthshade=False,label=f"配方组 {i+1}")
    ax.set(xlim=(-.12,1.08),ylim=(-.12,1.08),zlim=(-.12,1.08))
    ax.set_axis_off()
    ax.legend(frameon=False,loc="upper left",fontsize=10)
    emit("tetrahedral-composition",fig,["配方组","A 比例","B 比例","C 比例","D 比例"],groups+1,*mix.T)


def plots():
    scatter3()
    errors3()
    ellipsoid3()
    ecdf_surface()
    response_surface()
    triangulated_surface()
    space_time()
    spectral_waterfall()
    tetrahedral()
