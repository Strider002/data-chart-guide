"""Regenerate the example figures and their CSV files."""

import argparse

from chart_base import (
    ROOT, actual_predicted, boxplot, configure_plotting, correlation, forecast,
    histogram, regression_examples, scree, vector_field,
)
from additional_charts import (
    acf, classifier_curves, clustered_tree, coefficients, cooks_distance, density,
    ecdf, hexbin, interaction, partial_dependence, pca_biplot, qq, rolling_error,
    scale_location, time_series,
)
from reference_charts import REFERENCE_CHARTS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Path to a Chinese font for image labels")
    configure_plotting(parser.parse_args().font)
    for folder in ("charts", "data"):
        (ROOT / "assets" / folder).mkdir(parents=True, exist_ok=True)
    for generate in (
        histogram, density, boxplot, ecdf, qq, regression_examples, correlation,
        hexbin, coefficients, interaction, scale_location, cooks_distance,
        actual_predicted, partial_dependence, time_series, forecast, acf,
        rolling_error, scree, pca_biplot, clustered_tree, vector_field, classifier_curves,
        *REFERENCE_CHARTS,
    ):
        generate()


if __name__ == "__main__":
    main()
