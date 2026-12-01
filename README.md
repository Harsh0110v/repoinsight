# RepoInsight

RepoInsight is a repository analytics and intelligent
issue prioritization tool for GitHub projects.

## Project Overview
Managing a large number of GitHub issues can be difficult,
especially when issues do not have clear priority labels.
This project aims to help developers identify important
issues by analyzing issue descriptions, user engagement,
issue age and repository activity.

## Project Objectives
- Collect real repository data using the GitHub API.
- Build and prepare a research dataset.
- Develop a multifactor issue prioritization algorithm.
- Identifing potentially duplicate issues.
- Compare the proposed algorithm with traditional
  machine learning approaches.
- Present recommendations through an interactive dashboard.

## Technologies

- Python
- GitHub REST API
- pandas
- scikitlearn
- Streamlit
- pytest

## Project Structure

    repoinsight/
    ├── src/
    ├── data/
    ├── tests/
    ├── docs/
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Installation

Create a virtual environment:

    python -m venv .venv

Activate the environment on Windows:

    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Development Status

The project is currently in its initial development stage.

Features will be implemented and evaluated incrementally
throughout the development process.

## Academic Purpose

This project is being developed as part of a university
data science project to investigate multi-factor GitHub
issue prioritization.