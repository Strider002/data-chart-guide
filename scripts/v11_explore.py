"""Additional examples for distributions, inference and variable relationships."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Polygon, Rectangle
from matplotlib.path import Path
from matplotlib.ticker import LogFormatter, PercentFormatter
from scipy.stats import gaussian_kde, norm, t
from sklearn.feature_selection import mutual_info_regression

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, LINE, MUTED, PALE, RED, TEAL, panel, save_example
from v1_exploration import emit


def ridgeline():
    rng = np.random.default_rng(771)
    groups = [rng.normal(18 + j * .8, 2 + .23 * j, 100) for j in range(6)]
    grid = np.linspace(8, 38, 130)
    fig, ax = panel(grid_axis="x")
    height = max(gaussian_kde(values)(grid).max() for values in groups)
    for i, values in enumerate(groups):
        base = np.full(grid.size, i)
        upper = base + .88 * gaussian_kde(values)(grid) / height
        ax.fill_between(grid, base, upper, color=BLUE, alpha=.17 + .07 * i)
        ax.plot(grid, upper, color=BLUE, lw=1.25)
    ax.set(xlabel="耗时（分钟）", yticks=range(6), yticklabels=[f"批次 {i+1}" for i in range(6)])
    save_example("ridgeline", fig, ["批次", "耗时（分钟）"], ((i,v) for i,g in enumerate(groups,1) for v in g))


def probability_pairs(kind):
    rng = np.random.default_rng(174)
    first = rng.standard_t(4, 90)
    ordered = np.sort(first)
    theoretical = (np.arange(len(first)) + .5) / len(first)
    fig, ax = panel()
    if kind == "pp-plot":
        x, y = norm.cdf((ordered-first.mean())/first.std(ddof=1)), theoretical
        ax.set(xlabel="拟合正态累计概率", ylabel="经验累计概率", xlim=(0,1), ylim=(0,1))
        limit = [0,1]
    else:
        second = rng.normal(0, .85, 130)
        probability = np.linspace(.02,.98,48)
        x,y = np.quantile(second, probability),np.quantile(first, probability)
        ax.set(xlabel="样本 B 分位数", ylabel="样本 A 分位数")
        limit = [min(x.min(),y.min()),max(x.max(),y.max())]
    ax.plot(limit,limit,color=RED,ls="--",lw=1.1)
    ax.scatter(x,y,color=BLUE,s=25,alpha=.75)
    emit(kind,fig,["横轴统计量","纵轴统计量"],x,y)


def pareto_chart():
    names = ["接口","超时","配置","权限","同步","格式"]
    counts = np.array([82,63,38,24,13,8])
    cumulative = np.cumsum(counts) / counts.sum()
    fig,ax = panel(grid_axis="y",margins=(.13,.86,.17,.93))
    ix = np.arange(len(names))
    ax.bar(ix,counts,color="#567da5",width=.64)
    ax.set(xticks=ix,xticklabels=names,ylabel="问题数",ylim=(0,100))
    secondary = ax.twinx()
    secondary.plot(ix,cumulative,color=RED,marker="o",markersize=4)
    secondary.axhline(.8,color=MUTED,ls=":",lw=1)
    secondary.set(ylabel="累计占比",ylim=(0,1.04))
    secondary.yaxis.set_major_formatter(PercentFormatter(1))
    emit("pareto-chart",fig,["问题类别","次数","累计占比"],names,counts,cumulative)


def lorenz():
    rng = np.random.default_rng(71)
    groups=[rng.lognormal(2,.35,220),rng.lognormal(2,.82,220)]
    p=np.arange(221)/220
    fig,ax=panel()
    ax.plot([0,1],[0,1],color=MUTED,ls=":",label="完全均等")
    for i,(values,color) in enumerate(zip(groups,[BLUE,TEAL]),1):
        share=np.r_[0,np.cumsum(np.sort(values))/values.sum()]
        ax.plot(p,share,color=color,ls="-" if i==1 else "--",label=f"样本 {i}")
    ax.set(xlabel="排序后的累积样本比例",ylabel="累积总量比例",xlim=(0,1),ylim=(0,1))
    ax.legend(frameon=False,loc="upper left")
    emit("lorenz",fig,["样本 A","样本 B"],*groups)


def bivariate_frequency():
    rng=np.random.default_rng(342)
    xy=rng.multivariate_normal([0,0],[[1,.62],[.62,1.4]],1300)
    fig,ax=panel()
    ax.grid(False)
    _,_,_,image=ax.hist2d(*xy.T,bins=18,cmap="Blues")
    fig.colorbar(image,ax=ax,pad=.02).set_label("格内观测数")
    ax.set(xlabel="标准测量 A",ylabel="标准测量 B")
    emit("bivariate-frequency",fig,["A","B"],*xy.T)


def mean_variance():
    rng=np.random.default_rng(28)
    means=np.geomspace(.7,60,55)
    samples=rng.negative_binomial(7,7/(7+means[:,None]),size=(len(means),45))
    m,v=samples.mean(axis=1),samples.var(axis=1,ddof=1)
    grid=np.geomspace(m.min(),m.max(),120)
    fig,ax=panel()
    ax.scatter(m,v,color=BLUE,alpha=.7,s=26)
    ax.plot(grid,grid,color=RED,ls="--",label="Poisson 参考")
    ax.set(xscale="log",yscale="log",xlabel="组内均值",ylabel="组内样本方差")
    ax.xaxis.set_major_formatter(LogFormatter())
    ax.yaxis.set_major_formatter(LogFormatter())
    ax.legend(frameon=False)
    save_example("mean-variance",fig,["组","重复","计数 c"],((i,j,k) for i,g in enumerate(samples,1) for j,k in enumerate(g,1)))


def upset():
    rng=np.random.default_rng(739)
    status=rng.random((320,4))<np.array([.5,.37,.46,.30])
    patterns,count=np.unique(status,axis=0,return_counts=True)
    selected=np.argsort(-count[patterns.any(axis=1)])[:10]
    p=patterns[patterns.any(axis=1)][selected]
    n=count[patterns.any(axis=1)][selected]
    fig,(bars,marks)=plt.subplots(2,1,sharex=True,figsize=FIGURE_SIZE,
                                  gridspec_kw={"height_ratios":[2.3,1]})
    fig.subplots_adjust(left=.15,right=.95,top=.93,bottom=.11,hspace=.11)
    bars.bar(range(len(n)),n,color=BLUE)
    bars.set_ylabel("精确交集大小")
    for j,col in enumerate(p):
        active=np.flatnonzero(col)
        marks.scatter([j]*4,np.arange(4),s=18,color=LINE)
        marks.plot([j,j],[active[0],active[-1]],color=INK,lw=1)
        marks.scatter([j]*len(active),active,s=32,color=BLUE)
    marks.set(yticks=np.arange(4),yticklabels=list("ABCD"),xticks=[],ylim=(3.6,-.6))
    for ax in (bars,marks):
        ax.spines[["top","right"]].set_visible(False)
    save_example("upset",fig,list("ABCD"),status.astype(int))


def sankey():
    counts=np.array([[35,13,5],[9,23,15],[4,9,27]])
    labels_left=["甲","乙","丙"]
    labels_right=["留下","转组","退出"]
    palette=[BLUE,TEAL,GOLD]
    width=counts/counts.sum()*.82
    left=np.r_[.02,np.cumsum(width.sum(axis=1))[:-1]+.02]+np.arange(3)*.055
    right=np.r_[.02,np.cumsum(width.sum(axis=0))[:-1]+.02]+np.arange(3)*.055
    fig,ax=panel()
    for i in range(3):
        ax.add_patch(Rectangle((.08,left[i]),.035,width[i].sum(),color=palette[i]))
        ax.text(.065,left[i]+width[i].sum()/2,labels_left[i],ha="right",va="center")
        ax.add_patch(Rectangle((.88,right[i]),.035,width[:,i].sum(),color=MUTED))
        ax.text(.93,right[i]+width[:,i].sum()/2,labels_right[i],ha="left",va="center")
    for i,row in enumerate(width):
        for j,w in enumerate(row):
            y=left[i]+row[:j].sum()
            z=right[j]+width[:i,j].sum()
            points=[(.115,y),(.38,y),(.60,z),(.88,z),(.88,z+w),(.60,z+w),(.38,y+w),(.115,y+w),(.115,y)]
            codes=[Path.MOVETO,*([Path.CURVE4]*3),Path.LINETO,*([Path.CURVE4]*3),Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(points,codes),facecolor=palette[i],edgecolor="none",alpha=.44))
    ax.set(xlim=(0,1.04),ylim=(0,1),xticks=[],yticks=[])
    ax.set_axis_off()
    save_example("sankey",fig,["起点","终点","人数"],((a,b,counts[i,j]) for i,a in enumerate(labels_left) for j,b in enumerate(labels_right)))


def likert():
    counts=np.array([[10,19,22,43,26],[21,22,17,40,20],[8,13,28,42,29],[19,26,32,29,14]])
    shares=counts/counts.sum(axis=1,keepdims=True)
    offset=-(shares[:,:2].sum(axis=1)+shares[:,2]/2)
    fig,ax=panel(grid_axis="x",margins=(.18,.95,.19,.86))
    for i,(label,color) in enumerate(zip(["很不同意","不同意","中立","同意","很同意"],["#963f44","#d48f8a","#dddfe7","#71a5a2",TEAL])):
        ax.barh(np.arange(4),shares[:,i],left=offset+shares[:,:i].sum(axis=1),color=color,label=label)
    ax.axvline(0,color=INK,lw=.9)
    ax.set(xlabel="回答占比",yticks=np.arange(4),yticklabels=["题项 1","题项 2","题项 3","题项 4"],xlim=(-.8,.8))
    ax.set_xticks([-.75,-.5,-.25,0,.25,.5,.75],["75%","50%","25%","0","25%","50%","75%"])
    ax.legend(frameon=False,ncols=5,loc="lower center",bbox_to_anchor=(.5,1.),fontsize=10)
    save_example("likert",fig,["题项","很不同意","不同意","中立","同意","很同意"],((i,*p) for i,p in enumerate(counts,1)))


def simultaneous_tests(kind):
    rng=np.random.default_rng(271)
    baseline=rng.uniform(4,14,230)
    truth=rng.choice([0.,-.72,.8],len(baseline),p=[.80,.10,.10])
    change=truth+rng.normal(0,.29,len(baseline))
    p=2*norm.sf(np.abs(change/.29))
    order=np.argsort(p)
    adj=np.empty(len(p))
    adj[order]=np.minimum(1,np.minimum.accumulate((p[order]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1])
    fig,ax=panel()
    if kind=="volcano":
        x,y=change,-np.log10(adj)
        ax.axhline(-np.log10(.05),color=TEAL,ls="--",lw=1)
        ax.axvline(0,color=MUTED,ls=":")
        ax.set(xlabel="B − A（log₂ 单位）",ylabel="−log₁₀(BH 校正 p)")
    else:
        x,y=baseline+change/2,change
        ax.axhline(0,color=TEAL,ls="--",lw=1)
        ax.set(xlabel="两条件平均强度（log₂）",ylabel="B − A（log₂）")
    focus=adj<.05
    ax.scatter(x[~focus],y[~focus],color=BLUE,s=15,alpha=.45,label="其余")
    ax.scatter(x[focus],y[focus],color=RED,marker="D",s=19,label="BH 校正 p < 0.05")
    ax.legend(frameon=False,fontsize=11)
    emit(kind,fig,["条件 A（log2）","条件 B（log2）","p","BH校正p"],baseline,baseline+change,p,adj)


def balance():
    rng=np.random.default_rng(95)
    x=rng.normal(size=(650,5))
    from scipy.special import expit
    probability=expit(x @ [.8,-.55,.4,0,.16])
    treated=rng.binomial(1,probability).astype(bool)
    weights=np.where(treated,1/probability,1/(1-probability))
    scale=np.sqrt((x[treated].var(axis=0,ddof=1)+x[~treated].var(axis=0,ddof=1))/2)
    raw=(x[treated].mean(axis=0)-x[~treated].mean(axis=0))/scale
    after=(np.average(x[treated],axis=0,weights=weights[treated])-np.average(x[~treated],axis=0,weights=weights[~treated]))/scale
    fig,ax=panel(grid_axis="x")
    order=np.arange(len(raw))
    ax.scatter(np.abs(raw),order,color=BLUE,marker="o",label="加权前")
    ax.scatter(np.abs(after),order,color=RED,marker="D",label="加权后")
    ax.axvline(.1,color=MUTED,ls="--")
    ax.set(xlabel="绝对标准化均值差",yticks=order,yticklabels=list("ABCDE"),xlim=(0,None))
    ax.legend(frameon=False)
    emit("standardized-balance",fig,["协变量","加权前SMD","加权后SMD"],list("ABCDE"),raw,after)


def intervention(kind):
    rng=np.random.default_rng(915)
    periods=np.arange(-5,7)
    control=10+.43*periods+rng.normal(0,.2,len(periods))
    effect=np.where(periods>=0,1.2+.38*periods,0)
    treated=11.1+.43*periods+effect+rng.normal(0,.19,len(periods))
    pre=int(np.flatnonzero(periods==-1)[0])
    fig,ax=panel()
    ax.axvline(-.5,color=MUTED,ls=":")
    if kind=="did":
        ax.plot(periods,control,color=BLUE,marker="o",ms=3,label="对照组")
        ax.plot(periods,treated,color=RED,marker="s",ms=3,label="干预组")
        j=periods>=-1
        ax.plot(periods[j],control[j]+treated[pre]-control[pre],color=RED,ls="--",label="平行趋势参考")
        ax.set(ylabel="组均值")
        ax.legend(frameon=False,fontsize=10)
    else:
        difference=(treated-control)-(treated[pre]-control[pre])
        ax.axhline(0,color=MUTED,ls="--")
        ax.plot(periods,difference,color=BLUE,marker="o",lw=1.5)
        ax.scatter(-1,0,color=RED,marker="D")
        ax.set(ylabel="相对基准期的组差")
    ax.set(xlabel="相对干预时点")
    emit(kind,fig,["相对期","对照均值","干预均值"],periods,control,treated)


def randomization_distribution():
    rng=np.random.default_rng(609)
    a=rng.normal(0,1,26); b=rng.normal(.63,1,26)
    joined=np.r_[a,b]
    statistic=b.mean()-a.mean()
    random=np.array([np.diff(rng.permutation(joined).reshape(2,-1).mean(axis=1))[0] for _ in range(2000)])
    fig,ax=panel(grid_axis="y")
    ax.hist(random,bins=29,color="#7295b7",edgecolor="white")
    ax.axvline(statistic,color=RED,lw=1.8,label="观测差")
    ax.axvline(-statistic,color=RED,ls="--",lw=1.2)
    ax.set(xlabel="重新分组后的均值差",ylabel="置换次数")
    ax.legend(frameon=False)
    emit("randomization-distribution",fig,["轮次","置换差","观测差"],np.arange(1,len(random)+1),random,np.full(len(random),statistic))


def relationship_controls(kind):
    rng=np.random.default_rng(62)
    z=rng.normal(size=170)
    x=z+rng.normal(size=len(z))
    y=.75*x+.9*z+rng.normal(0,1,len(z))
    w=.63*x+rng.normal(size=len(z))
    variables=np.c_[x,y,z,w]
    fig,ax=panel()
    if kind=="partial-correlation":
        precision=np.linalg.inv(np.corrcoef(variables,rowvar=False))
        partial=-precision/np.sqrt(np.outer(precision.diagonal(),precision.diagonal()))
        np.fill_diagonal(partial,1)
        ax.grid(False)
        image=ax.imshow(partial,vmin=-1,vmax=1,cmap="RdBu")
        ax.set(xticks=range(4),yticks=range(4),xticklabels=["X","Y","Z","W"],yticklabels=["X","Y","Z","W"])
        for (i,j),value in np.ndenumerate(partial):
            ax.text(j,i,f"{value:.2f}",ha="center",va="center",fontsize=12,color="white" if abs(value)>.70 else INK)
        fig.colorbar(image,ax=ax,pad=.03)
    else:
        design=np.c_[np.ones(len(z)),z,w]
        residuals=variables[:,:2]-design@np.linalg.lstsq(design,variables[:,:2],rcond=None)[0]
        a,b=residuals.T
        grid=np.array([a.min(),a.max()])
        ax.scatter(a,b,color=BLUE,alpha=.6,s=22)
        ax.plot(grid,np.polyval(np.polyfit(a,b,1),grid),color=RED,lw=1.7)
        ax.set(xlabel="X 对 Z、W 回归后的残差",ylabel="Y 对 Z、W 回归后的残差")
    emit(kind,fig,["X","Y","Z","W"],x,y,z,w)


def scatter_groups(kind):
    rng=np.random.default_rng(52)
    group=np.repeat([0,1,2],62)
    x=rng.normal(group*.7,1.05)
    y=np.array([.72,.08,-.62])[group]*x+group*1.5+rng.normal(0,.60,len(x))
    fig=plt.figure(figsize=FIGURE_SIZE)
    if kind=="marginal-scatter":
        layout=fig.add_gridspec(4,4,wspace=.10,hspace=.10,left=.15,bottom=.16,right=.95,top=.94)
        ax=fig.add_subplot(layout[1:,:3]); hx=fig.add_subplot(layout[0,:3],sharex=ax); hy=fig.add_subplot(layout[1:,3],sharey=ax)
        ax.scatter(x,y,color=BLUE,s=17,alpha=.58)
        hx.hist(x,bins=15,color="#678aaf"); hy.hist(y,bins=15,orientation="horizontal",color="#678aaf")
        hx.tick_params(labelbottom=False,labelleft=False); hy.tick_params(labelbottom=False,labelleft=False)
        ax.set(xlabel="指标 X",ylabel="指标 Y")
    else:
        axes=fig.subplots(1,3,sharex=True,sharey=True)
        fig.subplots_adjust(left=.13,bottom=.19,right=.95,top=.86,wspace=.15)
        for i,ax in enumerate(axes):
            q=group==i
            ax.scatter(x[q],y[q],color=[BLUE,TEAL,RED][i],s=18,alpha=.7)
            ax.set(title=f"组 {i+1}",xlabel="指标 X")
        axes[0].set_ylabel("指标 Y")
    emit(kind,fig,["组","X","Y"],group+1,x,y)


def ternary():
    rng=np.random.default_rng(219)
    observed=np.r_[rng.dirichlet([6,3,2],70),rng.dirichlet([2,5,5],70)]
    groups=np.repeat([0,1],70)
    corners=np.array([[0,0],[1,0],[.5,np.sqrt(3)/2]])
    map_xy=observed@corners
    fig,ax=panel()
    ax.add_patch(Polygon(corners,closed=True,fill=False,edgecolor=MUTED,lw=1.5))
    for i,(x,y) in enumerate(corners):
        ax.text(x,y+(.025 if i==2 else -.035),"ABC"[i],ha="center")
    for i in range(2):
        ax.scatter(*map_xy[groups==i].T,color=[BLUE,TEAL][i],marker=["o","s"][i],alpha=.60,s=23,label=f"组 {i+1}")
    ax.set(xlim=(-.07,1.08),ylim=(-.065,.96),aspect="equal")
    ax.set_axis_off()
    ax.legend(frameon=False,loc="upper right")
    emit("ternary",fig,["组","份额 A","份额 B","份额 C"],groups+1,*observed.T)


def network():
    rng=np.random.default_rng(32)
    external=rng.normal(size=(130,3))
    x=external[:,np.repeat(range(3),4)]+rng.normal(0,.62,(130,12))
    r=np.corrcoef(x,rowvar=False)
    theta=np.linspace(0,2*np.pi,12,endpoint=False)
    xy=np.c_[np.cos(theta),np.sin(theta)]
    fig,ax=panel()
    for i,j in zip(*np.where(np.triu(r>=.52,k=1))):
        ax.plot(*xy[[i,j]].T,color="#a8bbc9",lw=1+3*r[i,j])
    for i,(u,v) in enumerate(xy):
        ax.scatter(u,v,color=[BLUE,TEAL,RED][i//4],s=51,zorder=3)
        ax.text(1.13*u,1.13*v,str(i+1),ha="center",va="center",fontsize=11)
    ax.set(xlim=(-1.25,1.25),ylim=(-1.25,1.25),aspect="equal")
    ax.set_axis_off()
    save_example("network",fig,[f"变量 {i+1}" for i in range(12)],x)


def mutual_information():
    rng=np.random.default_rng(430)
    x=rng.normal(size=(400,5))
    y=1.15*x[:,0]**2+.85*x[:,1]+rng.normal(0,.65,len(x))
    m=mutual_info_regression(x,y,n_neighbors=6,random_state=20)
    order=np.argsort(m)
    fig,ax=panel(grid_axis="x")
    ax.barh(range(5),m[order],color=BLUE)
    ax.set(xlabel="近邻估计的互信息（nat）",yticks=range(5),yticklabels=np.array(list("ABCDE"))[order],xlim=(0,None))
    emit("mutual-information",fig,["变量","互信息"],list("ABCDE"),m)


PLOTS = {
    "ridgeline": (ridgeline,), "pp-plot": (probability_pairs,"pp-plot"),
    "qq-two-sample": (probability_pairs,"qq-two-sample"), "pareto-chart": (pareto_chart,),
    "lorenz": (lorenz,), "bivariate-frequency": (bivariate_frequency,), "mean-variance": (mean_variance,),
    "upset": (upset,), "sankey": (sankey,), "likert": (likert,),
    "volcano": (simultaneous_tests,"volcano"), "ma-plot": (simultaneous_tests,"ma-plot"),
    "standardized-balance": (balance,), "event-study": (intervention,"event-study"),
    "did": (intervention,"did"), "randomization-distribution": (randomization_distribution,),
    "partial-correlation": (relationship_controls,"partial-correlation"),
    "added-variable": (relationship_controls,"added-variable"),
    "marginal-scatter": (scatter_groups,"marginal-scatter"), "facet-scatter": (scatter_groups,"facet-scatter"),
    "ternary": (ternary,), "network": (network,), "mutual-information": (mutual_information,),
}
