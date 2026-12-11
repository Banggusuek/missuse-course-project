# Investigation model and feature notes

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

The reference practical model is Ariel's development-selected five-minute Logistic Regression, C=1, balanced class weights, seed 42. It uses train-fitted category vocabularies, explicit missing/unknown categories, median numeric imputation and standard scaling. Its predictors are behavioral summaries and coarse context; principal identifiers, source values, labels, scenarios and dataset membership are excluded. The feature dictionary describes the reference features, and feature_sets.csv lists every additional representation.

The reference fit contains 15,511 events and six positive windows across two attack types. Validation has only one positive window. The additional three development diagnostics expose unstable rankings under held-out scenario types; they do not justify a finely tuned model. Fixed additional LR models remain exploratory alternatives and do not replace the original selection.

The offline application provides a window LR/volume queue and all-record event rule, rarity and learned-score queues. Scores are ordering values. Window evidence becomes complete at window end, and an SDK/service proxy describes client context. Offline evidence excerpts describe observable context; verified grouped linear SHAP values for LR are available in local SOC exports. Benchmarks retain their supplied labels separately from the ranking.

The full model finds all 14 Ariel positive windows in 37 reviews, but neither confirmed BOTS window in 22. Removing all categorical context reduces Ariel coverage; removing region alone does not change either primary or transfer ranks. Semantic features improve the two-window BOTS case while losing Ariel coverage. Unsupported unknown-category columns have zero learned LR coefficients. Fixed thresholds do not preserve their validation alert rate on test.

This model supports comparative investigation within the available data. Prospective credential-compromise detection, production false-positive rates, mature identity baselines, calibrated compromise probabilities and measured analyst savings have not been established. Keep the transparent scores and event path available when examining another environment.
