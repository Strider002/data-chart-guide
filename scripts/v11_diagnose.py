"""Model explanation, Bayesian diagnostics and unsupervised validation."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.ticker import LogFormatter
from scipy.cluster.hierarchy import cophenet, linkage
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist, squareform
from scipy.stats import rankdata
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.metrics import adjusted_rand_score

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, MUTED, PALE, RED, TEAL, panel, save_example
from v1_domains import cluster_data
from v1_exploration import emit


def regression_design():
    rng=np.random.default_rng(65)
    x=rng.normal(size=(120,5))
    x[:,1]=.78*x[:,0]+.4*x[:,1]
    x=(x-x.mean(axis=0))/x.std(axis=0,ddof=1)
    y=x @ [1.8,-.75,.91,0,.1]+rng.normal(0,.64,len(x))
    return x,y


def coefficient_path(kind):
    x,y=regression_design()
    alpha=np.geomspace(.001,2,48) if kind=="lasso-path" else np.geomspace(.01,2400,54)
    model=Lasso if kind=="lasso-path" else Ridge
    values=np.array([model(alpha=a).fit(x,y).coef_ for a in alpha])
    fig,ax=panel()
    for j in range(5):
        ax.plot(alpha,values[:,j],color=[BLUE,TEAL,RED,GOLD,INK][j],ls=["-","--","-.",":","-"][j],label=f"变量 {'ABCDE'[j]}")
    ax.axhline(0,color=MUTED,ls=":")
    ax.set(xlabel="惩罚参数 α（对数轴）",ylabel="标准化输入的系数",xscale="log")
    ax.xaxis.set_major_formatter(LogFormatter())
    ax.legend(frameon=False,fontsize=10,ncol=2)
    emit(kind,fig,["惩罚参数",*list("ABCDE")],alpha,*values.T)


def coefficient_bootstrap():
    x,y=regression_design()
    rng=np.random.default_rng(723)
    estimates=[]
    for _ in range(500):
        i=rng.choice(len(y),len(y))
        estimates.append(LinearRegression().fit(x[i],y[i]).coef_)
    estimates=np.asarray(estimates)
    lo,mid,hi=np.quantile(estimates,[.025,.5,.975],axis=0)
    fig,ax=panel(grid_axis="x")
    ax.axvline(0,color=MUTED,ls=":")
    ax.errorbar(mid,range(5),xerr=[mid-lo,hi-mid],fmt="o",color=BLUE,capsize=4)
    ax.set(xlabel="系数的 Bootstrap 中位数与 95% 百分位区间",yticks=range(5),yticklabels=list("ABCDE"))
    emit("coefficient-bootstrap",fig,["轮次",*list("ABCDE")],np.arange(1,len(estimates)+1),*estimates.T)


def two_way_pdp():
    rng=np.random.default_rng(42)
    x=rng.uniform(-2,2,(400,3))
    y=1.8*x[:,0]*x[:,1]+.6*x[:,0]**2-.55*x[:,1]+x[:,2]+rng.normal(0,.5,len(x))
    model=RandomForestRegressor(n_estimators=42,min_samples_leaf=5,random_state=22).fit(x,y)
    grid=np.linspace(-1.85,1.85,25)
    a,b=np.meshgrid(grid,grid)
    background=x[:80,2]
    inputs=np.c_[np.repeat(a.ravel(),len(background)),np.repeat(b.ravel(),len(background)),np.tile(background,a.size)]
    predicted=model.predict(inputs).reshape(a.size,len(background)).mean(axis=1).reshape(a.shape)
    fig,ax=panel()
    ax.grid(False)
    im=ax.contourf(a,b,predicted,levels=13,cmap="viridis")
    fig.colorbar(im,ax=ax,pad=.025).set_label("背景平均预测")
    ax.set(xlabel="变量 A 的替换值",ylabel="变量 B 的替换值")
    emit("two-way-pdp",fig,["A","B","C","响应"],*x.T,y)


def residual_spatial():
    rng=np.random.default_rng(397)
    x,y=rng.uniform(0,10,(2,120))
    measured=1.2+.3*x-.23*y+2.7*np.exp(-((x-6.7)**2+(y-6)**2)/3.5)+rng.normal(0,.4,len(x))
    residual=measured-LinearRegression().fit(np.c_[x,y],measured).predict(np.c_[x,y])
    fig,ax=panel()
    limit=np.max(np.abs(residual))
    for positive,mark in [(False,"v"),(True,"o")]:
        keep=(residual>=0)==positive
        image=ax.scatter(x[keep],y[keep],c=residual[keep],marker=mark,s=23+33*np.abs(residual[keep]),
                         cmap="RdBu",vmin=-limit,vmax=limit,edgecolor="#47586b",lw=.45)
    ax.set(xlabel="东向位置（km）",ylabel="北向位置（km）",aspect="equal")
    fig.colorbar(image,ax=ax,pad=.027).set_label("拟合残差")
    emit("residual-spatial",fig,["东向坐标","北向坐标","观测值","空间残差"],x,y,measured,residual)


def mcmc_rank():
    rng=np.random.default_rng(842)
    chains=[]
    for shift in [0,0,0,.75]:
        x=np.zeros(210)
        for k in range(1,len(x)):
            x[k]=.50*x[k-1]+rng.normal(0,np.sqrt(.75))
        chains.append(x[30:]+shift)
    chains=np.asarray(chains)
    ranks=rankdata(chains.ravel()).reshape(chains.shape)
    edges=np.linspace(.5,chains.size+.5,13)
    fig,axes=plt.subplots(2,2,figsize=FIGURE_SIZE,sharex=True,sharey=True)
    fig.subplots_adjust(left=.13,right=.95,bottom=.15,top=.91,hspace=.34)
    for j,ax in enumerate(axes.flat):
        ax.hist(ranks[j],bins=edges,color=RED if j==3 else BLUE,edgecolor="white")
        ax.axhline(chains.shape[1]/12,color=MUTED,ls="--",lw=1)
        ax.set_title(f"链 {j+1}",fontsize=12)
    fig.supxlabel("所有链合并后的秩",fontsize=13)
    fig.supylabel("箱内次数",fontsize=13)
    emit("mcmc-rank",fig,[f"链{i+1}" for i in range(4)],*chains)


def posterior_predictive():
    rng=np.random.default_rng(839)
    values=rng.gamma(2.5,1.15,60)
    noise=1.75
    posterior_sd=1/np.sqrt(len(values)/noise**2+1/4**2)
    posterior_mean=posterior_sd**2*values.sum()/noise**2
    theta=rng.normal(posterior_mean,posterior_sd,1400)
    replicas=rng.normal(theta[:,None],noise,(len(theta),len(values)))
    excess=(replicas>6).sum(axis=1)
    observed=(values>6).sum()
    fig,ax=panel(grid_axis="y")
    ax.hist(excess,bins=np.arange(-.5,max(excess.max(),observed)+1.6),color="#789aba",edgecolor="white")
    ax.axvline(observed,color=RED,lw=1.8,label="真实样本中的超阈值个数")
    ax.set(xlabel="每组超过 6 的记录数",ylabel="预测复制组数",ylim=(0,None))
    ax.legend(frameon=False,fontsize=10)
    emit("posterior-predictive",fig,["复制轮次","超过阈值的数量","原样本计数"],np.arange(1,len(excess)+1),excess,np.full(len(excess),observed))


def sobol():
    # Independent U(-1, 1) inputs in 2A + B + 2AB + 0.5C.
    main=np.array([4/3,1/3,.25/3])
    interaction=4/9
    total=main+np.array([interaction,interaction,0])
    variance=main.sum()+interaction
    fig,ax=panel(grid_axis="y")
    pos=np.arange(3)
    ax.bar(pos-.16,main/variance,width=.29,color=BLUE,label="一阶指数")
    ax.bar(pos+.16,total/variance,width=.29,color=TEAL,hatch="//",label="总效应指数")
    ax.set(xticks=pos,xticklabels=list("ABC"),ylabel="方差份额",ylim=(0,1))
    ax.legend(frameon=False)
    emit("sobol",fig,["变量","一阶效应","总效应"],list("ABC"),main/variance,total/variance)


def likelihood_contour():
    values=np.random.default_rng(638).normal(4,1.4,55)
    x=np.linspace(3.15,4.98,90)
    y=np.linspace(.75,2.35,85)
    m,s=np.meshgrid(x,y)
    logl=-len(values)*np.log(s)-np.sum((values-m[...,None])**2,axis=-1)/(2*s**2)
    mle_m,mle_s=values.mean(),values.std()
    best=-len(values)*np.log(mle_s)-len(values)/2
    fig,ax=panel()
    levels=ax.contour(m,s,best-logl,levels=[.5,2,4,8,14],cmap="Blues")
    ax.clabel(levels,fontsize=11,fmt="%g")
    ax.scatter(mle_m,mle_s,color=RED,marker="D",s=33)
    ax.set(xlabel="假设均值 μ",ylabel="假设标准差 σ")
    emit("likelihood-contour",fig,["观测"],values)


def reconstruction():
    rng=np.random.default_rng(76)
    axes=np.array([[1,.6,.38,0],[.1,1,.34,0]])
    fit=rng.normal(size=(260,2))@axes+rng.normal(0,.12,(260,4))
    test=rng.normal(size=(120,2))@axes+rng.normal(0,.12,(120,4))
    test[17::21,3]+=rng.uniform(.7,1.4,len(test[17::21]))
    model=PCA(2).fit(fit)
    rebuilt=model.inverse_transform(model.transform(test))
    error=np.mean((test-rebuilt)**2,axis=1)
    fit_error=np.mean((fit-model.inverse_transform(model.transform(fit)))**2,axis=1)
    threshold=np.quantile(fit_error,.98)
    times=np.arange(1,len(test)+1)
    fig,ax=panel()
    mark=error>threshold
    ax.scatter(times[~mark],error[~mark],color=BLUE,s=20)
    ax.scatter(times[mark],error[mark],color=RED,marker="D",s=26)
    ax.axhline(threshold,color=MUTED,ls="--",label="训练误差 P98")
    ax.set(xlabel="测试样本序号",ylabel="每个样本重构 MSE")
    ax.legend(frameon=False,fontsize=10)
    emit("pca-reconstruction",fig,["样本","测试 MSE","训练设定阈值"],times,error,np.full(len(error),threshold))


def cluster_stability(kind):
    x,origin=cluster_data()
    rng=np.random.default_rng(845)
    k_range=range(2,7) if kind=="cluster-stability" else [3]
    assignments={}
    for k in k_range:
        predictions=[]
        for i in range(14):
            train=rng.choice(len(x),77,replace=False)
            model=KMeans(n_clusters=k,n_init=7,random_state=i).fit(x[train])
            predictions.append(model.predict(x))
        assignments[k]=np.asarray(predictions)
    fig,ax=panel()
    if kind=="cluster-stability":
        rows=[]
        for k,labels in assignments.items():
            scores=[adjusted_rand_score(a,b) for a,b in zip(labels[::2],labels[1::2])]
            rows.extend((k,i+1,v) for i,v in enumerate(scores))
        for k in k_range:
            values=[r[-1] for r in rows if r[0]==k]
            ax.scatter([k]*len(values),values,color=BLUE,alpha=.64,s=23)
            ax.scatter(k,np.median(values),color=RED,marker="D",s=32)
        ax.set(xlabel="候选簇数",ylabel="独立子样本拟合的配对 ARI",xticks=list(k_range),ylim=(0,1.05))
        header=["簇数","配对编号","ARI"]
    else:
        labels=assignments[3]
        matrix=(labels[:,:,None]==labels[:,None,:]).mean(axis=0)
        order=np.argsort(origin,kind="stable")
        im=ax.imshow(matrix[np.ix_(order,order)],vmin=0,vmax=1,cmap="Blues")
        ax.grid(False)
        fig.colorbar(im,ax=ax,pad=.025).set_label("同簇频率")
        ax.set(xlabel="按模拟组排序的样本",ylabel="同一排序的样本")
        header=["排序位置",*[f"运行{i+1}" for i in range(len(labels))]]
        rows=((i+1,*labels[:,j]) for i,j in enumerate(order))
    save_example(kind,fig,header,rows)


def geometric_view(kind):
    x,origin=cluster_data()
    fig,ax=panel()
    if kind=="cophenetic":
        distances=pdist(x)
        r,c=cophenet(linkage(x,method="average"),distances)
        ax.scatter(distances,c,alpha=.22,color=BLUE,s=13)
        ax.plot([0,max(distances)],[0,max(distances)],color=RED,ls="--")
        ax.set(xlabel="样本对原始距离",ylabel=f"合并高度（相关 {r:.2f}）")
        emit(kind,fig,["原始距离","树上距离"],distances,c)
    else:
        if kind=="mds":
            n=len(x); distances=squareform(pdist(x))
            center=np.eye(n)-np.ones((n,n))/n
            eig,vec=np.linalg.eigh(-.5*center@(distances**2)@center)
            coords=vec[:,-2:][:,::-1]*np.sqrt(eig[-2:][::-1])
        else:
            coords=PCA(2).fit_transform(x)
            origin=KMeans(n_clusters=3,n_init=10,random_state=42).fit_predict(coords)
        for i,c in enumerate((BLUE,TEAL,GOLD)):
            selected=coords[origin==i]
            ax.scatter(*selected.T,color=c,alpha=.68,s=22,label=f"组 {i+1}",marker=["o","s","^"][i])
            if kind=="cluster-envelopes" and len(selected)>=3:
                hull=ConvexHull(selected)
                ax.add_patch(Polygon(selected[hull.vertices],closed=True,facecolor=c,alpha=.13,edgecolor=c))
        ax.set(xlabel="二维坐标 1",ylabel="二维坐标 2",aspect="equal")
        ax.legend(frameon=False,fontsize=10)
        emit(kind,fig,["组","坐标 1","坐标 2"],origin+1,*coords.T)


PLOTS={
    "lasso-path": (coefficient_path,"lasso-path"), "ridge-trace": (coefficient_path,"ridge-trace"),
    "coefficient-bootstrap": (coefficient_bootstrap,), "two-way-pdp": (two_way_pdp,),
    "residual-spatial": (residual_spatial,), "mcmc-rank": (mcmc_rank,),
    "posterior-predictive": (posterior_predictive,), "sobol": (sobol,), "likelihood-contour": (likelihood_contour,),
    "pca-reconstruction": (reconstruction,), "cluster-stability": (cluster_stability,"cluster-stability"),
    "consensus-matrix": (cluster_stability,"consensus-matrix"),
    "mds": (geometric_view,"mds"), "cophenetic": (geometric_view,"cophenetic"), "cluster-envelopes": (geometric_view,"cluster-envelopes"),
}
