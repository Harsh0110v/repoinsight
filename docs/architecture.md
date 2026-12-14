
# System Architecture

RepoInsight is divided into three main parts: data collection, analysis and the dashboard.

## Architecture

```mermaid
flowchart TD
    A[GitHub API] --> B[Data Collection]
    B --> C[Data Cleaning]
    C --> D[Feature Engineering]
    D --> E[Priority Scoring]
    D --> F[Duplicate Detection]
    D --> G[ML Prediction]
    B --> H[Code Analysis]
    B --> I[Developer Analysis]
    E --> J[Streamlit Dashboard]
    F --> J
    G --> J
    H --> J
    I --> J
    D --> J
```

## Main Components

| Component | Purpose |
|---|---|
| Data Collection | Retrieves issues and repository information from GitHub. |
| Data Processing | Cleans data and generates features. |
| Analysis | Calculates scores, similarities and recommendations. |
| Machine Learning | Trains and loads priority prediction models. |
| Dashboard | Displays results, charts and recommendations. |

## Research Workflow

```mermaid
flowchart TD
    A[GitHub Issues] --> B[Dataset Preparation]
    B --> C[Training and Testing Split]
    C --> D[Feature Engineering]
    D --> E[Model Training]
    E --> F[Evaluation]
    F --> G[Research Results]
    E --> H[Saved Models]
```

## Storage

The project does not use a database. Datasets are stored in CSV and JSON files, while trained models are saved using Joblib.

Streamlit session state stores the current repository analysis results.

## Design

I separated the processing logic from the dashboard to make the individual components easier to develop, test and maintain.
