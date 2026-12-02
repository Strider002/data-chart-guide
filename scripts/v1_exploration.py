"""Exploratory, comparison, and relationship examples."""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle
from matplotlib.ticker import PercentFormatter
from scipy.stats import chi2, gaussian_kde, t
from statsmodels.nonparametric.smoothers_lowess import lowess
from statsmodels.stats.power import TTestIndPower

from chart_base import BLUE, FIGURE_SIZE, GOLD, INK, LINE, MUTED, PALE, RED, TEAL, panel, save_example


def emit(slug, fig, labels, *columns):
    save_example(slug, fig, labels, zip(*columns))


def sample_groups(seed):
    rng = np.random.default_rng(seed)
    return [
        rng.normal(20, 3, 84),
        np.r_[rng.normal(18, 1.5, 42), rng.normal(27, 2, 42)],
        rng.normal(24, 4, 84),
    ]


def group_distribution(kind):
    samples = sample_groups(107)
    groups = ["甲组", "乙组", "丙组"]
    fig, ax = panel(grid_axis="x")
    for i, (values, color) in enumerate(zip(samples, (BLUE, TEAL, GOLD))):
        if kind in ("violin", "raincloud"):
            grid = np.linspace(values.min(), values.max(), 115)
            density = gaussian_kde(values)(grid)
            width = .31 * density / density.max()
            low = i - width if kind == "violin" else i
            ax.fill_between(grid, low, i + width, color=color, alpha=.25, edgecolor=color, linewidth=1.2)
            if kind == "raincloud":
                jitter = np.random.default_rng(180 + i).uniform(.12, .29, len(values))
                ax.scatter(values, i - jitter, s=10, color=color, alpha=.52)
            q1, mid, q3 = np.quantile(values, [.25, .5, .75])
            ax.plot([q1, q3], [i, i], color=INK, lw=2.1)
            ax.scatter(mid, i, s=24, facecolor="white", edgecolor=INK, zorder=4)
        else:
            for j, tail in enumerate((.03125, .0625, .125, .25)):
                left, right = np.quantile(values, [tail, 1-tail])
                height = .18 + .13*j
                ax.add_patch(Rectangle((left, i-height/2), right-left, height,
                                       facecolor=color, alpha=.23+.15*j, edgecolor="white"))
            ax.vlines(np.median(values), i-.29, i+.29, color=INK, linewidth=1.5)
            tail_values = values[(values < np.quantile(values,.03125)) | (values > np.quantile(values,.96875))]
            ax.scatter(tail_values, np.full(len(tail_values), i), s=14, color=color)
    ax.set(xlabel="测量值（单位）", xlim=(9, 39), ylim=(-.46, 2.46), yticks=[0, 1, 2], yticklabels=groups)
    save_example(kind, fig, ["组别", "测量值"], ((name, v) for name, group in zip(groups, samples) for v in group))


def dot_frequency():
    sample = np.random.default_rng(12).poisson(3.3, 56)
    x, counts = np.unique(sample, return_counts=True)
    fig, ax = panel(grid_axis="y")
    for value, n in zip(x, counts):
        ax.scatter(np.full(n, value), np.arange(1, n+1), s=60, color=BLUE, edgecolor="white")
    ax.set(xlabel="每次观测的计数", ylabel="同值记录数", ylim=(0, counts.max()+1), xticks=x)
    emit("dot-frequency", fig, ["观测序号", "计数"], np.arange(1, len(sample)+1), sample)


def missing_matrix():
    rng = np.random.default_rng(90)
    x = rng.normal(size=(60, 5))
    x[9:25, 1:3] = np.nan
    x[41:, 4] = np.nan
    x[rng.random(x.shape) < .045] = np.nan
    fig, ax = panel(margins=(.15, .94, .17, .92))
    from matplotlib.colors import ListedColormap
    ax.imshow(np.isnan(x), aspect="auto", interpolation="nearest", cmap=ListedColormap(["#eef3f9", BLUE]))
    ax.grid(False)
    ax.set(xlabel="字段（深色为缺失）", ylabel="记录序号", xticks=range(5),
           xticklabels=list("ABCDE"), yticks=[0, 14, 29, 44, 59], yticklabels=[1,15,30,45,60])
    save_example("missing-matrix", fig, ["记录", *list("ABCDE")],
                 ((i, *["" if np.isnan(v) else v for v in row]) for i,row in enumerate(x,1)))


