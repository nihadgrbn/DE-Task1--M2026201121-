import csv
import time
import tracemalloc
from collections import defaultdict

CSV_PATH = "sales_2026201121.csv"


def read_rows(filepath):
    with open(filepath, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            yield row


def run_aggregation(filepath):
    totals = defaultdict(float)
    total_rows = 0
    bad_rows = 0
    bad_samples = []
    bad_amount_sum = 0.0
    grand_total = 0.0

    for row in read_rows(filepath):
        total_rows += 1
        raw_amount = row["amount"]

        try:
            amount = float(raw_amount)
        except ValueError:
            bad_rows += 1
            if len(bad_samples) < 5:
                bad_samples.append(raw_amount)
            amount = float(raw_amount.replace(",", "."))
            bad_amount_sum += amount

        key = (row["category"], row["store"])
        totals[key] += amount
        grand_total += amount

    return totals, total_rows, bad_rows, bad_samples, bad_amount_sum, grand_total


if __name__ == "__main__":
    tracemalloc.start()
    t0 = time.perf_counter()

    totals, total_rows, bad_rows, bad_samples, bad_amount_sum, grand_total = (
        run_aggregation(CSV_PATH)
    )

    elapsed = time.perf_counter() - t0
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"File: {CSV_PATH}")
    print(f"Total rows: {total_rows:,}")
    print(f"Bad rows: {bad_rows:,} ({bad_rows / total_rows * 100:.4f}%)")
    print(f"Bad samples: {bad_samples}")
    print(f"Bad row amounts: {bad_amount_sum:,.2f}")
    print(f"Total amount: {grand_total:,.2f}")
    print(f"Bad rows' impact: {bad_amount_sum / grand_total * 100:.4f}%")
    print(f"Duration: {elapsed:.4f} sec")
    print(f"Peak RAM (tracemalloc): {peak_mem / 1024:.2f} KB ({peak_mem / (1024 * 1024):.4f} MB)")
    print("\n--- Category or Store ---")
    for (cat, store), total in sorted(totals.items()):
        print(f"{cat:12s} | {store:16s} | {total:12,.2f}")