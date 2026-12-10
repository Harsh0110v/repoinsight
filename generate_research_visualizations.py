from src.dataset_storage import DatasetStorage
from src.research_visualizer import ResearchVisualizer


def main():
    storage = DatasetStorage("data/processed")

    visualizer = ResearchVisualizer()

    comparison = storage.load_csv(
        "research", "comparison"
    )

    validation = storage.load_csv(
        "hybrid", "validation_folds"
    )

    ablation = storage.load_csv(
        "ablation", "summary"
    )

    cross_repository = storage.load_csv(
        "research", "cross_repository"
    )

    dataset = storage.load_csv(
        "research_cleaned", "repositories"
    )

    print("\nResearch Visualization Generation")
    print("-" * 60)

    paths = [
        visualizer.plot_model_comparison(comparison),
        visualizer.plot_cross_validation(validation),
        visualizer.plot_ablation_study(ablation),
        visualizer.plot_cross_repository(cross_repository),
        visualizer.plot_class_distribution(dataset)
    ]

    for path in paths:
        print(f"Generated: {path}")

    print("\nTotal figures:", len(paths))

    print("\nAll research visualizations generated.")


if __name__ == "__main__":
    main()