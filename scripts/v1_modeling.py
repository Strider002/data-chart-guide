"""Evaluation, time-series, and model interpretation examples."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.signal import periodogram
from scipy.special import expit
from scipy.stats import norm
from sklearn.datasets import make_classification
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score, validation_curve
from sklearn.tree import DecisionTreeClassifier
from statsmodels.tsa.stattools import pacf

from chart_base import BLUE, GOLD, INK, MUTED, PALE, RED, TEAL, panel, save_example
from v1_exploration import emit


def score_sample():
    rng = np.random.default_rng(219)
    design = rng.normal(size=(840,3))
    p = expit(design @ [1.5,-.9,.74]-.85)
    y = rng.binomial(1,p)
    fitted = LogisticRegression().fit(design[:520],y[:520])
    return y[520:],fitted.predict_proba(design[520:])[:,1]


def score_curves(kind):
    y,p=score_sample()
    fig,ax=panel()
    if kind in ("threshold","ks"):
        threshold=np.r_[0,np.sort(np.unique(p)),1]
        hits=p[None,:]>=threshold[:,None]
        tpr=hits[:,y==1].mean(axis=1)
        fpr=hits[:,y==0].mean(axis=1)
        ax.plot(threshold,tpr,color=BLUE,lw=2,label="真正率")
        if kind=="threshold":
            specificity=1-fpr
            ax.plot(threshold,specificity,color=TEAL,ls="--",lw=2,label="真负率")
            ax.axvline(.5,color=MUTED,ls=":",lw=1)
        else:
            ax.plot(threshold,fpr,color=RED,ls="--",lw=2,label="假正率")
            i=np.argmax(tpr-fpr)
            ax.vlines(threshold[i],fpr[i],tpr[i],color=INK,lw=2,label="最大距离")
        ax.set(xlabel="分类阈值",ylabel="组内比例",xlim=(0,1),ylim=(0,1.025))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    else:
        d=y[np.argsort(p)[::-1]]
        x=np.arange(1,len(d)+1)/len(d)
        cumulative=d.cumsum()/d.sum()
        if kind=="gains":
            ax.plot(np.r_[0,x],np.r_[0,cumulative],color=BLUE,lw=2,label="模型排序")
            ax.plot([0,1],[0,1],color=MUTED,ls="--",label="随机排序参考")
            ax.set(ylabel="累计覆盖的正例比例",ylim=(0,1.025))
            ax.yaxis.set_major_formatter(PercentFormatter(1))
        else:
            ax.plot(x[x>=.05],(cumulative/x)[x>=.05],color=BLUE,lw=2,label="累计提升倍数")
            ax.axhline(1,color=MUTED,ls="--",label="随机排序参考")
            ax.set(ylabel="相对随机排序的倍数",ylim=(0,None))
        ax.set(xlabel="按分数从高到低覆盖的样本比例",xlim=(0,1))
        ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,loc="best",fontsize=12)
    emit(kind,fig,["实际标签","样本外概率"],y,p)


def training_loss():
    rng=np.random.default_rng(723)
    x=rng.normal(size=(250,5))
    y=x @ [2,-1.2,.6,0,1.3]+rng.normal(0,.65,len(x))
    weights=np.zeros(5)
    train=[]
    valid=[]
    for _ in range(55):
        residual=x[:170]@weights-y[:170]
        train.append(np.mean(residual**2))
        valid.append(np.mean((x[170:]@weights-y[170:])**2))
        weights-=.028*2*x[:170].T@residual/170
    iterations=np.arange(len(train))
    fig,ax=panel()
    ax.plot(iterations,train,color=BLUE,label="训练集")
    ax.plot(iterations,valid,color=TEAL,ls="--",label="验证集")
    ax.set(xlabel="梯度下降迭代次数",ylabel="均方损失",ylim=(0,None))
    ax.legend(frameon=False)
    emit("training-loss",fig,["迭代","训练 MSE","验证 MSE"],iterations,train,valid)


def tuning_curve():
    x,y=make_classification(n_samples=440,n_features=11,n_informative=5,flip_y=.028,random_state=813)
    depth=np.arange(1,13)
    train,valid=validation_curve(DecisionTreeClassifier(random_state=43),x,y,param_name="max_depth",
                                  param_range=depth,scoring="accuracy",
                                  cv=StratifiedKFold(5,shuffle=True,random_state=20))
    fig,ax=panel()
    for scores,color,label,style in [(train,BLUE,"训练折","-"),(valid,TEAL,"验证折","--")]:
        mean=scores.mean(axis=1)
        sd=scores.std(axis=1,ddof=1)
        ax.plot(depth,mean,color=color,linestyle=style,marker="o",markersize=3,label=label)
        ax.fill_between(depth, np.maximum(0,mean-sd),np.minimum(1,mean+sd),color=color,alpha=.13)
    ax.set(xlabel="树的最大深度",ylabel="准确率",ylim=(.49,1.015))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,loc="lower right")
    save_example("validation-curve",fig,["深度","折","训练准确率","验证准确率"],
                 ((d,i,a,b) for d,t,v in zip(depth,train,valid) for i,(a,b) in enumerate(zip(t,v),1)))


def cross_model():
    rng=np.random.default_rng(209)
    x=rng.normal(size=(225,5))
    y=2*x[:,0]+1.6*x[:,1]**2-x[:,2]*x[:,0]+rng.normal(0,.8,len(x))
    names=["线性回归","岭回归","随机森林"]
    splitter=KFold(7,shuffle=True,random_state=42)
    errors=np.stack([-cross_val_score(m,x,y,cv=splitter,scoring="neg_mean_absolute_error")
                     for m in (LinearRegression(),Ridge(alpha=22),RandomForestRegressor(n_estimators=55,min_samples_leaf=5,random_state=22))])
    fig,ax=panel(grid_axis="y")
    for row in errors.T:
        ax.plot(np.arange(3),row,color="#9db2c9",lw=.95,marker="o",markersize=3)
    ax.scatter(range(3),errors.mean(axis=1),marker="D",color=RED,s=48,label="各折均值",zorder=4)
    ax.set(xticks=range(3),xticklabels=names,ylabel="验证折 MAE")
    ax.legend(frameon=False,loc="upper right")
    save_example("model-error",fig,["模型","折","MAE"],((n,i,e) for n,row in zip(names,errors) for i,e in enumerate(row,1)))


def serial_sample():
    rng=np.random.default_rng(299)
    eps=rng.normal(size=240)
    x=np.zeros(len(eps))
    for i in range(2,len(x)):
        x[i]=.67*x[i-1]-.28*x[i-2]+eps[i]
    return x[-180:]


def temporal_structure(kind):
    x=serial_sample()
    fig,ax=panel()
    if kind=="pacf":
        lags=np.arange(1,19)
        r=pacf(x,nlags=18,method="ywm")[1:]
        ref=1.96/np.sqrt(len(x))
        ax.axhspan(-ref,ref,color=PALE)
        ax.axhline(0,color=MUTED,lw=.8)
        ax.vlines(lags,0,r,color=BLUE,lw=1.6)
        ax.scatter(lags,r,color=BLUE,s=21)
        ax.set(xlabel="滞后阶数",ylabel="样本偏自相关",ylim=(-.45,.88))
        emit(kind,fig,["期","观测"],np.arange(1,len(x)+1),x)
    else:
        ax.scatter(x[:-1],x[1:],color=BLUE,s=22,alpha=.55)
        ax.set(xlabel="上一期 y(t-1)",ylabel="当期 y(t)")
        emit(kind,fig,["上一期","当期"],x[:-1],x[1:])


def seasonal_subseries():
    rng=np.random.default_rng(802)
    months=np.arange(60)
    values=24+.09*months+4*np.cos((months-1)*np.pi/6)+rng.normal(0,1.2,len(months))
    fig,ax=panel(grid_axis="y",margins=(.13,.96,.18,.93))
    for m in range(12):
        y=values[m::12]
        xx=m+np.linspace(-.28,.28,len(y))
        ax.plot(xx,y,color=BLUE,lw=1,marker="o",markersize=2.7)
        ax.hlines(y.mean(),m-.35,m+.35,color=RED,lw=1.55)
    ax.set(xlabel="月内季节位置（从 1 月到 12 月）",ylabel="月观测量",
           xticks=range(12),xticklabels=range(1,13),xlim=(-.55,11.55))
    emit("seasonal-subseries",fig,["时序月份","年内月份","观测量"],months+1,months%12+1,values)


def spectrum():
    rng=np.random.default_rng(338)
    sample=np.arange(256)
    x=2*np.sin(2*np.pi*.09375*sample)+.85*np.sin(2*np.pi*.21875*sample)+rng.normal(0,.46,len(sample))
    f,p=periodogram(x,fs=1,window="hann",scaling="density")
    fig,ax=panel()
    ax.plot(f,p,color=BLUE,lw=1.7)
    ax.fill_between(f,p,color=PALE)
    ax.set(xlabel="频率（周次 / 样本）",ylabel="功率谱密度",xlim=(0,.5),ylim=(0,None))
    emit("periodogram",fig,["频率","功率谱密度"],f,p)


def fan():
    rng=np.random.default_rng(553)
    history=np.zeros(30)
    history[0]=52
    for i in range(1,len(history)):
        history[i]=51+.78*(history[i-1]-51)+rng.normal(0,2.2)
    horizon=np.arange(1,13)
    predicted=51+.78**horizon*(history[-1]-51)
    sigma=2.2*np.sqrt((1-.78**(2*horizon))/(1-.78**2))
    fig,ax=panel(grid_axis="y")
    bounds=[]
    for probability,color in [(.95,"#e6eff8"),(.8,"#bcd3ed"),(.5,"#85add4")]:
        margin=norm.ppf((1+probability)/2)*sigma
        ax.fill_between(30+horizon,predicted-margin,predicted+margin,
                        facecolor=color,edgecolor="#7195bb",linewidth=.75,label=f"{probability:.0%} 预测区间")
        bounds.extend([predicted-margin,predicted+margin])
    ax.plot(np.arange(1,31),history,color=BLUE,linewidth=1.6)
    ax.plot(30+horizon,predicted,color=RED,ls="--",linewidth=1.7)
    ax.axvline(30.5,color=MUTED,ls=":")
    ax.set(xlabel="时序期数",ylabel="一次未来观测",xlim=(1,43))
    ax.legend(frameon=False,fontsize=10,loc="upper left")
    rows=[(i,y,"","","","","","","") for i,y in enumerate(history,1)]
    rows.extend((i,"",p,*b) for i,p,*b in zip(30+horizon,predicted,*bounds))
    save_example("forecast-fan",fig,["期","观测","点预测","95%下","95%上","80%下","80%上","50%下","50%上"],rows)


def changepoint():
    rng=np.random.default_rng(838)
    y=np.r_[rng.normal(13,1.3,49),rng.normal(17,.95,51)]
    options=np.arange(10,len(y)-9)
    loss=[((y[:k]-y[:k].mean())**2).sum()+((y[k:]-y[k:].mean())**2).sum() for k in options]
    k=options[np.argmin(loss)]
    fig,ax=panel(grid_axis="y")
    n=np.arange(1,len(y)+1)
    ax.plot(n,y,color=BLUE,alpha=.7,linewidth=1.3)
    ax.step([1,k+.5,n[-1]],[y[:k].mean(),y[k:].mean(),y[k:].mean()],where="post",color=RED,linewidth=2)
    ax.axvline(k+.5,color=MUTED,ls="--",label=f"估计分界 {k} / {k+1}")
    ax.set(xlabel="观测期数",ylabel="测量值")
    ax.legend(frameon=False,loc="lower right")
    emit("changepoint",fig,["期","观测","段内拟合均值"],n,y,np.r_[np.repeat(y[:k].mean(),k),np.repeat(y[k:].mean(),len(y)-k)])


def rolling_correlation():
    rng=np.random.default_rng(38)
    x=rng.normal(size=112)
    y=np.where(np.arange(len(x))<57,.7,-.65)*x+rng.normal(0,.78,len(x))
    width=18
    r=np.array([np.corrcoef(x[i-width:i],y[i-width:i])[0,1] for i in range(width,len(x)+1)])
    fig,ax=panel(grid_axis="y")
    ax.axhline(0,color=MUTED,ls=":")
    ax.plot(np.arange(width,len(x)+1),r,color=BLUE,lw=1.85)
    ax.set(xlabel="窗口结束期",ylabel="18 期滚动 Pearson r",ylim=(-1,1))
    emit("rolling-correlation",fig,["期","指标 A","指标 B","窗口相关"],np.arange(1,len(x)+1),x,y,[""]*(width-1)+list(r))


def calendar_map():
    rng=np.random.default_rng(522)
    days=np.arange(84)
    values=rng.poisson(11+5*(days%7<5)+3*np.sin(days/17))
    counts=values.reshape(12,7).T
    fig,ax=panel(margins=(.16,.93,.17,.93))
    cells=ax.imshow(counts,cmap="Blues",aspect="auto",interpolation="none")
    ax.grid(False)
    ax.set(xticks=np.arange(0,12,2),xticklabels=np.arange(1,13,2),xlabel="周序号",
           yticks=range(7),yticklabels=["周一","周二","周三","周四","周五","周六","周日"])
    fig.colorbar(cells,ax=ax,pad=.025).set_label("每日记录数")
    emit("time-calendar",fig,["日序号","周序号","星期（周一为1）","记录数"],days+1,days//7+1,days%7+1,values)


def vif():
    rng=np.random.default_rng(876)
    a=rng.normal(size=150)
    x=np.column_stack((a,.87*a+rng.normal(0,.33,len(a)),rng.normal(size=(len(a),3))))
    r=np.corrcoef(x,rowvar=False)
    v=np.diag(np.linalg.inv(r))
    fig,ax=panel(grid_axis="x")
    pos=np.arange(5)
    ax.barh(pos,v,color=[BLUE,BLUE,TEAL,TEAL,TEAL])
    ax.axvline(5,color=RED,ls="--",label="VIF = 5 参考")
    ax.set(xlabel="方差膨胀因子",yticks=pos,yticklabels=list("ABCDE"),xlim=(0, max(v)*1.18))
    ax.legend(frameon=False,loc="lower right")
    save_example("vif",fig,list("ABCDE"),x)


def leverage():
    rng=np.random.default_rng(28)
    x=np.r_[rng.normal(size=65),[-3.9,4.1]]
    y=.65*x+rng.normal(0,.62,len(x))
    y[-1]+=2.1
    design=np.column_stack((np.ones(len(x)),x))
    fitted=design@np.linalg.lstsq(design,y,rcond=None)[0]
    h=1/len(x)+(x-x.mean())**2/np.sum((x-x.mean())**2)
    e=y-fitted
    r=e/(np.sqrt((e@e)/(len(x)-2))*np.sqrt(1-h))
    fig,ax=panel()
    ax.scatter(h,r,color=BLUE,s=22,alpha=.58)
    ax.scatter(h[-1],r[-1],color=RED,s=42,marker="D")
    ax.axhline(0,color=MUTED,ls=":")
    ax.set(xlabel="杠杆值",ylabel="内部学生化残差")
    emit("leverage",fig,["x","y","杠杆","内部学生化残差"],x,y,h,r)


def boot():
    rng=np.random.default_rng(408)
    x=rng.lognormal(2.6,.38,56)
    samples=rng.choice(x,(2000,len(x)),replace=True).mean(axis=1)
    lo,hi=np.quantile(samples,[.025,.975])
    fig,ax=panel(grid_axis="y")
    ax.hist(samples,bins=23,color="#749ac1",edgecolor="white")
    ax.axvline(x.mean(),color=INK,label="原样本均值")
    ax.axvline(lo,color=RED,ls="--",label="95% 百分位区间")
    ax.axvline(hi,color=RED,ls="--")
    ax.set(xlabel="重采样均值",ylabel="重复次数",ylim=(0,None))
    ax.legend(frameon=False,fontsize=11)
    emit("bootstrap",fig,["重采样轮次","重采样均值"],np.arange(1,len(samples)+1),samples)


def tornado():
    labels=["日需求","单价","材料成本","固定成本"]
    x=np.array([120,18,9,530])
    grid=np.array([[90,150],[16,20],[7,11],[460,600]])

    def profit(v):
        return v[0]*(v[1]-v[2])-v[3]

    base=profit(x)
    arr=[]
    for i,(a,b) in enumerate(grid):
        low=x.copy(); low[i]=a
        high=x.copy(); high[i]=b
        arr.append([(profit(low)-base),(profit(high)-base)])
    rows=np.asarray(arr)
    order=np.argsort(np.ptp(rows,axis=1))
    fig,ax=panel(grid_axis="x",margins=(.21,.93,.17,.94))
    ax.barh(np.arange(4),rows[order,0],color=BLUE,label="输入取低值")
    ax.barh(np.arange(4),rows[order,1],color=TEAL,hatch="//",label="输入取高值")
    ax.axvline(0,color=INK)
    ax.set(xlabel="相对基准利润的变化（元）",yticks=range(4),yticklabels=np.array(labels)[order],ylim=(-.5,4.3))
    ax.legend(frameon=False,ncols=2,fontsize=11,loc="upper center")
    emit("tornado",fig,["输入","基准输入","低输入","高输入","低值影响","高值影响"],labels,x,*grid.T,*rows.T)


def ale():
    rng=np.random.default_rng(92)
    x=rng.uniform(-2,2,200)
    z=.8*x+rng.normal(0,.6,len(x))
    y=1.1*x+.76*x**2+1.2*x*z+.1*z+rng.normal(0,.3,len(x))
    make=lambda a,b: np.column_stack((a,a*a,a*b,b))
    model=LinearRegression().fit(make(x,z),y)
    edges=np.quantile(x,np.linspace(0,1,11))
    groups=np.digitize(x,edges[1:-1])
    increments=[]
    for i in range(10):
        neighbors=z[groups==i]
        low=np.full(len(neighbors),edges[i])
        high=np.full(len(neighbors),edges[i+1])
        increments.append(np.mean(model.predict(make(high,neighbors))-model.predict(make(low,neighbors))))
    effect=np.cumsum(increments)
    effect-=np.average(effect,weights=np.bincount(groups))
    fig,ax=panel()
    ax.step(edges,np.r_[effect[0],effect],where="pre",color=BLUE,lw=2)
    ax.axhline(0,color=MUTED,ls=":")
    ax.plot(x,np.full(len(x),ax.get_ylim()[0]),"|",color=TEAL,alpha=.28,markersize=5)
    ax.set(xlabel="特征 x",ylabel="中心化累计局部效应")
    emit("ale",fig,["箱下界","箱上界","局部增量","中心化 ALE"],edges[:-1],edges[1:],increments,effect)


def mcmc_trace():
    rng=np.random.default_rng(415)
    n=250
    fig,ax=panel(grid_axis="y")
    rows=[]
    for i,initial in enumerate([-3,0,4]):
        sample=np.empty(n)
        sample[0]=initial
        for j in range(1,n):
            now=sample[j-1]
            proposal=now+rng.normal(0,1)
            log_ratio=(-(proposal-1)**2+(now-1)**2)/(2*.6**2)
            sample[j]=proposal if np.log(rng.random())<log_ratio else now
        rows.append(sample)
        ax.plot(sample,color=[BLUE,TEAL,RED][i],alpha=.66,lw=.95,label=f"链 {i+1}")
    ax.axvspan(0,35,color=PALE,alpha=.6,label="观察起始阶段")
    ax.set(xlabel="迭代",ylabel="参数抽样值")
    ax.legend(frameon=False,ncols=2,fontsize=10)
    emit("mcmc-trace",fig,["迭代","链1","链2","链3"],np.arange(n),*rows)


def shap_waterfall():
    rng=np.random.default_rng(119)
    x=rng.normal(0,1,(210,4))
    y=12+x @ [2.4,-1.2,1.1,.45]+rng.normal(0,.3,len(x))
    model=LinearRegression().fit(x,y)
    sample=np.array([1.25,1.4,.8,-1.15])
    center=x.mean(axis=0)
    contributions=model.coef_*(sample-center)
    order=np.argsort(-np.abs(contributions))
    contributions=contributions[order]
    names=np.array(["客流","等待","人员","补货"])[order]
    base=model.predict(center.reshape(1,-1))[0]
    limits=base+np.r_[0,contributions.cumsum()]
    fig,ax=panel(grid_axis="x")
    y_pos=np.arange(len(names))
    ax.barh(y_pos,np.abs(contributions),left=np.minimum(limits[:-1],limits[1:]),
            color=np.where(contributions>=0,BLUE,RED),height=.48)
    for i,(a,b) in enumerate(zip(limits[:-1],limits[1:])):
        ax.text((a+b)/2,i,f"{b-a:+.2f}",ha="center",va="center",color="white",fontsize=11)
        if i<3:
            ax.vlines(b,i+.25,i+.75,linestyle=":",color=MUTED)
    ax.axvline(base,color=INK,linestyle=":",label="背景平均预测")
    ax.axvline(limits[-1],color=TEAL,linestyle="--",label="样本预测")
    ax.set(xlabel="预测值",yticks=y_pos,yticklabels=names,ylim=(3.7,-.65))
    ax.legend(frameon=False,fontsize=10,loc="lower right")
    emit("shap-waterfall",fig,["特征","样本值","背景均值","线性系数","贡献","起点","终点"],
         names,sample[order],center[order],model.coef_[order],contributions,limits[:-1],limits[1:])


def plots():
    for kind in ("threshold","ks","gains","lift"):
        score_curves(kind)
    training_loss()
    tuning_curve()
    cross_model()
    for kind in ("pacf","lag"):
        temporal_structure(kind)
    seasonal_subseries()
    spectrum()
    fan()
    changepoint()
    rolling_correlation()
    calendar_map()
    vif()
    leverage()
    boot()
    tornado()
    ale()
    mcmc_trace()
    shap_waterfall()
