from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np


class ResearchVisualizer:

    def __init__(self, output_directory="docs/figures"):
        self.output_directory = Path(output_directory)

        self.output_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def save_figure(self, figure, filename):
        path = self.output_directory / filename

        figure.tight_layout()

        figure.savefig(
            path,
            dpi=200,
            bbox_inches="tight"
        )

        plt.close(figure)

        return path

    def plot_model_comparison(self, dataframe):
        figure, axis = plt.subplots(figsize=(11, 6))

        positions = np.arange(len(dataframe))
        width = 0.25

        metrics = {
            "accuracy": "Accuracy",
            "balanced_accuracy": "Balanced Accuracy",
            "macro_f1": "Macro F1"
        }

        for index, (column, label) in enumerate(
            metrics.items()
        ):
            bars = axis.bar(
                positions + (index - 1) * width,
                dataframe[column] * 100,
                width,
                label=label
            )

            axis.bar_label(
                bars,
                fmt="%.1f",
                fontsize=8,
                padding=3
            )

        axis.set_xticks(positions)

        axis.set_xticklabels(
            dataframe["model"],
            rotation=15,
            ha="right"
        )

        axis.set_ylabel("Performance (%)")
        axis.set_ylim(0, 100)

        axis.set_title(
            "Original Held-Out Model Comparison"
        )

        axis.legend()
        axis.grid(axis="y", alpha=0.2)

        return self.save_figure(
            figure,
            "original_model_comparison.png"
        )

    def plot_cross_validation(self, dataframe):
        figure, axis = plt.subplots(figsize=(10, 6))

        for model, records in dataframe.groupby("model"):
            records = records.sort_values("fold")

            axis.plot(
                records["fold"],
                records["macro_f1"] * 100,
                marker="o",
                linewidth=2,
                label=model
            )

        axis.set_xticks([1, 2, 3, 4, 5])

        axis.set_xlabel("Validation Fold")
        axis.set_ylabel("Macro F1 (%)")
        axis.set_ylim(0, 100)

        axis.set_title(
            "Five-Fold Supervised Model Validation"
        )

        axis.legend()
        axis.grid(alpha=0.3)

        return self.save_figure(
            figure,
            "cross_validation.png"
        )

    def plot_ablation_study(self, dataframe):
        dataframe = dataframe.sort_values(
            "mean_macro_f1"
        )

        figure, axis = plt.subplots(figsize=(10, 6))

        bars = axis.barh(
            dataframe["experiment"],
            dataframe["mean_macro_f1"] * 100,
            xerr=dataframe["std_macro_f1"] * 100,
            capsize=4
        )

        axis.bar_label(
            bars,
            fmt="%.2f",
            padding=10,
            fontsize=9
        )

        axis.set_xlabel("Mean Macro F1 (%)")
        axis.set_xlim(0, 100)

        axis.set_title(
            "Multi-Factor Ablation Study"
        )

        axis.grid(axis="x", alpha=0.2)

        return self.save_figure(
            figure,
            "ablation_study.png"
        )

    def plot_cross_repository(self, dataframe):
        table = dataframe.pivot(
            index="held_out_repository",
            columns="model",
            values="macro_f1"
        ) * 100

        figure, axis = plt.subplots(figsize=(11, 6))

        table.plot(
            kind="bar",
            ax=axis,
            width=0.75
        )

        for container in axis.containers:
            axis.bar_label(
                container,
                fmt="%.1f",
                fontsize=8,
                padding=3
            )

        axis.set_title(
            "Cross-Repository Generalization"
        )

        axis.set_ylabel("Macro F1 (%)")
        axis.set_xlabel("Held-Out Repository")
        axis.set_ylim(0, 100)

        axis.tick_params(
            axis="x",
            rotation=15
        )

        axis.legend(title="Model")
        axis.grid(axis="y", alpha=0.2)

        return self.save_figure(
            figure,
            "cross_repository.png"
        )

    def plot_class_distribution(self, dataframe):
        counts = dataframe[
            "ground_truth_priority"
        ].value_counts().reindex(
            ["Low", "Medium", "High", "Critical"],
            fill_value=0
        )

        figure, axis = plt.subplots(figsize=(8, 5))

        bars = axis.bar(
            counts.index,
            counts.values
        )

        axis.bar_label(
            bars,
            padding=3
        )

        axis.set_ylim(
            0,
            max(counts.max() * 1.15, 1)
        )

        axis.set_xlabel("Priority Class")
        axis.set_ylabel("Number of Issues")

        axis.set_title(
            "Research Dataset Class Distribution"
        )

        axis.grid(axis="y", alpha=0.2)

        return self.save_figure(
            figure,
            "class_distribution.png"
        )