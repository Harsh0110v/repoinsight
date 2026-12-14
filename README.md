
# RepoInsight

RepoInsight is a Python application for GitHub issue prioritization and repository analysis. I developed this project as part of my university data science assignment.

The main idea is to help developers identify important issues and understand repository activity without reviewing every issue manually.

## Features

- GitHub repository and issue analysis
- Multi-factor issue prioritization
- Duplicate issue detection
- Machine learning based priority prediction
- Repository statistics and visualizations
- Python source code risk analysis
- Developer recommendations

## Technologies

Python, pandas, scikit-learn, Streamlit, Plotly, GitHub REST API, Radon, Bandit and Ruff.

## Project Structure

```text
repoinsight/
|-- src/          # Data processing and algorithms
|-- dashboard/    # Streamlit interface
|-- tests/        # Automated tests
|-- data/         # Generated datasets
|-- models/       # Trained models
|-- docs/         # Documentation and research figures
|-- app.py
|-- requirements.txt
```

## Installation

```powershell
git clone https://github.com/Harsh0110v/repoinsight.git
cd repoinsight
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and add your GitHub token.

## Run the Application

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

Example repository: https://github.com/pallets/flask

## Generate Models

Datasets and trained models are not included in GitHub. Run these scripts to enable machine learning predictions:

```powershell
python collect_research_dataset.py
python prepare_research_dataset.py
python check_dataset_split.py
python generate_research_features.py
python export_priority_model.py
python export_hybrid_model.py
```

## Research

I collected 2,073 GitHub issues from Flutter, Angular and Kubernetes. After preprocessing, 2,061 issues remained.

The original weighted scoring algorithm was compared with traditional machine learning methods.

| Method | Test Accuracy | Macro F1 |
|---|---:|---:|
| Majority Class | 43.93% | 15.26% |
| Keyword Baseline | 29.37% | 22.62% |
| Logistic Regression | 62.86% | 61.63% |
| Multi-Factor Algorithm | 20.39% | 15.30% |

A hybrid model was later developed, achieving a mean Macro F1 of 63.36% during five-fold cross-validation.

The results showed that manually selected weights were not always reliable and that predicting priorities across different repositories remains difficult.

## Repeat the Experiments

After generating the models and datasets:

```powershell
python compare_all_methods.py
python validate_hybrid_model.py
python run_ablation_study.py
python evaluate_cross_repository.py
python generate_research_visualizations.py
```

Results may differ because GitHub data changes over time.

## Testing

```powershell
python -m pytest -q
```

600 automated tests passed during final development validation.
## Documentation

- [System Architecture](docs/architecture.md)
- [Methodology](docs/methodology.md)
- [Research Findings](docs/research_findings.md)
## Limitations

The application depends on available GitHub data and API limits. Machine learning predictions and risk scores are recommendations and should be reviewed by developers.

Source code analysis currently supports Python files only.
