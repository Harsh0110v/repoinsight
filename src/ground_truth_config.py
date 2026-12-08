PRIORITY_LABEL_MAPPING = {
    "critical": "Critical",
    "priority: critical": "Critical",
    "priority: p0": "Critical",
    "p0": "Critical",

    "high priority": "High",
    "priority: high": "High",
    "priority: p1": "High",
    "p1": "High",

    "medium priority": "Medium",
    "priority: medium": "Medium",
    "priority: p2": "Medium",
    "p2": "Medium",

    "low priority": "Low",
    "priority: low": "Low",
    "priority: p3": "Low",
    "p3": "Low"
}


REPOSITORY_PRIORITY_LABELS = {
    "flutter/flutter": {
        "P0": "Critical",
        "P1": "High",
        "P2": "Medium",
        "P3": "Low"
    },

    "angular/angular": {
        "P0": "Critical",
        "P1": "High",
        "P2": "Medium",
        "P3": "Low",
        "P4": "Low"
    },

    "kubernetes/kubernetes": {
        "priority/critical-urgent": "Critical",
        "priority/important-soon": "High",
        "priority/important-longterm": "Medium",
        "priority/backlog": "Low",
        "priority/awaiting-more-evidence": "Low"
    }
}


RESEARCH_REPOSITORIES = [
    "flutter/flutter",
    "angular/angular",
    "kubernetes/kubernetes"
]


MAX_ISSUES_PER_LABEL = 200

MAX_PAGES_PER_LABEL = 5