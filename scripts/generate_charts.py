"""Regenerate the guide's example figures, CSV files and standalone scripts."""

import argparse

from chart_base import ROOT, configure_plotting
from plot_registry import PLOTS
from standalone import write_examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Path to a Chinese font for image labels")
    args = parser.parse_args()
    configure_plotting(args.font)
    for folder in ("charts", "data", "python"):
        (ROOT / "assets" / folder).mkdir(parents=True, exist_ok=True)
    for generate, *call_args in dict.fromkeys(PLOTS.values()):
        generate(*call_args)
    write_examples(ROOT / "assets" / "python", PLOTS)


if __name__ == "__main__":
    main()
