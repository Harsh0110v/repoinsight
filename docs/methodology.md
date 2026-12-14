
# Methodology

## Data Collection

The research data was collected using the GitHub REST API from Flutter, Angular and Kubernetes.

After cleaning 2,073 collected issues, 2,061 valid issues remained. These were divided into 1,649 training and 412 testing records.

## Data Processing

- Remove duplicate records and conflicting priority labels.
- Clean issue titles and descriptions.
- Process timestamps and missing values.
- Generate numerical and textual features.
- Remove priority-defining labels from model inputs.

## Issue Prioritization

The priority score is calculated using five normalized factors.

| Factor | Weight |
|---|---:|
| Severity | 40% |
| Engagement | 25% |
| Issue age | 15% |
| Inactivity | 10% |
| Repository context | 10% |

Each factor is multiplied by its weight. The combined score ranges from 0 to 100.

## Duplicate Detection

TF-IDF converts issue text into numerical vectors. Cosine similarity is used to identify potentially duplicate issues.

## Machine Learning

Three classification approaches were investigated:

- Text-based logistic regression
- Numerical-feature logistic regression
- Hybrid logistic regression

The models were evaluated using accuracy, balanced accuracy and Macro F1.

Grouped cross-validation and cross-repository experiments were used to investigate model reliability.

## Code Risk Analysis

Radon, Bandit and Ruff are used to analyze Python files.

The risk score combines complexity (35%), security (40%) and code quality (25%).

## Developer Recommendations

Developers are ranked using textual expertise (45%), historical experience (25%), recent issue participation proxy (20%) and contributions (10%).

## Conclusion

The experiments showed that text-based classification performed better than the original weighted algorithm.

The hybrid model showed a small improvement during internal validation, but further independent evaluation is needed.

Detailed results are available in [Research Findings](research_findings.md).
