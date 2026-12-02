"""Cluster evaluation, operations research, reliability, and process control."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.ticker import FuncFormatter, PercentFormatter
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import KMeans
from sklearn.manifold import TSNE

from chart_base import BLUE, GOLD, INK, MUTED, PALE, RED, TEAL, panel, save_example
from v1_exploration import emit


def cluster_data():
    rng=np.random.default_rng(689)
    labels=np.repeat(np.arange(3),35)
    centers=np.array([[-1.6,.6,1.4,.3],[.4,-1.4,-.9,1.2],[1.4,1.1,-.3,-1.35]])
    values=centers[labels]+rng.normal(0,.67,(len(labels),4))
    return (values-values.mean(axis=0))/values.std(axis=0,ddof=1), labels


def elbow():
    x,_=cluster_data()
    k=np.arange(1,10)
    loss=[KMeans(n_clusters=int(i),n_init=10,random_state=42).fit(x).inertia_ for i in k]
    fig,ax=panel(grid_axis="y")
    ax.plot(k,loss,color=BLUE,lw=2,marker="o",markersize=5)
    ax.set(xlabel="簇数 k",ylabel="簇内平方和",xticks=k,ylim=(0,None))
    emit("cluster-elbow",fig,["簇数","簇内平方和"],k,loss)


def embedding():
    x,labels=cluster_data()
    coords=TSNE(n_components=2,perplexity=23,init="pca",learning_rate="auto",random_state=9).fit_transform(x)
    fig,ax=panel()
    for group,(color,shape) in enumerate(zip([BLUE,TEAL,GOLD],["o","s","^"])):
        ax.scatter(*coords[labels==group].T,color=color,marker=shape,s=34,alpha=.75,label=f"模拟组 {group+1}")
    ax.set(xlabel="嵌入坐标 1",ylabel="嵌入坐标 2")
    ax.legend(frameon=False,fontsize=11)
    emit("tsne",fig,["模拟组","嵌入坐标1","嵌入坐标2"],labels+1,*coords.T)


def cluster_heatmap(kind):
    x,_=cluster_data()
    labels=KMeans(n_clusters=3,n_init=10,random_state=54).fit_predict(x)
    fig,ax=panel(margins=(.17,.92,.16,.93))
    ax.grid(False)
    if kind=="cluster-profile":
        matrix=np.stack([x[labels==i].mean(axis=0) for i in range(3)])
        vmin,vmax=-1.65,1.65
        names=list("ABCD")
        row_names=["簇 1","簇 2","簇 3"]
        columns=["簇",*names]
        rows=((i+1,*v) for i,v in enumerate(matrix))
    else:
        corr=np.corrcoef(x,rowvar=False)
        eig,vec=np.linalg.eigh(corr)
        matrix=vec[:,::-1][:,:3]*np.sqrt(eig[::-1][:3])
        for j in range(matrix.shape[1]):
            dominant=np.argmax(np.abs(matrix[:,j]))
            if matrix[dominant,j]<0:
                matrix[:,j]*=-1
        vmin,vmax=-1,1
        names=["PC1","PC2","PC3"]
        row_names=list("ABCD")
        columns=["变量",*names]
        rows=((name,*v) for name,v in zip(row_names,matrix))
    image=ax.imshow(matrix,cmap="RdBu",aspect="auto",norm=TwoSlopeNorm(vmin=vmin,vcenter=0,vmax=vmax))
    for (i,j),v in np.ndenumerate(matrix):
        ax.text(j,i,f"{v:.2f}",ha="center",va="center",color="white" if abs(v)>.65*vmax else INK,fontsize=12)
    ax.set(xticks=np.arange(matrix.shape[1]),xticklabels=names,
           yticks=np.arange(matrix.shape[0]),yticklabels=row_names)
    fig.colorbar(image,ax=ax,pad=.025)
    save_example(kind,fig,columns,rows)


def distance_heatmap():
    data,_=cluster_data()
    data=data[np.r_[0:8,35:43,70:78]]
    order=leaves_list(linkage(data,method="average",optimal_ordering=True))
    matrix=squareform(pdist(data[order]))
    fig,ax=panel(margins=(.16,.92,.17,.93))
    ax.grid(False)
    image=ax.imshow(matrix,cmap="Blues")
    ax.set(xlabel="按平均连接排序的样本",ylabel="同一排序的样本",
           xticks=[0,7,15,23],yticks=[0,7,15,23],xticklabels=[1,8,16,24],yticklabels=[1,8,16,24])
    fig.colorbar(image,ax=ax,pad=.03).set_label("欧氏距离")
    save_example("distance-heatmap",fig,["顺序位置","原样本索引","A","B","C","D"],
                 ((i+1,j+1,*row) for i,(j,row) in enumerate(zip(order,data[order]))))


def convergence():
    initial=np.array([3.,-3.4])
    q=np.array([[3.5,.5],[.5,1.]])
    steps=np.arange(38)
    fig,ax=panel()
    rows=[]
    for rate,color,style in [(.08,BLUE,"-"),(.21,TEAL,"--")]:
        x=initial.copy()
        objective=[]
        for k in steps:
            f=x@q@x
            objective.append(f)
            rows.append((rate,k,f))
            x-=2*rate*(q@x)
        ax.plot(steps,objective,color=color,linestyle=style,label=f"步长 {rate}")
    ax.set(xlabel="迭代次数",ylabel="目标值（对数轴）",yscale="log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"1e{int(round(np.log10(value))):+d}"))
    ax.legend(frameon=False)
    save_example("convergence",fig,["步长","迭代","目标值"],rows)


def feasible_region():
    cross=14/3
    vertices=np.array([[0,0],[7,0],[cross,cross],[0,7]])
    x=np.linspace(0,8,90)
    fig,ax=panel()
    ax.plot(x,14-2*x,color=BLUE,label="2x+y≤14")
    ax.plot(x,(14-x)/2,color=TEAL,ls="--",label="x+2y≤14")
    ax.fill(vertices[:,0],vertices[:,1],color=PALE,edgecolor=BLUE,lw=1.45,label="可行域")
    ax.scatter(cross,cross,marker="D",color=RED,s=55,zorder=3,label="最大化 4x+3y")
    ax.set(xlabel="资源 x",ylabel="资源 y",xlim=(0,8),ylim=(0,8),aspect="equal")
    ax.legend(frameon=False,fontsize=10,loc="upper right")
    emit("feasible-region",fig,["顶点 x","顶点 y","目标值"],*vertices.T,vertices @ [4,3])


def gantt():
    jobs=[("工序 A","设备 1",0,3.4),("工序 B","设备 1",4.2,3.2),("工序 C","设备 2",1.3,3.5),
          ("工序 D","设备 2",5.5,3.4),("工序 E","设备 3",2.1,2.1),("工序 F","设备 3",6.2,3.8)]
    lanes=["设备 1","设备 2","设备 3"]
    fig,ax=panel(grid_axis="x")
    for label,lane,start,duration in jobs:
        y=lanes.index(lane)
        ax.barh(y,duration,left=start,color=[BLUE,TEAL,GOLD][y],height=.5)
        ax.text(start+duration/2,y,label,va="center",ha="center",color="white",fontsize=12)
    ax.set(xlabel="计划时刻（小时）",xlim=(0,10.5),yticks=np.arange(3),yticklabels=lanes,ylim=(2.6,-.6))
    save_example("gantt",fig,["工序","设备","开始时间","持续时间","结束时间"],
                 ((label,lane,start,duration,start+duration) for label,lane,start,duration in jobs))


def survival_data():
    rng=np.random.default_rng(804)
    result=[]
    for scale in [10,15]:
        failure=rng.weibull(1.5,70)*scale
        right=rng.uniform(9,19,len(failure))
        result.append((np.minimum(failure,right), failure<=right))
    return result


def survival_plot(kind):
    results=survival_data()
    fig,ax=panel()
    for i,(duration,event) in enumerate(results):
        time=np.unique(duration[event])
        at_risk=np.array([np.sum(duration>=t) for t in time])
        failures=np.array([np.sum(event & (duration==t)) for t in time])
        term=failures/at_risk
        value=np.cumprod(1-term) if kind=="kaplan-meier" else np.cumsum(term)
        steps=np.r_[1 if kind=="kaplan-meier" else 0,value]
        ax.step(np.r_[0,time,max(duration)],np.r_[steps,steps[-1]],where="post",color=[BLUE,TEAL][i],
                linestyle=["-","--"][i],lw=1.8,label=f"设备组 {i+1}")
        if kind=="kaplan-meier":
            censored=duration[~event]
            ax.scatter(censored,steps[np.searchsorted(time,censored,side="right")],marker="+",
                       color=[BLUE,TEAL][i],s=26)
    ax.set(xlabel="随访时长（月）",ylabel="尚未失效的比例" if kind=="kaplan-meier" else "累计风险",
           ylim=(0,1.035) if kind=="kaplan-meier" else (0,None))
    if kind=="kaplan-meier":
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False)
    save_example(kind,fig,["设备组","观测时长","失效事件（1）"],
                 ((i+1,t,int(d)) for i,(times,events) in enumerate(results) for t,d in zip(times,events)))


def weibull_plot():
    times=np.sort(110*np.random.default_rng(703).weibull(1.85,60))
    ranks=(np.arange(1,len(times)+1)-.3)/(len(times)+.4)
    x=np.log(times)
    y=np.log(-np.log1p(-ranks))
    fig,ax=panel()
    ax.scatter(x,y,color=BLUE,s=23,alpha=.8)
    ax.plot(x,np.polyval(np.polyfit(x,y,1),x),color=RED,ls="--",lw=1.6)
    ax.set(xlabel="失效时间的自然对数",ylabel="ln[-ln(1-累计概率)]")
    emit("weibull",fig,["失效时长","经验位置","对数时长","概率变换"],times,ranks,x,y)


def control_chart():
    rng=np.random.default_rng(711)
    x=np.r_[rng.normal(50,1,30),rng.normal(51.3,.92,24)]
    base=x[:30]
    center=base.mean()
    sigma=np.abs(np.diff(base)).mean()/1.128
    lower,upper=center-3*sigma,center+3*sigma
    n=np.arange(1,len(x)+1)
    out=(x<lower)|(x>upper)
    fig,ax=panel(grid_axis="y")
    ax.plot(n,x,color=BLUE,marker="o",markersize=3,linewidth=1.05,label="观测")
    ax.scatter(n[out],x[out],marker="D",color=RED,s=34,label="超界观测",zorder=3)
    ax.axhline(center,color=TEAL,linewidth=1.1)
    ax.axhline(lower,color=RED,linestyle="--")
    ax.axhline(upper,color=RED,linestyle="--")
    ax.axvline(30.5,color=MUTED,ls=":",label="基线结束")
    ax.set(xlabel="记录序号",ylabel="过程测量值")
    ax.legend(frameon=False,loc="lower right",fontsize=10)
    emit("control-chart",fig,["序号","观测","下控制限","中心线","上控制限"],n,x,np.full(len(n),lower),
         np.full(len(n),center),np.full(len(n),upper))


def plots():
    elbow()
    embedding()
    cluster_heatmap("cluster-profile")
    cluster_heatmap("pca-loading")
    distance_heatmap()
    convergence()
    feasible_region()
    gantt()
    survival_plot("kaplan-meier")
    survival_plot("nelson-aalen")
    weibull_plot()
    control_chart()
