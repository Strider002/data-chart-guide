"""Reproduce the spectrogram example from the Data Chart Guide.

The seeded observations or model fit are reconstructed here. Running the script
writes its PNG and CSV, and alternate views where applicable. The guide's CSV
contains that same example's inputs or plotted statistics.

Use --font with a Chinese font file if your system has no supported installed
Chinese font. Dependencies are listed in the guide's requirements.txt.
"""

import argparse
from pathlib import Path as FilePath

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
from scipy.signal import fftconvolve
from scipy.signal import spectrogram
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = 'spectrogram'


INK = "#172538"


MUTED = "#455469"


FIGURE_SIZE = (7.0, 4.475)


LINE = "#dae3eb"


def configure_plotting(font_path):
    if font_path:
        font_manager.fontManager.addfont(font_path)
        family = font_manager.FontProperties(fname=font_path).get_name()
    else:
        for candidate in ["SimSun", "Songti SC", "Noto Serif CJK SC", "Noto Sans CJK SC"]:
            try:
                font_manager.findfont(candidate, fallback_to_default=False)
            except ValueError:
                continue
            family = candidate
            break
        else:
            raise SystemExit("Install a Chinese font or pass --font with its file path.")

    plt.rcParams.update({
        "font.family": [family, "DejaVu Sans"],
        "font.size": 16,
        "axes.labelcolor": INK,
        "axes.edgecolor": "#71839a",
        "axes.linewidth": .85,
        "axes.unicode_minus": False,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 15,
        "ytick.labelsize": 15,
        "legend.fontsize": 14,
        "lines.solid_capstyle": "round",
        "savefig.facecolor": "white",
    })


def transient_signal():
    rng=np.random.default_rng(482)
    fs=80
    time=np.arange(720)/fs
    signal=np.sin(2*np.pi*(4*time+.78*time**2))+(.63*np.sin(2*np.pi*21*time))*(time>4.8)+rng.normal(0,.17,len(time))
    return fs,time,signal


def panel(*, grid_axis="both", margins=(.15, .95, .17, .93)):
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    left, right, bottom, top = margins
    fig.subplots_adjust(left=left, right=right, bottom=bottom, top=top)
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=LINE, linewidth=.72)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def save_example(slug, fig, columns, rows):
    if SELECTED_EXAMPLE is not None and SELECTED_EXAMPLE != slug:
        plt.close(fig)
        return
    fig.savefig(ROOT / "assets" / "charts" / f"{slug}.png", dpi=160)
    spatial = next((axis for axis in fig.axes if axis.name == "3d"), None)
    if spatial is not None:
        views = ROOT / "assets" / "views"
        views.mkdir(exist_ok=True)
        azimuth = spatial.azim
        spatial.view_init(elev=25, azim=azimuth + 95)
        fig.savefig(views / f"{slug}-reverse.png", dpi=160)
        spatial.view_init(elev=90, azim=azimuth)
        spatial.set_zticks([])
        spatial.set_zlabel("")
        fig.savefig(views / f"{slug}-top.png", dpi=160)
    plt.close(fig)
    with (ROOT / "assets" / "data" / f"{slug}.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([float(value) if isinstance(value, (float, np.floating))
                             else value for value in row])


def emit(slug, fig, labels, *columns):
    save_example(slug, fig, labels, zip(*columns))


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


def main():
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Path to a Chinese font file")
    parser.add_argument("--output", type=FilePath, default=ROOT, help="Output directory")
    options = parser.parse_args()
    ROOT = options.output
    configure_plotting(options.font)
    for folder in ("charts", "data"):
        (ROOT / "assets" / folder).mkdir(parents=True, exist_ok=True)
    time_frequency('spectrogram')


if __name__ == "__main__":
    main()