def bars(kind):
    labels = ["甲站", "乙站", "丙站", "丁站", "戊站"]
    values = np.array([[18, 26, 29, 21, 31], [11, 14, 22, 25, 17], [5, 9, 6, 12, 16]])
    fig, ax = panel(grid_axis="y")
    x = np.arange(len(labels))
    if kind == "bar":
        total = values.sum(axis=0)
        ax.bar(x, total, color="#537da8", width=.66)
        ax.bar_label(ax.containers[0], padding=4, fontsize=13)
        ax.set(ylabel="观测次数", ylim=(0, 75))
        rows = zip(labels, total)
        headers = ["站点", "观测次数"]
    else:
        shares = values / values.sum(axis=0)
        for i,(v,color) in enumerate(zip(values,[BLUE,TEAL,GOLD])):
            if kind == "grouped-bar":
                ax.bar(x+(i-1)*.22, v, width=.20, color=color, label=["类别 A","类别 B","类别 C"][i])
            else:
                ax.bar(x, shares[i], bottom=shares[:i].sum(axis=0), width=.67,
                       color=color, hatch=["", "//", ".."][i], label=["类别 A","类别 B","类别 C"][i])
        ax.set(ylabel="记录数" if kind == "grouped-bar" else "组内比例",
               ylim=(0, 39 if kind == "grouped-bar" else 1.15))
        if kind == "stacked-share":
            ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend(frameon=False, ncols=3, loc="upper center", fontsize=12)
        rows = zip(labels, *values)
        headers = ["站点", "A 组数", "B 组数", "C 组数"]
    ax.set(xticks=x, xticklabels=labels)
    save_example(kind, fig, headers, rows)


def dumbbell():
    first = np.array([38, 55, 65, 40, 74])
    second = np.array([47, 61, 62, 55, 78])
    groups = ["甲", "乙", "丙", "丁", "戊"]
    fig, ax = panel(grid_axis="x")
    y = np.arange(5)
    ax.hlines(y, np.minimum(first, second), np.maximum(first, second), color="#a6b9cf", linewidth=2)
    ax.scatter(first, y, color=BLUE, marker="o", s=66, label="前期")
    ax.scatter(second, y, color=RED, marker="s", s=62, label="后期")
    ax.set(xlabel="达标率（%）", yticks=y, yticklabels=groups, xlim=(30,85), ylim=(-.4,4.7))
    ax.legend(frameon=False, ncols=2, loc="upper left")
    emit("dumbbell", fig, ["组别","前期达标率（%）","后期达标率（%）"], groups,first,second)


def interval_comparison(kind):
    groups = ["甲组", "乙组", "丙组"]
    samples = sample_groups(24)
    fig, ax = panel(grid_axis="x", margins=(.18,.95,.17,.92))
    values = np.array([v.mean() for v in samples])
    std = np.array([v.std(ddof=1) for v in samples])
    n = len(samples[0])
    if kind == "mean-ci":
        margin = t.ppf(.975, n-1)*std / np.sqrt(n)
        label = "均值及 95% t 置信区间"
    else:
        rng = np.random.default_rng(78)
        replicates = np.array([rng.choice(v, (2500,n)).mean(axis=1) for v in samples])
        comp = replicates[1:] - replicates[0]
        values = values[1:] - values[0]
        lower, upper = np.quantile(comp, [.025,.975], axis=1)
        margin = [values-lower, upper-values]
        ax.axvline(0, color=RED, linestyle="--", linewidth=1.2)
        groups = ["乙组减甲组", "丙组减甲组"]
        fig.subplots_adjust(left=.26)
        label = "均值差及 95% Bootstrap 区间"
    y = np.arange(len(groups))
    ax.errorbar(values, y, xerr=margin, fmt="o", color=BLUE, capsize=5)
    ax.set(xlabel=label, yticks=y, yticklabels=groups, ylim=(-.5,len(groups)-.5))
    labels = ["甲组","乙组","丙组"]
    save_example(kind, fig, ["组别","测量值"], ((a,v) for a, group in zip(labels,samples) for v in group))


def synthesis(kind):
    rng = np.random.default_rng(506)
    n = 8 if kind == "forest" else 36
    se = rng.uniform(.07,.28,n)
    v = .32 + rng.normal(0,se)
    w = 1 / se**2
    pooled = w @ v / w.sum()
    fig, ax = panel(grid_axis="x")
    if kind == "forest":
        y = np.arange(n)
        ax.errorbar(v, y, xerr=1.96*se, color=BLUE, fmt="none", capsize=3)
        ax.scatter(v,y,marker="s",color=BLUE,s=16+80*w/w.max())
        d = 1.96 / np.sqrt(w.sum())
        ax.fill([pooled-d,pooled,pooled+d,pooled],[-1,-.76,-1,-1.24],color=RED)
        ax.axvline(0, color=MUTED, linestyle=":")
        ax.set(xlabel="效应差及 95% 区间", yticks=np.r_[-1,y],
               yticklabels=["合并",*[f"研究 {i+1}" for i in y]], ylim=(-1.6,n-.5))
    else:
        grid=np.linspace(0,.31,100)
        ax.scatter(v,se,color=BLUE,s=43,alpha=.8)
        ax.plot(pooled+1.96*grid,grid,color=RED,linestyle="--",lw=1.25)
        ax.plot(pooled-1.96*grid,grid,color=RED,linestyle="--",lw=1.25)
        ax.axvline(pooled,color=MUTED,linestyle=":")
        ax.set(xlabel="研究效应差",ylabel="标准误",ylim=(.31,0))
    emit(kind,fig,["研究编号","效应差","标准误"],np.arange(1,n+1),v,se)


