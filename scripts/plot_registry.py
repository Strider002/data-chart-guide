"""Bind chart slugs to their reproducible Python entry points."""

import additional_charts as additional
import chart_base as base
import reference_charts as reference
import v1_domains as domains
import v1_exploration as exploration
import v1_modeling as modeling
import v1_spatial as spatial
import v11_diagnose
import v11_domains
import v11_evaluate
import v11_explore


PLOTS = {
    "histogram": (base.histogram,), "boxplot": (base.boxplot,), "correlation": (base.correlation,),
    "scatter-fit": (base.regression_examples,), "residual": (base.regression_examples,),
    "actual-predicted": (base.actual_predicted,), "forecast": (base.forecast,), "scree": (base.scree,),
    "vector-field": (base.vector_field,),
    "density": (additional.density,), "ecdf": (additional.ecdf,), "qq": (additional.qq,),
    "hexbin": (additional.hexbin,), "coefficients": (additional.coefficients,),
    "interaction": (additional.interaction,), "scale-location": (additional.scale_location,),
    "cooks-distance": (additional.cooks_distance,), "partial-dependence": (additional.partial_dependence,),
    "time-series": (additional.time_series,), "acf": (additional.acf,), "rolling-error": (additional.rolling_error,),
    "pca-biplot": (additional.pca_biplot,), "dendrogram": (additional.clustered_tree,),
    "roc": (additional.classifier_curves,), "precision-recall": (additional.classifier_curves,),
    "missing-patterns": (reference.missing_patterns,), "paired-lines": (reference.paired_lines,),
    "confusion-matrix": (reference.confusion_heatmap,), "calibration": (reference.calibration_plot,),
    "learning-curve": (reference.training_size_curve,), "stl": (reference.stl_decomposition,),
    "permutation-importance": (reference.shuffled_importance,), "silhouette": (reference.cluster_silhouette,),
    "pareto-front": (reference.pareto_front,),
    **{s:(exploration.group_distribution,s) for s in ("violin","raincloud","boxen")},
    **{s:(exploration.bars,s) for s in ("bar","grouped-bar","stacked-share")},
    **{s:(exploration.interval_comparison,s) for s in ("mean-ci","effect-size")},
    **{s:(exploration.synthesis,s) for s in ("forest","funnel")},
    **{s:(exploration.relationship,s) for s in ("bubble","density-contour","ellipse","binned-relationship","loess")},
    "dot-frequency": (exploration.dot_frequency,), "missing-matrix": (exploration.missing_matrix,),
    "dumbbell": (exploration.dumbbell,), "bland-altman": (exploration.bland_altman,),
    "power": (exploration.power_curve,), "scatter-matrix": (exploration.scatter_matrix,),
    "parallel-coordinates": (exploration.parallel_axes,), "mosaic": (exploration.mosaic,),
    **{s:(modeling.score_curves,s) for s in ("threshold","ks","gains","lift")},
    **{s:(modeling.temporal_structure,s) for s in ("pacf","lag")},
    "training-loss": (modeling.training_loss,), "validation-curve": (modeling.tuning_curve,),
    "model-error": (modeling.cross_model,), "seasonal-subseries": (modeling.seasonal_subseries,),
    "periodogram": (modeling.spectrum,), "forecast-fan": (modeling.fan,), "changepoint": (modeling.changepoint,),
    "rolling-correlation": (modeling.rolling_correlation,), "time-calendar": (modeling.calendar_map,),
    "vif": (modeling.vif,), "leverage": (modeling.leverage,), "bootstrap": (modeling.boot,),
    "tornado": (modeling.tornado,), "ale": (modeling.ale,), "mcmc-trace": (modeling.mcmc_trace,),
    "shap-waterfall": (modeling.shap_waterfall,),
    "cluster-elbow": (domains.elbow,), "tsne": (domains.embedding,),
    "cluster-profile": (domains.cluster_heatmap,"cluster-profile"), "pca-loading": (domains.cluster_heatmap,"pca-loading"),
    "distance-heatmap": (domains.distance_heatmap,), "convergence": (domains.convergence,),
    "feasible-region": (domains.feasible_region,), "gantt": (domains.gantt,),
    "kaplan-meier": (domains.survival_plot,"kaplan-meier"), "nelson-aalen": (domains.survival_plot,"nelson-aalen"),
    "weibull": (domains.weibull_plot,), "control-chart": (domains.control_chart,),
    "scatter-3d": (spatial.scatter3,), "coordinate-errors-3d": (spatial.errors3,),
    "covariance-ellipsoid": (spatial.ellipsoid3,), "ecdf-surface": (spatial.ecdf_surface,),
    "response-surface": (spatial.response_surface,), "triangulated-surface": (spatial.triangulated_surface,),
    "space-time-trajectory": (spatial.space_time,), "spectral-waterfall": (spatial.spectral_waterfall,),
    "tetrahedral-composition": (spatial.tetrahedral,),
    **v11_explore.PLOTS, **v11_evaluate.PLOTS, **v11_diagnose.PLOTS, **v11_domains.PLOTS,
}
