import argparse
import gzip
import csv
import time
from pathlib import Path
from collections import Counter, defaultdict


def profile_data(path):
    start = time.perf_counter()

    total = 0
    invalid = 0
    providers = Counter()
    currencies = defaultdict(Counter)
    periods = defaultdict(Counter)
    categories = defaultdict(Counter)

    print("Iniciando Data Profiling...", flush=True)

    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = next(reader)
        idx = {name: i for i, name in enumerate(columns)}

        for row in reader:
            total += 1

            if len(row) != len(columns):
                invalid += 1
                continue

            provider = row[idx["ProviderName"]]
            currency = row[idx["BillingCurrency"]]
            category = row[idx["ChargeCategory"]]

            period = (
                row[idx["BillingPeriodStart"]],
                row[idx["BillingPeriodEnd"]]
            )

            providers[provider] += 1
            currencies[provider][currency] += 1
            periods[provider][period] += 1
            categories[provider][category] += 1

            if total % 1000000 == 0:
                print(f"Processados: {total:,} registros", flush=True)

    print("\n=== FOCUS - DATA PROFILING ===")
    print(f"Dataset: {path.name}")
    print(f"Total de registros: {total:,}")
    print(f"Registros estruturalmente invalidos: {invalid:,}")
    print(f"Provedores identificados: {len(providers)}")

    for provider, count in providers.most_common():
        print(f"\n{'=' * 50}")
        print(f"PROVEDOR: {provider!r}")
        print(f"Registros: {count:,}")
        print(f"Representatividade: {count / total * 100:.4f}%")

        print("\nMoedas:")
        for currency, qty in currencies[provider].items():
            print(f"  {currency!r}: {qty:,}")

        print("\nPeriodos de faturamento:")
        for period, qty in sorted(periods[provider].items()):
            print(f"  {period[0]} -> {period[1]}: {qty:,}")

        print("\nCategorias de cobranca:")
        for category, qty in categories[provider].most_common():
            print(f"  {category!r}: {qty:,}")

    print(f"\nTempo de processamento: {time.perf_counter() - start:.2f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Profile a compressed FOCUS dataset."
    )

    parser.add_argument(
        "dataset",
        type=Path,
        help="Path to the CSV.GZ dataset"
    )

    args = parser.parse_args()
    profile_data(args.dataset)
