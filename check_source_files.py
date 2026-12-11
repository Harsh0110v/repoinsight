from src.code_analysis.file_collector import FileCollector


def main():
    collector = FileCollector()

    files = collector.collect_files("src")

    print("\nSource File Collection")
    print("=" * 60)

    print(f"Python files collected: {len(files)}")

    print("\nSample files:")

    for file in files[:10]:
        print(
            f"{file['relative_path']} "
            f"({file['size_bytes']} bytes)"
        )

    print("\nTotal source size:")

    total_size = sum(
        file["size_bytes"]
        for file in files
    )

    print(f"{total_size:,} bytes")


if __name__ == "__main__":
    main()