def bland_altman():
    rng = np.random.default_rng(58)
    reference = rng.uniform(16,62,50)
    a = reference + rng.normal(0,1.8,50)
    b = reference + 1.4 + rng.normal(0,2.0,50)
    mean, diff = (a+b)/2,b-a
    bias, sd = diff.mean(), diff.std(ddof=1)
    fig, ax = panel()
    ax.scatter(mean,diff,color=BLUE,s=29,alpha=.74)
    for level, label in [(bias,"平均差"),(bias+1.96*sd,"上限"),(bias-1.96*sd,"下限")]:
        ax.axhline(level,color=RED if label=="平均差" else MUTED,linestyle="-" if label=="平均差" else "--",lw=1.1)
        ax.annotate(label,(.98,level),xycoords=("axes fraction","data"),xytext=(0,3),
                    textcoords="offset points",ha="right",fontsize=12)
    ax.set(xlabel="两种方法的平均测量值",ylabel="差值 B - A")
    emit("bland-altman",fig,["A","B","平均值","B-A"],a,b,mean,diff)


def power_curve():
    n=np.arange(8,181,4)
    solver=TTestIndPower()
    fig,ax=panel(grid_axis="y")
    powers=[solver.power(effect_size=d,nobs1=n,alpha=.05) for d in (.3,.5,.7)]
    for d,y,c,style in zip([.3,.5,.7],powers,[BLUE,TEAL,GOLD],["-","--",":"]):
        ax.plot(n,y,color=c,linestyle=style,linewidth=2,label=f"d = {d}")
    ax.axhline(.8,color=RED,linestyle="--",linewidth=1)
    ax.set(xlabel="每组样本量",ylabel="检验功效",ylim=(0,1.025))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(frameon=False,loc="lower right")
    emit("power",fig,["每组样本量","功效 d=0.3","功效 d=0.5","功效 d=0.7"],n,*powers)


def relation_sample():
    rng=np.random.default_rng(921)
    x=rng.normal(0,1,180)
    z=.75*x+rng.normal(0,.85,len(x))
    y=.9*x-.29*x**2+rng.normal(0,.54,len(x))
    return x,y,z


def scatter_matrix():
    x,y,z = relation_sample()
    fig,axes = plt.subplots(3,3,figsize=FIGURE_SIZE)
    fig.subplots_adjust(left=.10,right=.95,bottom=.16,top=.94,wspace=.25,hspace=.22)
    fields=["指标 A","指标 B","指标 C"]
    for i,a in enumerate([x,y,z]):
        for j,b in enumerate([x,y,z]):
            ax=axes[i,j]
            if i==j:
                ax.hist(a,bins=11,color="#678db1",edgecolor="white",lw=.65)
            else:
                ax.scatter(b,a,s=7,color=BLUE,alpha=.34)
            ax.tick_params(length=0,labelsize=9,labelbottom=i==2,labelleft=False)
            ax.spines[["top","right","left"]].set_visible(False)
            if i==2:
                ax.set_xlabel(fields[j],fontsize=11)
            if j==0:
                ax.set_ylabel(fields[i],fontsize=11)
    emit("scatter-matrix",fig,fields,x,y,z)


