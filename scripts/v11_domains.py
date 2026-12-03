"""Reliability, process control, optimization and spatial field examples."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import PercentFormatter
from scipy.spatial.distance import cdist, pdist
from scipy.stats import norm, t

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, MUTED, PALE, RED, TEAL, panel, save_example
from v1_exploration import emit
from v1_spatial import colorbar, spatial_axes


def competing_data():
    rng=np.random.default_rng(902)
    first=rng.exponential(16,180)
    second=rng.exponential(25,180)
    censor=rng.uniform(9,24,180)
    records=np.c_[censor,first,second]
    return records.min(axis=1),np.argmin(records,axis=1)


def event_outcomes(kind):
    duration,event=competing_data()
    fig,ax=panel()
    if kind=="cumulative-incidence":
        event_time=np.unique(duration[event>0])
        at_risk=np.array([np.sum(duration>=q) for q in event_time])
        outcomes=np.array([[np.sum((duration==q)&(event==i)) for q in event_time] for i in [1,2]])
        s=np.r_[1,np.cumprod(1-outcomes.sum(axis=0)/at_risk)]
        for j,c in enumerate([BLUE,TEAL]):
            curve=np.cumsum(s[:-1]*outcomes[j]/at_risk)
            ax.step(np.r_[0,event_time,duration.max()],np.r_[0,curve,curve[-1]],where="post",
                    color=c,ls="-" if j==0 else "--",label=f"原因 {j+1}")
        ax.set(xlabel="观测时间（月）",ylabel="累积发生概率",ylim=(0,.85))
    elif kind=="hazard-by-interval":
        edges=np.arange(0,25,4)
        history=[]
        for a,b in zip(edges[:-1],edges[1:]):
            exposure=np.maximum(np.minimum(duration,b)-a,0).sum()
            history.append([np.sum((duration>=a)&(duration<b)&(event==j))/exposure for j in (1,2)])
        for i,c in enumerate([BLUE,TEAL]):
            values=np.asarray(history)[:,i]
            ax.step(edges,np.r_[values,values[-1]],where="post",color=c,ls="-" if i==0 else "--",label=f"原因 {i+1}")
        ax.set(xlabel="观测时间（月）",ylabel="每设备月事件率",ylim=(0,None))
    else:
        subset=np.arange(17)
        order=subset[np.argsort(duration[subset])]
        for row,i in enumerate(order):
            c=[MUTED,BLUE,TEAL][event[i]]
            ax.barh(row,duration[i],height=.42,color=c,alpha=.72)
            ax.scatter(duration[i],row,marker=[">","o","D"][event[i]],color=c,s=24)
        for index,name in enumerate(["删失","原因 1","原因 2"]):
            ax.scatter([],[],marker=[">","o","D"][index],color=[MUTED,BLUE,TEAL][index],label=name)
        ax.set(xlabel="观察到的设备时长（月）",ylabel="设备（按时长排序）",yticks=[])
    ax.legend(frameon=False,fontsize=11)
    emit(kind,fig,["时长（月）","状态（0删失，1和2为原因）"],duration,event)


def mean_residual_life():
    size=np.random.default_rng(162).weibull(1.6,280)*15
    age=np.linspace(0,27,39)
    values=[(size[size>a]-a).mean() for a in age]
    n=np.array([(size>a).sum() for a in age])
    fig,ax=panel()
    ax.plot(age,values,color=BLUE,lw=1.8)
    ax.scatter(age,values,s=16+54*n/n.max(),color=BLUE,alpha=.65)
    ax.set(xlabel="已经运行的时间（月）",ylabel="平均剩余寿命（月）",ylim=(0,None))
    emit("mean-residual-life",fig,["完整寿命（月）"],size)


def process_capability():
    values=np.random.default_rng(114).normal(51.1,1.35,170)
    lower,upper=46,54
    m,s=values.mean(),values.std(ddof=1)
    ppk=min(upper-m,m-lower)/(3*s)
    grid=np.linspace(44,56,150)
    fig,ax=panel(grid_axis="y")
    ax.hist(values,bins=19,density=True,color="#7297ba",edgecolor="white")
    ax.plot(grid,norm.pdf(grid,m,s),color=BLUE,lw=1.7,label=f"正态拟合 · Ppk {ppk:.2f}")
    ax.axvline(lower,color=RED,ls="--",label="规格限")
    ax.axvline(upper,color=RED,ls="--")
    ax.set(xlabel="产出测量值",ylabel="密度",ylim=(0,None))
    ax.legend(frameon=False,fontsize=11)
    emit("process-capability",fig,["测量值","规格下限","规格上限"],values,np.full(len(values),lower),np.full(len(values),upper))


def cusum():
    rng=np.random.default_rng(649)
    x=rng.normal(np.r_[np.zeros(45),np.full(38,.64)],1)
    plus,minus=[0.],[0.]
    for value in x:
        plus.append(max(0,plus[-1]+value-.5))
        minus.append(min(0,minus[-1]+value+.5))
    fig,ax=panel()
    index=np.arange(len(x)+1)
    ax.plot(index,plus,color=BLUE,label="向上累计")
    ax.plot(index,minus,color=TEAL,ls="--",label="向下累计")
    for h in [-4.5,4.5]:
        ax.axhline(h,color=RED,ls=":")
    ax.set(xlabel="测量期数",ylabel="双侧累计和")
    ax.legend(frameon=False)
    emit("cusum",fig,["期数","标准化测量","向上累计","向下累计"],index[1:],x,plus[1:],minus[1:])


def hypervolume():
    rng=np.random.default_rng(625)
    ref=np.array([1.4,1.4])
    history=[]
    candidates=[]
    for j in range(1,22):
        a=rng.uniform(.1,1.0,9)
        new=np.c_[a,.19+(1-a)**2+rng.uniform(0,1/(2.5+j),9)]
        new[:,0]+=.4/j
        candidates.extend(map(tuple,new))
        next_y=ref[1]
        area=0.
        for x,y in sorted(candidates):
            if x<ref[0] and y<next_y:
                area+=(ref[0]-x)*(next_y-y)
                next_y=y
        history.append((j,len(candidates),area))
    fig,ax=panel()
    _,budget,volume=np.asarray(history).T
    ax.plot(budget,volume,color=BLUE,lw=2,marker="o",ms=3)
    ax.set(xlabel="已评价的候选数",ylabel="二维支配超体积",ylim=(0,None))
    save_example("hypervolume",fig,["轮次","累积预算","超体积"],history)


def constraint_slack():
    rows=np.array([[2.2,3.9],[3.5,4.4],[3.8,3.1],[4.0,4.4],[4.4,2.7]])
    limits=np.array([8.,11.,5.])
    value=rows@np.array([[1,2,0],[1,1,1]])
    slack=limits-value
    fig,ax=panel(grid_axis="x", margins=(.15, .95, .17, .84))
    ix=np.arange(len(rows))
    for j,color in enumerate([BLUE,TEAL,GOLD]):
        ax.barh(ix+(j-1)*.22,slack[:,j],height=.2,color=color,label=f"约束 {j+1}")
    ax.axvline(0,color=RED,lw=1)
    ax.set(xlabel="剩余约束容量",yticks=ix,yticklabels=[f"方案 {i+1}" for i in ix])
    ax.legend(frameon=False, ncol=3, fontsize=11, loc="lower right", bbox_to_anchor=(1, 1.01))
    emit("constraint-slack",fig,["方案","x","y","余量1","余量2","余量3"],ix+1,*rows.T,*slack.T)


def iteration_trajectory():
    matrix=np.array([[2.7,.72],[.72,.84]])
    start=np.array([2.8,-2.7])
    all_steps=[start.copy()]
    for _ in range(15):
        all_steps.append(all_steps[-1]-.15*(2*matrix@all_steps[-1]))
    moves=np.array(all_steps)
    grid=np.linspace(-3.4,3.4,90)
    x,y=np.meshgrid(grid,grid)
    values=matrix[0,0]*x**2+2*matrix[0,1]*x*y+matrix[1,1]*y**2
    fig,ax=panel()
    ax.contour(x,y,values,levels=[.2,.7,1.5,3,6,12,20],cmap="Blues")
    ax.plot(*moves.T,color=RED,lw=1.45,marker="o",ms=3)
    ax.scatter(*moves[0],color=INK,marker="D",s=35,label="初始点")
    ax.set(xlabel="参数 x",ylabel="参数 y",aspect="equal")
    ax.legend(frameon=False,fontsize=11)
    emit("iteration-trajectory",fig,["迭代","x","y","目标值"],np.arange(len(moves)),*moves.T,np.einsum("ij,jk,ik->i",moves,matrix,moves))


def decision_matrix(kind):
    rng=np.random.default_rng(430)
    scores=np.clip(rng.normal([72,66,84,70],[15,10,8,16],(6,4)),0,100)
    weights=rng.dirichlet([2,2,2,2],160)
    labels=[f"方案 {i+1}" for i in range(6)]
    fig,ax=panel()
    if kind=="decision-matrix":
        ax.grid(False)
        im=ax.imshow(scores,cmap="Blues",vmin=0,vmax=100,aspect="auto")
        for (i,j),v in np.ndenumerate(scores):
            ax.text(j,i,f"{v:.0f}",ha="center",va="center",color="white" if v>67 else INK,fontsize=13)
        ax.set(xticks=range(4),xticklabels=["成本","可靠性","速度","维护性"],yticks=range(6),yticklabels=labels)
        fig.colorbar(im,ax=ax,pad=.025).set_label("同尺度效用分")
        headers=["方案","成本效用","可靠性","速度","维护性"]
        rows=((name,*v) for name,v in zip(labels,scores))
    else:
        utilities=weights@scores.T
        counts=np.bincount(utilities.argmax(axis=1),minlength=6)
        ax.barh(range(6),counts/len(weights),color=BLUE)
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.set(xlabel="权重情景中成为第一名的比例",yticks=range(6),yticklabels=labels,xlim=(0,1.01))
        headers=["权重情景",*[f"权重{i+1}" for i in range(4)],*labels]
        rows=((i,*w,*row) for i,(w,row) in enumerate(zip(weights,utilities),1))
    save_example(kind,fig,headers,rows)


def spatial_data():
    rng=np.random.default_rng(460)
    coords=rng.uniform(0,10,(56,2))
    covariance=np.exp(-cdist(coords,coords)/2.5)
    values=rng.multivariate_normal(np.zeros(len(coords)),covariance+.17*np.eye(len(coords)))
    return coords,values


def spatial_prediction(kind):
    points,y=spatial_data()
    if kind=="semivariogram":
        distance=pdist(points)
        gamma=.5*pdist(y[:,None],metric="sqeuclidean")
        edges=np.linspace(0,10,12)
        ids=np.digitize(distance,edges)-1
        n=np.array([np.sum(ids==i) for i in range(len(edges)-1)])
        d=np.array([distance[ids==i].mean() for i in range(len(n))])
        estimate=np.array([gamma[ids==i].mean() for i in range(len(n))])
        fig,ax=panel()
        ax.scatter(d,estimate,color=BLUE,s=18+75*n/n.max(),label="经验半方差")
        k=np.linspace(0,10,110)
        ax.plot(k,1.17-np.exp(-k/2.5),color=RED,ls="--",label="生成模型")
        ax.set(xlabel="点对间距（公里）",ylabel="半方差",ylim=(0,None))
        ax.legend(frameon=False)
    else:
        coordinates=np.linspace(0,10,52)
        x,z=np.meshgrid(coordinates,coordinates)
        grid=np.c_[x.ravel(),z.ravel()]
        cov=np.exp(-cdist(points,points)/2.5)+np.eye(len(points))*.17
        crossing=np.exp(-cdist(points,grid)/2.5)
        solved=np.linalg.solve(cov,crossing)
        prediction=(y@solved).reshape(x.shape)
        uncertainty=np.sqrt(np.maximum(0,1-np.sum(crossing*solved,axis=0))).reshape(x.shape)
        fig,axes=plt.subplots(1,2,figsize=FIGURE_SIZE,sharex=True,sharey=True)
        fig.subplots_adjust(left=.13, right=.94, bottom=.14, top=.91, wspace=.39)
        for ax,field,variation,label in zip(axes,[prediction,uncertainty],["RdBu","viridis"],["潜在场预测","预测标准差"]):
            im=ax.pcolormesh(x,z,field,cmap=variation,shading="auto")
            ax.scatter(*points.T,s=9,facecolor="white",edgecolor=INK,lw=.48)
            ax.set(title=label,xlabel="东向（公里）",aspect="equal")
            fig.colorbar(im,ax=ax,pad=.03,shrink=.73)
        axes[0].set_ylabel("北向（公里）")
    emit(kind,fig,["东向","北向","观测"],*points.T,y)


def orthogonal_slices():
    g=np.linspace(-2.1,2.1,19)
    u,v,w=np.meshgrid(g,g,g,indexing="ij")
    field=np.exp(-((u-.65)**2+(v+.4)**2+w*w)/.9)+.8*np.exp(-((u+.65)**2+(v-.5)**2+(w-.7)**2)/.50)
    i,j,k=10,7,11
    fig,ax=spatial_axes(square=True)
    cm=plt.get_cmap("viridis")
    scale=Normalize(0,field.max())
    for x,y,z,vals in [(u[i],v[i],w[i],field[i]),(u[:,j],v[:,j],w[:,j],field[:,j]),(u[:,:,k],v[:,:,k],w[:,:,k],field[:,:,k])]:
        ax.plot_surface(x,y,z,facecolors=cm(scale(vals)),rstride=1,cstride=1,shade=False,alpha=.79)
    colorbar(fig,plt.cm.ScalarMappable(norm=scale,cmap=cm),"场强")
    ax.set(xlabel="x",ylabel="y",zlabel="z")
    emit("orthogonal-slices",fig,["x","y","z","场强"],u.ravel(),v.ravel(),w.ravel(),field.ravel())


def isosurface():
    angles=np.linspace(0,2*np.pi,54)
    polar=np.linspace(0,np.pi,31)
    a,b=np.meshgrid(angles,polar)
    fig,ax=spatial_axes(square=True)
    rows=[]
    for level,color,alpha in [(1.,BLUE,.65),(1.75,TEAL,.18)]:
        r=np.sqrt(level)
        x=1.5*r*np.cos(a)*np.sin(b)
        y=1.1*r*np.sin(a)*np.sin(b)
        z=.8*r*np.cos(b)+.14*x
        ax.plot_surface(x,y,z,color=color,shade=True,linewidth=.23,alpha=alpha)
        rows.extend((level,u,v,w) for u,v,w in zip(x.ravel(),y.ravel(),z.ravel()))
    ax.text(0,-.16,1.60,"外层 f = 1.75",color=TEAL,fontsize=10)
    ax.text(0,.07,-1.12,"内层 f = 1",color=BLUE,fontsize=10)
    ax.set(xlabel="x",ylabel="y",zlabel="z",xlim=(-2.1,2.1),ylim=(-2.1,2.1),zlim=(-2.1,2.1))
    save_example("isosurface",fig,["等值","x","y","z"],rows)


def voxel_histogram():
    rng=np.random.default_rng(648)
    samples=np.r_[rng.normal([-.9,0,.45],.62,(320,3)),rng.normal([.8,.6,-.2],.48,(310,3))]
    counts,edges=np.histogramdd(samples,bins=8,range=[(-3,3)]*3)
    shown=counts>=5
    fig,ax=spatial_axes(square=True)
    scale=Normalize(5,counts.max())
    cm=plt.get_cmap("viridis")
    ax.voxels(shown,facecolors=cm(scale(counts)),edgecolor="#d9e8ec",linewidth=.32)
    ax.set(xlabel="变量 A",ylabel="变量 B",zlabel="变量 C",xticks=[0,4,8],yticks=[0,4,8],zticks=[0,4,8],
           xticklabels=[-3,0,3],yticklabels=[-3,0,3],zticklabels=[-3,0,3])
    colorbar(fig,plt.cm.ScalarMappable(norm=scale,cmap=cm),"箱内频数")
    emit("voxel-histogram",fig,["A","B","C"],*samples.T)


def interval_envelope():
    rng=np.random.default_rng(827)
    a,b=np.meshgrid(np.linspace(-1.5,1.5,7),np.linspace(-1.5,1.5,7))
    x=np.c_[np.ones(a.size),a.ravel(),b.ravel(),(a*b).ravel()]
    y=x @ [4.2,1.2,-.74,.62]+rng.normal(0,.43,len(x))
    inverse=np.linalg.inv(x.T@x)
    beta=np.linalg.lstsq(x,y,rcond=None)[0]
    df=len(x)-x.shape[1]
    s=np.sqrt(np.sum((y-x@beta)**2)/df)
    grid=np.linspace(-1.5,1.5,28)
    gx,gy=np.meshgrid(grid,grid)
    design=np.c_[np.ones(gx.size),gx.ravel(),gy.ravel(),(gx*gy).ravel()]
    pred=(design@beta).reshape(gx.shape)
    h=np.einsum("ij,jk,ik->i",design,inverse,design).reshape(gx.shape)
    margin=t.ppf(.975,df)*s*np.sqrt(1+h)
    fig,ax=spatial_axes()
    ax.plot_surface(gx,gy,pred-margin,color=TEAL,alpha=.27,rstride=2,cstride=2)
    ax.plot_surface(gx,gy,pred+margin,color=TEAL,alpha=.27,rstride=2,cstride=2)
    ax.plot_wireframe(gx,gy,pred,color=BLUE,rstride=4,cstride=4,lw=.8)
    ax.set(xlabel="因素 A",ylabel="因素 B",zlabel="响应")
    emit("interval-envelope-3d",fig,["因素 A","因素 B","响应"],a.ravel(),b.ravel(),y)


def residual_vectors():
    rng=np.random.default_rng(652)
    x,y,z=np.meshgrid(np.linspace(-1.4,1.4,3),np.linspace(-1.4,1.4,3),[-.65,.65])
    predicted=np.c_[x.ravel(),y.ravel(),z.ravel()]
    actual=predicted+np.c_[.28*predicted[:,1],.16+.18*predicted[:,0],-.1*predicted[:,2]]+rng.normal(0,.055,predicted.shape)
    errors=actual-predicted
    fig,ax=spatial_axes(square=True)
    ax.scatter(*predicted.T,color=BLUE,marker="o",s=17,depthshade=False,label="预测")
    ax.scatter(*actual.T,color=TEAL,marker="s",s=17,depthshade=False,label="观测")
    ax.quiver(*predicted.T,*errors.T,length=1,normalize=False,color=RED,arrow_length_ratio=.25)
    ax.set(xlabel="x（米）",ylabel="y（米）",zlabel="z（米）",xlim=(-2,2),ylim=(-2,2),zlim=(-2,2))
    ax.legend(frameon=False,fontsize=10,loc="upper left")
    emit("residual-vectors-3d",fig,["预测x","预测y","预测z","观测x","观测y","观测z"],*predicted.T,*actual.T)


def unit_sphere():
    rng=np.random.default_rng(68)
    directions=np.r_[rng.normal([.8,0,1],.37,(65,3)),rng.normal([-.7,-.55,.60],.40,(65,3))]
    unit=directions/np.linalg.norm(directions,axis=1,keepdims=True)
    a,b=np.meshgrid(np.linspace(0,2*np.pi,40),np.linspace(0,np.pi,24))
    fig,ax=spatial_axes(square=True)
    ax.plot_wireframe(np.cos(a)*np.sin(b),np.sin(a)*np.sin(b),np.cos(b),rstride=4,cstride=5,color=MUTED,alpha=.26,lw=.55)
    for d,c,m in [(unit[:65],BLUE,"o"),(unit[65:],TEAL,"s")]:
        ax.scatter(*d.T,color=c,marker=m,s=18,alpha=.75,depthshade=False)
    ax.set(xlabel="单位方向 x",ylabel="单位方向 y",zlabel="单位方向 z",xlim=(-1,1),ylim=(-1,1),zlim=(-1,1))
    emit("unit-sphere-directions",fig,["原向量 x","原向量 y","原向量 z"],*directions.T)


def flowlines():
    time=np.linspace(0,8,200)
    fig,ax=spatial_axes()
    rows=[]
    for i,(radius,phase,c) in enumerate([(.65,0,BLUE),(1.1,1.65,TEAL),(1.6,3.05,GOLD)],1):
        a=phase+.85*time
        x,y,z=radius*np.cos(a),radius*np.sin(a),.27*time
        ax.plot(x,y,z,color=c,lw=1.65)
        ax.scatter(x[0],y[0],z[0],color=c,marker="D",s=36)
        rows.extend((i,t0,a0,b0,c0) for t0,a0,b0,c0 in zip(time,x,y,z))
    ax.set(xlabel="x（米）",ylabel="y（米）",zlabel="z（米）",xlim=(-1.75,1.75),ylim=(-1.75,1.75))
    save_example("flowlines-3d",fig,["种子","时间","x","y","z"],rows)


PLOTS={
    **{s:(event_outcomes,s) for s in ("cumulative-incidence","hazard-by-interval","swimmer")},
    "mean-residual-life": (mean_residual_life,), "process-capability": (process_capability,), "cusum": (cusum,),
    "hypervolume": (hypervolume,), "constraint-slack": (constraint_slack,), "iteration-trajectory": (iteration_trajectory,),
    "decision-matrix": (decision_matrix,"decision-matrix"), "scenario-robustness": (decision_matrix,"scenario-robustness"),
    "semivariogram": (spatial_prediction,"semivariogram"), "kriging-map": (spatial_prediction,"kriging-map"),
    "orthogonal-slices": (orthogonal_slices,), "isosurface": (isosurface,), "voxel-histogram": (voxel_histogram,),
    "interval-envelope-3d": (interval_envelope,), "residual-vectors-3d": (residual_vectors,),
    "unit-sphere-directions": (unit_sphere,), "flowlines-3d": (flowlines,),
}
