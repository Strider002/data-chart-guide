"""Forecast validation, classification decisions and time-dependent structure."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.signal import fftconvolve, spectrogram
from scipy.stats import norm
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error, roc_auc_score, roc_curve
from sklearn.model_selection import KFold

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, LINE, MUTED, PALE, RED, TEAL, panel, save_example
from v1_exploration import emit
from v1_modeling import score_sample


def backtest():
    rng = np.random.default_rng(650)
    y = np.zeros(184)
    for i in range(1, len(y)):
        y[i] = .68*y[i-1]+rng.normal(0,1.1)
    origins = np.arange(68, len(y)-9, 2)
    results = []
    for origin in origins:
        train = y[:origin+1]
        p = np.c_[np.ones(origin), train[:-1]]
        intercept, slope = np.linalg.lstsq(p,train[1:],rcond=None)[0]
        slope = float(np.clip(slope,-.98,.98))
        scale = np.sqrt(np.sum((train[1:]-intercept-slope*train[:-1])**2)/(origin-2))
        center = intercept/(1-slope)
        for h in range(1,10):
            point = center+slope**h*(train[-1]-center)
            sd = scale*np.sqrt(np.sum(slope**(2*np.arange(h))))
            results.append((origin,h,y[origin+h],point,train[-1],sd))
    return y, np.asarray(results)


def forecast_evaluation(kind):
    _, data=backtest()
    origins,h,actual,ar,naive,sd=data.T
    fig,ax=panel()
    steps=np.unique(h).astype(int)
    if kind=="interval-coverage":
        levels=np.array([.50,.65,.80,.90,.95])
        for lead,c,style in [(1,BLUE,"-"),(5,TEAL,"--"),(9,GOLD,":")]:
            selected=h==lead
            err=np.abs(actual[selected]-ar[selected])
            width=sd[selected,None]*norm.ppf((1+levels)/2)
            ax.plot(levels,np.mean(err[:,None]<=width,axis=0),marker="o",ms=4,color=c,ls=style,label=f"提前 {lead} 期")
        ax.plot([.45,1],[.45,1],color=MUTED,ls="--",label="标称水平")
        ax.set(xlabel="标称覆盖率",ylabel="实际覆盖率",xlim=(.48,.99),ylim=(.38,1.02))
        ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
    elif kind=="prediction-interval-width":
        for level,c,style in [(.8,BLUE,"-"),(.95,TEAL,"--")]:
            series=[np.median(2*norm.ppf((1+level)/2)*sd[h==lead]) for lead in steps]
            ax.plot(steps,series,color=c,ls=style,marker="o",ms=4,label=f"{level:.0%} 区间")
        ax.set(xlabel="预测步长",ylabel="区间宽度中位数",xticks=steps,ylim=(0,None))
    elif kind=="horizon-error":
        for name, model,c,style in [("AR(1)",ar,BLUE,"-"),("朴素法",naive,TEAL,"--")]:
            scores=[np.abs(actual[h==lead]-model[h==lead]).mean() for lead in steps]
            ax.plot(steps,scores,color=c,ls=style,marker="o",ms=4,label=name)
        ax.set(xlabel="预测步长",ylabel="滚动回测 MAE",xticks=steps,ylim=(0,None))
    else:
        q=h==3
        for model,c,style,label in [(ar,BLUE,"-","AR(1)"),(naive,TEAL,"--","朴素法")]:
            d=np.sort(np.abs(actual[q]-model[q]))
            ax.step(np.r_[0,d],np.arange(len(d)+1)/len(d),where="post",color=c,ls=style,label=label)
        ax.set(xlabel="提前 3 期的绝对误差",ylabel="容差内的预测比例",ylim=(0,1.02))
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,fontsize=11,loc="best")
    emit(kind,fig,["起点","步长","观测","AR1预测","朴素预测","AR1预测标准差"],
         origins.astype(int),h.astype(int),actual,ar,naive,sd)


def decision_curve():
    truth, probability=score_sample()
    thresholds=np.linspace(.04,.68,85)
    benefit=[]
    for q in thresholds:
        choice=probability>=q
        benefit.append(((choice & (truth==1)).sum()-(choice & (truth==0)).sum()*q/(1-q))/len(truth))
    fig,ax=panel()
    ax.plot(thresholds,benefit,color=BLUE,lw=2,label="按模型分数")
    base=truth.mean()-(1-truth.mean())*thresholds/(1-thresholds)
    ax.plot(thresholds,base,color=TEAL,ls="--",label="全部干预")
    ax.axhline(0,color=MUTED,ls=":",label="均不干预")
    ax.set(xlabel="决策概率阈值",ylabel="净获益",ylim=(max(-.36,base.min()),.5))
    ax.legend(frameon=False,fontsize=11)
    emit("decision-curve",fig,["真实标签","模型分数"],truth,probability)


def ablation():
    rng=np.random.default_rng(22)
    x=rng.normal(size=(260,5))
    y=1.4*x[:,0]+1.5*x[:,1]**2+x[:,2]*x[:,0]+rng.normal(0,.55,len(x))
    scores=[]
    names=["完整","去变量 A","去变量 B","去变量 C","去变量 D"]
    for train,test in KFold(6,shuffle=True,random_state=13).split(x):
        fold=[]
        for j in range(-1,4):
            cols=[i for i in range(x.shape[1]) if i!=j]
            model=RandomForestRegressor(n_estimators=38,min_samples_leaf=4,random_state=28)
            model.fit(x[train][:,cols],y[train])
            fold.append(mean_absolute_error(y[test],model.predict(x[test][:,cols])))
        scores.append(fold)
    scores=np.asarray(scores)
    difference=scores-scores[:,[0]]
    fig,ax=panel(grid_axis="x",margins=(.20,.95,.18,.92))
    ax.axvline(0,color=MUTED,ls=":")
    for j,name in enumerate(names):
        ax.scatter(difference[:,j],np.full(len(scores),j),color=BLUE,alpha=.62,s=20)
        ax.scatter(difference[:,j].mean(),j,color=RED,marker="D",s=44)
    ax.set(xlabel="相对完整模型增加的 MAE",yticks=range(len(names)),yticklabels=names)
    save_example("ablation",fig,["折","配置","模型 MAE","较完整模型差值"],
                 ((i,n,s,d) for i,(srow,drow) in enumerate(zip(scores,difference),1) for n,s,d in zip(names,srow,drow)))


def multiclass_roc():
    rng=np.random.default_rng(13)
    labels=np.tile(np.arange(3),190)
    x=np.array([[-1,0],[.9,1.5],[1,-1]])[labels]+rng.normal(0,.95,(len(labels),2))
    cut=330
    model=LogisticRegression().fit(x[:cut],labels[:cut])
    probabilities=model.predict_proba(x[cut:]); y=labels[cut:]
    fig,ax=panel()
    for k,(c,style) in enumerate(zip([BLUE,TEAL,GOLD],["-","--","-."])):
        fpr,tpr,_=roc_curve(y==k,probabilities[:,k])
        auc=roc_auc_score(y==k,probabilities[:,k])
        ax.step(fpr,tpr,where="post",color=c,ls=style,label=f"类别 {k+1} · {auc:.2f}")
    ax.plot([0,1],[0,1],color=MUTED,ls=":")
    ax.set(xlabel="假正率",ylabel="真正率",xlim=(0,1),ylim=(0,1.02))
    ax.legend(frameon=False,loc="lower right",fontsize=11)
    emit("multiclass-roc",fig,["真实类别","类别1概率","类别2概率","类别3概率"],y+1,*probabilities.T)


def selective_risk():
    truth,p=score_sample()
    certainty=np.maximum(p,1-p)
    order=np.argsort(-certainty)
    mistakes=(p>=.5)!=truth
    n=np.arange(1,len(mistakes)+1)
    fig,ax=panel()
    ax.step(n/len(n),np.cumsum(mistakes[order])/n,where="post",color=BLUE)
    ax.axhline(mistakes.mean(),color=RED,ls="--",label="全量错误率")
    ax.set(xlabel="自动判定覆盖比例",ylabel="已判定样本的错误率",xlim=(0,1.01),ylim=(0,None))
    ax.xaxis.set_major_formatter(PercentFormatter(1)); ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False)
    emit("selective-risk",fig,["真实标签","正例概率","预测置信程度"],truth,p,certainty)


def taylor():
    rng=np.random.default_rng(852)
    y=rng.normal(0,1,165)
    predictions=[.8*y+rng.normal(0,.38,len(y)),1.18*y+rng.normal(0,.34,len(y)),.75*y+rng.normal(0,.89,len(y))]
    reference=y.std(ddof=1)
    fig=plt.figure(figsize=FIGURE_SIZE)
    ax=fig.add_subplot(projection="polar")
    fig.subplots_adjust(left=.10, bottom=.14, right=.78, top=.84)
    corr=np.array([1,.98,.9,.8,.6,.4,.2,0])
    ax.set_thetamin(0); ax.set_thetamax(90)
    ax.set_thetagrids(np.degrees(np.arccos(corr)), [f"{v:g}" for v in corr])
    ax.set_rticks(np.arange(0, 1.7, .3))
    ax.set_ylim(0,1.7)
    ax.plot(0, reference, "*", color=INK, ms=10, clip_on=False, label="观测")
    theta,r=np.meshgrid(np.linspace(0,np.pi/2,90),np.linspace(0,1.72,80))
    distance=np.sqrt(np.maximum(0,r*r+reference**2-2*r*reference*np.cos(theta)))
    ax.contour(theta,r,distance,levels=[.4,.8,1.2],colors="#afbdc9",linewidths=.85)
    for j,p in enumerate(predictions):
        ax.scatter(np.arccos(np.corrcoef(y,p)[0,1]),p.std(ddof=1),color=[BLUE,TEAL,RED][j],s=48,label=f"模型 {j+1}")
    ax.set_title("角度刻度为相关系数，径向为样本标准差",fontsize=13,pad=9)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.06, .48), fontsize=11)
    emit("taylor",fig,["观测","模型1","模型2","模型3"],y,*predictions)


def transient_signal():
    rng=np.random.default_rng(482)
    fs=80
    time=np.arange(720)/fs
    signal=np.sin(2*np.pi*(4*time+.78*time**2))+(.63*np.sin(2*np.pi*21*time))*(time>4.8)+rng.normal(0,.17,len(time))
    return fs,time,signal


def time_frequency(kind):
    fs, time, signal = transient_signal()
    fig,ax=panel()
    ax.grid(False)
    if kind=="spectrogram":
        f,tt,power=spectrogram(signal,fs,window="hann",nperseg=96,noverlap=78)
        scale=10*np.log10(np.maximum(power,1e-8))
        im=ax.pcolormesh(tt,f,scale,cmap="viridis",shading="auto")
        unit="功率谱密度（dB）"
    else:
        tt=time
        f=np.linspace(2,36,58)
        coeff=[]
        for hz in f:
            tau=np.arange(-int(3*fs/hz),int(3*fs/hz)+1)/fs
            wave=np.exp(2j*np.pi*hz*tau-.5*(tau*hz/.85)**2)
            wave/=np.sqrt(np.sum(np.abs(wave)**2))
            coeff.append(fftconvolve(signal,np.conj(wave[::-1]),mode="same"))
        im=ax.pcolormesh(tt,f,np.abs(coeff)**2,cmap="viridis",shading="auto")
        unit="Morlet 系数模平方"
    ax.set(xlabel="时间（秒）",ylabel="频率（Hz）",ylim=(0,36))
    fig.colorbar(im,ax=ax,pad=.026).set_label(unit)
    emit(kind,fig,["时间（秒）","观测信号"],time,signal)


def ccf():
    rng=np.random.default_rng(812)
    x=rng.normal(size=180)
    y=rng.normal(0,.64,len(x)); y[4:]+=.88*x[:-4]
    lag=np.arange(-15,16)
    def aligned(k):
        if k>0:
            return x[:-k],y[k:]
        if k<0:
            return x[-k:],y[:k]
        return x,y
    values=[np.corrcoef(*aligned(k))[0,1] for k in lag]
    fig,ax=panel()
    ax.axhline(0,color=MUTED,lw=.8)
    ax.vlines(lag,0,values,color=BLUE)
    ax.scatter(lag,values,color=BLUE,s=21)
    ax.set(xlabel="滞后（正值为 X 领先）",ylabel="配对 Pearson r",ylim=(-.36,1))
    emit("ccf",fig,["X","Y"],x,y)


def event_aligned():
    rng=np.random.default_rng(831)
    relative=np.arange(-8,13)
    sessions=11
    output=np.where(relative>=0,2.4*np.exp(-relative/5),0)+rng.normal(0,.72,(sessions,len(relative)))
    fig,ax=panel()
    lo,mid,hi=np.quantile(output,[.25,.5,.75],axis=0)
    ax.fill_between(relative,lo,hi,color=PALE,label="观测四分位范围")
    ax.plot(relative,mid,color=BLUE,marker="o",ms=3,label="中位数")
    ax.axvline(0,color=RED,ls="--")
    ax.set(xlabel="相对事件的期数",ylabel="测量变化量")
    ax.legend(frameon=False,fontsize=11)
    save_example("event-aligned",fig,["会话","相对期","测量变化量"],((i,t,v) for i,s in enumerate(output,1) for t,v in zip(relative,s)))


def rolling_bands(kind):
    rng=np.random.default_rng(739)
    y=rng.normal(0,np.r_[np.full(51,.52),np.full(50,1.4),np.full(49,.7)])+.024*np.arange(150)
    n=18; seq=np.arange(len(y))
    window=np.lib.stride_tricks.sliding_window_view(y,n)
    fig,ax=panel()
    if kind=="rolling-volatility":
        s=window.std(axis=1,ddof=1)
        ax.plot(seq[n-1:],s,color=BLUE,lw=1.9)
        ax.set(ylabel="18 期滚动标准差",ylim=(0,None))
    else:
        lo,m,hi=np.quantile(window,[.1,.5,.9],axis=1)
        ax.plot(seq,y,color="#a5b6c9",lw=.9,label="原记录")
        ax.fill_between(seq[n-1:],lo,hi,color=PALE,label="P10–P90")
        ax.plot(seq[n-1:],m,color=BLUE,label="滚动中位数")
        ax.set(ylabel="观测量")
        ax.legend(frameon=False,fontsize=11)
    ax.set_xlabel("窗口结束期")
    emit(kind,fig,["期","观测量"],seq,y)


def forecast_origin():
    y,data=backtest()
    fig,ax=panel()
    left,right=80,118
    ax.plot(np.arange(left,right+1),y[left:right+1],color=INK,label="实际记录")
    for origin,c in [(86,BLUE),(94,TEAL),(102,RED),(110,GOLD)]:
        selected=data[:,0]==origin
        ax.plot(np.r_[origin,origin+data[selected,1]],np.r_[y[origin],data[selected,3]],
                color=c,ls="--",marker="o",ms=3,label=f"起点 {origin}")
    ax.set(xlabel="期数",ylabel="观测与预测",xlim=(left,right+1))
    ax.legend(frameon=False,fontsize=9,ncol=2)
    save_example("forecast-origin",fig,["起点","步长","观测","AR1预测","朴素预测","标准差"],data)


def lag_heatmap():
    _,_,x=transient_signal()
    starts=np.arange(0,len(x)-89,40)
    lags=np.arange(1,23)
    r=np.array([[np.corrcoef(x[i:i+90-k],x[i+k:i+90])[0,1] for i in starts] for k in lags])
    fig,ax=panel()
    ax.grid(False)
    mat=ax.imshow(r,cmap="RdBu",vmin=-1,vmax=1,aspect="auto",origin="lower")
    ax.set(xlabel="窗口起始样本",ylabel="滞后（期）",
           xticks=np.arange(len(starts))[::4],xticklabels=starts[::4],yticks=[0,5,10,15,21],yticklabels=lags[[0,5,10,15,21]])
    fig.colorbar(mat,ax=ax,pad=.025).set_label("Pearson r")
    save_example("lag-heatmap",fig,["滞后",*[f"窗口{i}" for i in starts]],((k,*v) for k,v in zip(lags,r)))


def time_phase():
    time=np.linspace(0,12,240)
    velocity=np.exp(-.14*time)*(1.4*np.cos(1.4*time)-.14*np.sin(1.4*time))
    position=np.exp(-.14*time)*np.sin(1.4*time)
    fig,ax=panel()
    ax.plot(position,velocity,color=BLUE,lw=1.05)
    point=ax.scatter(position[::3],velocity[::3],c=time[::3],cmap="viridis",s=17)
    ax.scatter(position[0],velocity[0],marker="D",facecolor="none",edgecolor=RED,s=71,label="起点")
    fig.colorbar(point,ax=ax,pad=.024).set_label("时间（秒）")
    ax.set(xlabel="位移",ylabel="速度")
    ax.legend(frameon=False,fontsize=10)
    emit("time-phase",fig,["时间","位移","速度"],time,position,velocity)


PLOTS={
    **{s:(forecast_evaluation,s) for s in ("interval-coverage","horizon-error","prediction-interval-width","error-ecdf")},
    "decision-curve": (decision_curve,), "ablation": (ablation,), "multiclass-roc": (multiclass_roc,),
    "selective-risk": (selective_risk,), "taylor": (taylor,),
    "spectrogram": (time_frequency,"spectrogram"), "wavelet": (time_frequency,"wavelet"), "ccf": (ccf,),
    "event-aligned": (event_aligned,), "rolling-volatility": (rolling_bands,"rolling-volatility"),
    "rolling-quantiles": (rolling_bands,"rolling-quantiles"), "forecast-origin": (forecast_origin,),
    "lag-heatmap": (lag_heatmap,), "time-phase": (time_phase,),
}
