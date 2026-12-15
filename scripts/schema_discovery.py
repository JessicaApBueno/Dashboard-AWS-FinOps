import argparse
import gzip
import csv
from pathlib import Path


def discover_schema(path):
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = next(reader)

    print("\n=== FOCUS - Schema Discovery ===")
    print(f"Dataset: {path.name}")
    print(f"Total de colunas: {len(columns)}\n")

    for i, column in enumerate(columns, 1):
        print(f"{i:02d} - {column}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Discover the schema of a compressed FOCUS dataset."
    )

    parser.add_argument(
        "dataset",
        type=Path,
        help="Path to the CSV.GZ dataset"
    )

    args = parser.parse_args()
    discover_schema(args.dataset)
