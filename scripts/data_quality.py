import argparse
import csv
import gzip
import json
import time

from pathlib import Path
from decimal import Decimal, InvalidOperation
from datetime import datetime
from functools import lru_cache
from collections import Counter, defaultdict


NUMERIC_FIELDS = (
    "BilledCost",
    "EffectiveCost",
    "ListCost",
    "ContractedCost",
    "ContractedUnitPrice",
    "ListUnitPrice",
    "ConsumedQuantity",
    "PricingQuantity"
)

GOVERNANCE_FIELDS = (
    "BillingCurrency",
    "BillingAccountId",
    "SubAccountId",
    "ResourceId",
    "Tags"
)

NULL_TOKENS = {"null", "none", "nan", "n/a"}


def classify_value(value, numeric=False):
    value = value.strip()

    if not value:
        return "empty"

    if value.lower() in NULL_TOKENS:
        return "textual_null"

    if not numeric:
        return "present"

    try:
        number = Decimal(value)

        if not number.is_finite():
            return "non_finite"

        if number == 0:
            return "zero"

        if number < 0:
            return "negative"

        return "positive"

    except InvalidOperation:
        return "invalid_numeric"


@lru_cache(maxsize=100000)
def validate_period(start, end):
    if not start.strip() or not end.strip():
        return "missing"

    try:
        start_date = datetime.fromisoformat(
            start.replace("Z", "+00:00")
        )

        end_date = datetime.fromisoformat(
            end.replace("Z", "+00:00")
        )

        if start_date >= end_date:
            return "invalid_interval"

        return "valid_interval"

    except (ValueError, TypeError):
        return "invalid_datetime"


def assess_quality(path):
    start_time = time.perf_counter()

    total = 0
    malformed = 0

    providers = Counter()
    categories = defaultdict(Counter)
    numeric_quality = defaultdict(
        lambda: defaultdict(Counter)
    )
    governance = defaultdict(
        lambda: defaultdict(Counter)
    )
    temporal_quality = defaultdict(
        lambda: defaultdict(Counter)
    )
    billing_periods = defaultdict(Counter)
    currencies = defaultdict(Counter)

    print("Iniciando Data Quality Assessment...", flush=True)

    with gzip.open(
        path, "rt", encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.reader(file)
        columns = next(reader)

        idx = {
            name: i
            for i, name in enumerate(columns)
        }

        required = set(NUMERIC_FIELDS + GOVERNANCE_FIELDS)
        required.update({
            "ProviderName",
            "ChargeCategory",
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargePeriodStart",
            "ChargePeriodEnd"
        })

        missing_columns = required - set(columns)

        if missing_columns:
            raise ValueError(
                f"Missing columns: {sorted(missing_columns)}"
            )

        for row in reader:
            total += 1

            if total % 1000000 == 0:
                print(
                    f"Processados: {total:,} registros",
                    flush=True
                )

            if len(row) != len(columns):
                malformed += 1
                continue

            provider = row[idx["ProviderName"]]
            providers[provider] += 1

            category = row[idx["ChargeCategory"]]
            categories[provider][category] += 1

            currency = row[idx["BillingCurrency"]]
            currencies[provider][currency] += 1

            for field in NUMERIC_FIELDS:
                status = classify_value(
                    row[idx[field]], numeric=True
                )

                numeric_quality[provider][field][status] += 1

            for field in GOVERNANCE_FIELDS:
                status = classify_value(row[idx[field]])

                governance[provider][field][status] += 1

            billing_start = row[idx["BillingPeriodStart"]]
            billing_end = row[idx["BillingPeriodEnd"]]

            charge_start = row[idx["ChargePeriodStart"]]
            charge_end = row[idx["ChargePeriodEnd"]]

            billing_status = validate_period(
                billing_start, billing_end
            )

            charge_status = validate_period(
                charge_start, charge_end
            )

            temporal_quality[provider][
                "BillingPeriod"
            ][billing_status] += 1

            temporal_quality[provider][
                "ChargePeriod"
            ][charge_status] += 1

            period = f"{billing_start} -> {billing_end}"
            billing_periods[provider][period] += 1

    return {
        "dataset": path.name,
        "total_records": total,
        "valid_structure_records": total - malformed,
        "malformed_records": malformed,
        "providers": providers,
        "currencies": currencies,
        "charge_categories": categories,
        "numeric_quality": numeric_quality,
        "governance": governance,
        "temporal_quality": temporal_quality,
        "billing_periods": billing_periods,
        "elapsed_seconds": round(
            time.perf_counter() - start_time, 2
        )
    }


def print_report(report):
    print("\n=== FOCUS - DATA QUALITY ASSESSMENT ===")

    print(f"Dataset: {report['dataset']}")
    print(f"Total: {report['total_records']:,}")
    print(f"Malformed: {report['malformed_records']:,}")

    sections = (
        "currencies",
        "charge_categories",
        "numeric_quality",
        "governance",
        "temporal_quality",
        "billing_periods"
    )

    for provider, count in report["providers"].items():
        print(f"\n{'=' * 60}")
        print(f"PROVIDER: {provider!r}")
        print(f"Records: {count:,}")

        for section in sections:
            print(f"\n--- {section.upper()} ---")

            values = report[section][provider]

            for key, value in values.items():
                if isinstance(value, dict):
                    print(f"\n{key}:")

                    for status, qty in value.items():
                        print(f"  {status}: {qty:,}")
                else:
                    print(f"  {key!r}: {value:,}")

    print(
        f"\nElapsed: {report['elapsed_seconds']}s"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Assess quality of compressed FOCUS data."
    )

    parser.add_argument("dataset", type=Path)

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/evidence/data_quality.json")
    )

    args = parser.parse_args()

    report = assess_quality(args.dataset)

    args.output.parent.mkdir(
        parents=True, exist_ok=True
    )

    with args.output.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

    print_report(report)

    print(f"\nJSON evidence saved: {args.output}")


if __name__ == "__main__":
    main()
