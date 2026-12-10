# RepoInsight Research Findings

## 1. Research Objective

This project investigates automated GitHub issue
prioritization using textual information, engineered
issue characteristics, and repository-level context.

## 2. Dataset

The research dataset was collected using the GitHub API
from three open-source repositories:

- Flutter
- Angular
- Kubernetes

A total of 2,073 issues were collected.

After removing conflicting priority labels, 2,061
valid labeled issues remained.

The dataset was divided into:

- Training dataset: 1,649 issues
- Testing dataset: 412 issues

Priority-defining labels were removed from model inputs
to reduce direct target leakage.

## 3. Original Algorithm Evaluation

The original multi-factor algorithm used manually
assigned weights for severity, engagement, issue age,
inactivity, and repository context.

| Method | Accuracy | Macro F1 |
|---|---:|---:|
| Majority Class | 43.93% | 15.26% |
| Keyword Baseline | 29.37% | 22.62% |
| TF-IDF Logistic Regression | 62.86% | 61.63% |
| Original Multi-Factor | 20.39% | 15.30% |

The manually weighted algorithm performed poorly.

Diagnostic analysis identified a negative Spearman
correlation of -0.245 between the calculated score
and maintainer-assigned priority in the training data.

## 4. Data-Driven Models

A numerical-feature classifier and a hybrid classifier
were developed following the diagnostic analysis.

The hybrid model combines TF-IDF text representations
with five normalized numerical factors.

Five-fold grouped cross-validation was performed
using the training dataset.

| Model | Mean Accuracy | Mean Macro F1 |
|---|---:|---:|
| Text Only | 64.65% | 62.11% |
| Numerical Only | 47.37% | 43.32% |
| Hybrid | 65.56% | 63.36% |

The hybrid model achieved the highest mean performance,
although the improvement over the text-only model
was modest and statistical significance was not
established.

## 5. Ablation Study

Eight feature configurations were evaluated across
five validation folds.

Removing inactivity produced the largest reduction
among the single-factor removal experiments.

Removing engagement produced a marginal improvement
of 0.11 percentage points in mean Macro F1.

All five factors were retained for the initial
hybrid implementation.

## 6. Cross-Repository Generalization

Each repository was held out while models were trained
using the remaining repositories in the training
partition.

| Repository | Text Only | Numerical Only | Hybrid |
|---|---:|---:|---:|
| Angular | 19.92% | 20.07% | 19.76% |
| Flutter | 24.75% | 15.16% | 19.66% |
| Kubernetes | 35.65% | 25.47% | 37.22% |

All values represent Macro F1.

The results demonstrate limited generalization
to unfamiliar repositories.

The hybrid model performed best on Kubernetes,
but did not consistently outperform the text-only
model across repositories.

## 7. Research Limitations

- Priority definitions differ between repositories.
- The dataset was collected using priority-based sampling.
- Class distributions may not represent natural issue
  distributions.
- Repository statistics are calculated from sampled
  issues rather than complete repository histories.
- Repository context is computed at partition level.
- Engagement and temporal features represent
  retrospective issue information.
- Exact duplicate text grouping does not eliminate
  all possible near-duplicate leakage.
- Angular contains very few critical issues.
- Model probabilities have not been independently
  calibrated.
- The original test results informed subsequent
  research decisions.
- The revised models require fresh independent
  evaluation for stronger confirmation.

## 8. Conclusion

The experiments demonstrate that manually selected
priority weights do not necessarily align with
maintainer-assigned priorities.

Text-based supervised classification provides a
stronger baseline than the original scoring algorithm.

Combining textual and numerical features produces
a modest improvement during internal validation,
but generalization across repositories remains
a significant challenge.

RepoInsight should therefore support human issue
triage rather than replace maintainer decisions.

## 9. Research Figures

- figures/class_distribution.png
- figures/original_model_comparison.png
- figures/cross_validation.png
- figures/ablation_study.png
- figures/cross_repository.png