def relationship(kind):
    x,y,z=relation_sample()
    fig,ax=panel()
    if kind=="bubble":
        size=(z[:38]+4.2)*26
        ax.scatter(x[:38],y[:38],s=size,facecolor="#6f9dbf",edgecolor=BLUE,alpha=.62)
        for value in [50,100,150]:
            ax.scatter([],[],s=value,facecolor="#6f9dbf",edgecolor=BLUE,alpha=.62,label=f"{value//2} 单位")
        ax.legend(title="第三变量",frameon=False,fontsize=10,title_fontsize=11,loc="lower right")
    elif kind=="density-contour":
        grid=np.mgrid[-3:3:90j,-3.5:2.5:90j]
        kde=gaussian_kde(np.vstack([x,y]))
        d=kde(grid.reshape(2,-1)).reshape(grid.shape[1:])
        colors=ax.contour(*grid,d,levels=6,cmap="Blues")
        ax.scatter(x,y,s=9,color=BLUE,alpha=.20)
        ax.clabel(colors,fontsize=9,fmt="%.02f")
    elif kind=="ellipse":
        ax.scatter(x,y,s=18,color=BLUE,alpha=.5)
        values,vectors=np.linalg.eigh(np.cov(x,y))
        angle=np.degrees(np.arctan2(vectors[1,-1],vectors[0,-1]))
        width,height=2*np.sqrt(values[::-1]*chi2.ppf(.95,2))
        ax.add_patch(Ellipse((x.mean(),y.mean()),width,height,angle=angle,fill=False,edgecolor=RED,linewidth=1.7))
        ax.set_aspect("equal",adjustable="datalim")
    elif kind=="binned-relationship":
        ax.scatter(x,y,color=BLUE,s=13,alpha=.29)
        order=np.argsort(x)
        subsets=np.array_split(order,8)
        mean=[y[ix].mean() for ix in subsets]
        xx=[x[ix].mean() for ix in subsets]
        lo,hi=np.array([np.quantile(y[ix],[.25,.75]) for ix in subsets]).T
        ax.vlines(xx,lo,hi,color=RED,lw=1.5)
        ax.scatter(xx,mean,marker="D",color=RED,s=35,label="箱内均值")
        ax.legend(frameon=False,loc="lower right")
    else:
        ax.scatter(x,y,color=BLUE,s=15,alpha=.37)
        smooth=lowess(y,x,frac=.34)
        ax.plot(*smooth.T,color=RED,lw=2.1,label="LOWESS")
        ax.legend(frameon=False,loc="lower right")
    ax.set(xlabel="解释变量 x",ylabel="响应 y")
    if kind=="bubble":
        emit(kind,fig,["解释变量","响应","第三变量"],x[:38],y[:38],size/2)
    else:
        emit(kind,fig,["解释变量","响应"],x,y)


def parallel_axes():
    rng=np.random.default_rng(528)
    groups=np.repeat([0,1],12)
    raw=rng.normal(size=(len(groups),5))+groups[:,None]*np.array([1.3,-1.5,1.2,-.2,.8])
    z=(raw-raw.mean(axis=0))/raw.std(axis=0,ddof=1)
    fig,ax=panel(grid_axis="x")
    for label,color,style in [(0,BLUE,"-"),(1,RED,"--")]:
        for i, row in enumerate(z[groups==label]):
            ax.plot(row,color=color,alpha=.48,linestyle=style,label=f"组 {label+1}" if i==0 else None)
    ax.set(ylabel="标准化值",xticks=range(5),xticklabels=list("ABCDE"))
    ax.legend(frameon=False,loc="upper right")
    save_example("parallel-coordinates",fig,["组别",*list("ABCDE")],((g+1,*r) for g,r in zip(groups,z)))


def mosaic():
    counts=np.array([[31,12,7],[14,21,10],[9,15,24]])
    x=0
    groups=["甲站","乙站","丙站"]
    choices=["方案 A","方案 B","方案 C"]
    fig,ax=panel()
    for j,col in enumerate(counts):
        width=col.sum()/counts.sum()
        y=0
        for i,count in enumerate(col):
            h=count/col.sum()
            ax.add_patch(Rectangle((x,y),width,h,facecolor=[BLUE,TEAL,GOLD][i],
                                   edgecolor="white",linewidth=1.8,label=choices[i] if j==0 else None))
            ax.text(x+width/2,y+h/2,str(count),ha="center",va="center",color="white",fontsize=12)
            y+=h
        ax.text(x+width/2,-.045,groups[j],ha="center",va="top",fontsize=13)
        x+=width
    ax.set(xlim=(0,1),ylim=(0,1),xticks=[],ylabel="站内占比",xlabel="")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.02),frameon=False,ncols=3,fontsize=12)
    fig.subplots_adjust(top=.85)
    save_example("mosaic",fig,["站点","方案","记录数"],((g,v,counts[i,j]) for i,g in enumerate(groups) for j,v in enumerate(choices)))


def plots():
    for kind in ("violin","raincloud","boxen"):
        group_distribution(kind)
    dot_frequency()
    missing_matrix()
    for kind in ("bar","grouped-bar","stacked-share"):
        bars(kind)
    dumbbell()
    for kind in ("mean-ci","effect-size"):
        interval_comparison(kind)
    for kind in ("forest","funnel"):
        synthesis(kind)
    bland_altman()
    power_curve()
    scatter_matrix()
    for kind in ("bubble","density-contour","ellipse","binned-relationship","loess"):
        relationship(kind)
    parallel_axes()
    mosaic()
