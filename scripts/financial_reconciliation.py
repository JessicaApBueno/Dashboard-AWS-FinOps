import argparse
import csv
import gzip
import json
import time

from pathlib import Path
from decimal import Decimal, InvalidOperation, getcontext
from collections import defaultdict


getcontext().prec = 60

COST_FIELDS = (
    "BilledCost",
    "EffectiveCost",
    "ListCost",
    "ContractedCost"
)

NULL_TOKENS = {"", "null", "none", "nan", "n/a"}

CATEGORY_MAP = {
    "usage": "Usage",
    "credit": "Credit",
    "purchase": "Purchase",
    "tax": "Tax",
    "adjustment": "Adjustment"
}


def parse_decimal(value):
    value = value.strip()

    if value.lower() in NULL_TOKENS:
        return None, "missing"

    try:
        number = Decimal(value)

        if not number.is_finite():
            return None, "invalid"

        return number, "valid"

    except InvalidOperation:
        return None, "invalid"


def new_metric():
    return {
        "sum": Decimal("0"),
        "valid": 0,
        "missing": 0,
        "invalid": 0
    }


def new_group():
    return {
        "records": 0,
        "costs": {
            field: new_metric()
            for field in COST_FIELDS
        },
        "differences": {
            "ListCost_minus_EffectiveCost": new_metric(),
            "BilledCost_minus_EffectiveCost": new_metric()
        }
    }


def update_metric(metric, value, status):
    metric[status] += 1

    if status == "valid":
        metric["sum"] += value


def calculate_difference(values, left, right):
    a, status_a = values[left]
    b, status_b = values[right]

    if "invalid" in (status_a, status_b):
        return None, "invalid"

    if "missing" in (status_a, status_b):
        return None, "missing"

    return a - b, "valid"


def update_group(group, values, differences):
    group["records"] += 1

    for field, (value, status) in values.items():
        update_metric(
            group["costs"][field],
            value,
            status
        )

    for field, (value, status) in differences.items():
        update_metric(
            group["differences"][field],
            value,
            status
        )


def finalize_metric(metric):
    complete = (
        metric["missing"] == 0
        and metric["invalid"] == 0
    )

    return {
        "sum_valid": (
            str(metric["sum"])
            if metric["valid"] > 0
            else None
        ),
        "valid": metric["valid"],
        "missing": metric["missing"],
        "invalid": metric["invalid"],
        "complete": complete
    }


def serialize_groups(groups, dimensions):
    output = []

    for key, group in sorted(groups.items()):
        item = dict(zip(dimensions, key))

        item["records"] = group["records"]

        for section in ("costs", "differences"):
            item[section] = {
                field: finalize_metric(metric)
                for field, metric in group[section].items()
            }

        output.append(item)

    return output


def reconcile(path):
    started = time.perf_counter()

    total = 0
    malformed = 0

    by_period = defaultdict(new_group)
    by_category = defaultdict(new_group)
    by_tags = defaultdict(new_group)

    print(
        "Iniciando Financial Reconciliation...",
        flush=True
    )

    with gzip.open(
        path, "rt", encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.reader(file)
        columns = next(reader)

        idx = {
            name: i
            for i, name in enumerate(columns)
        }

        required = set(COST_FIELDS) | {
            "ProviderName",
            "BillingCurrency",
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargeCategory",
            "Tags"
        }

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

            currency = row[idx["BillingCurrency"]].strip()

            if currency.lower() in NULL_TOKENS:
                currency = "UNKNOWN_CURRENCY"

            start = row[idx["BillingPeriodStart"]]
            end = row[idx["BillingPeriodEnd"]]

            raw_category = row[idx["ChargeCategory"]]

            category = CATEGORY_MAP.get(
                raw_category.strip().lower(),
                raw_category
            )

            tags = row[idx["Tags"]].strip()

            if tags.lower() in NULL_TOKENS:
                tag_status = "missing"
            elif tags in ("{}", "[]"):
                tag_status = "empty_collection"
            else:
                tag_status = "text_present"

            values = {
                field: parse_decimal(row[idx[field]])
                for field in COST_FIELDS
            }

            differences = {
                "ListCost_minus_EffectiveCost":
                    calculate_difference(
                        values, "ListCost", "EffectiveCost"
                    ),

                "BilledCost_minus_EffectiveCost":
                    calculate_difference(
                        values, "BilledCost", "EffectiveCost"
                    )
            }

            key = (provider, currency, start, end)

            update_group(
                by_period[key],
                values,
                differences
            )

            update_group(
                by_category[key + (category,)],
                values,
                differences
            )

            update_group(
                by_tags[key + (tag_status,)],
                values,
                differences
            )

    dimensions = (
        "provider",
        "currency",
        "billing_period_start",
        "billing_period_end"
    )

    return {
        "dataset": path.name,
        "total_records": total,
        "malformed_records": malformed,
        "by_period": serialize_groups(
            by_period, dimensions
        ),
        "by_category": serialize_groups(
            by_category, dimensions + ("category",)
        ),
        "by_tags": serialize_groups(
            by_tags, dimensions + ("tag_status",)
        ),
        "elapsed_seconds": round(
            time.perf_counter() - started, 2
        )
    }


def print_metrics(metrics):
    for field, metric in metrics.items():
        value = metric["sum_valid"]

        display = (
            f"{Decimal(value):,.2f}"
            if value is not None
            else "N/A"
        )

        status = (
            "COMPLETE"
            if metric["complete"]
            else "INCOMPLETE"
        )

        print(f"  {field}: {display} [{status}]")

        if not metric["complete"]:
            print(
                f"    Missing: {metric['missing']:,}"
                f" | Invalid: {metric['invalid']:,}"
            )


def print_report(report):
    print("\n=== FOCUS - FINANCIAL RECONCILIATION ===")

    print(f"Dataset: {report['dataset']}")
    print(f"Records: {report['total_records']:,}")
    print(f"Malformed: {report['malformed_records']:,}")

    for section in (
        "by_period",
        "by_category",
        "by_tags"
    ):
        print(f"\n{'=' * 65}")
        print(section.upper())

        for item in report[section]:
            print(f"\nProvider: {item['provider']}")
            print(f"Currency: {item['currency']}")

            print(
                f"Period: {item['billing_period_start']}"
                f" -> {item['billing_period_end']}"
            )

            if "category" in item:
                print(f"Category: {item['category']}")

            if "tag_status" in item:
                print(f"Tag status: {item['tag_status']}")

            print(f"Records: {item['records']:,}")

            print_metrics(item["costs"])

            if section == "by_period":
                print_metrics(item["differences"])

    print(f"\nElapsed: {report['elapsed_seconds']}s")


def main():
    parser = argparse.ArgumentParser(
        description="FOCUS financial reconciliation"
    )

    parser.add_argument("dataset", type=Path)

    parser.add_argument(
        "--output",
        type=Path,
        default=Path(
            "docs/evidence/financial_reconciliation.json"
        )
    )

    args = parser.parse_args()

    report = reconcile(args.dataset)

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
