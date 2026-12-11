
import csv
import time
import tracemalloc
from collections import defaultdict
import duckdb
import pandas as pd

CSV_PATH = "sales_2026201121.csv"
CHUNK_SIZE = 100_000


def method_generator():
    totals = defaultdict(float)

    with open(CSV_PATH, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            amount = row["amount"]

            try:
                amount = float(amount)
            except ValueError:
                amount = float(amount.replace(",", "."))

            key = (row["category"], row["store"])
            totals[key] += amount

    return dict(totals)


def method_pandas_chunks():
    totals = defaultdict(float)

    chunks = pd.read_csv(
        CSV_PATH,
        chunksize=CHUNK_SIZE,
        dtype={"amount": str}
    )

    for chunk in chunks:
        chunk["amount"] = chunk["amount"].str.replace(
            ",", ".", regex=False
        ).astype(float)

        result = chunk.groupby(["category", "store"])["amount"].sum()

        for key, value in result.items():
            totals[key] += float(value)

    return dict(totals)


def method_duckdb():
    query = f"""
    SELECT
        category,
        store,
        SUM(
            CAST(
                REPLACE(CAST(amount AS VARCHAR), ',', '.')
                AS DOUBLE
            )
        ) AS total_amount
    FROM read_csv_auto('{CSV_PATH}')
    GROUP BY category, store
    """

    result = duckdb.sql(query).fetchall()

    totals = {}

    for category, store, amount in result:
        totals[(category, store)] = float(amount)

    return totals


def measure(func):
    tracemalloc.start()

    start = time.perf_counter()
    result = func()
    elapsed = time.perf_counter() - start

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return result, elapsed, peak_mem / (1024 * 1024)


def max_diff(result1, result2):
    keys = set(result1) | set(result2)

    difference = 0

    for key in keys:
        diff = abs(result1.get(key, 0.0) - result2.get(key, 0.0))

        if diff > difference:
            difference = diff

    return difference


def main():
    res_gen, t_gen, m_gen = measure(method_generator)
    res_pd, t_pd, m_pd = measure(method_pandas_chunks)
    res_ddb, t_ddb, m_ddb = measure(method_duckdb)

    print(f"{'Method':<22} | {'Time (s)':>10} | {'Peak RAM (MB)':>14}")
    print("-" * 52)

    print(f"{'Python Generator':<22} | {t_gen:>10.4f} | {m_gen:>14.4f}")
    print(f"{'Pandas (chunk=100k)':<22} | {t_pd:>10.4f} | {m_pd:>14.4f}")
    print(f"{'DuckDB (SQL)':<22} | {t_ddb:>10.4f} | {m_ddb:>14.4f}")

    diff_gp = max_diff(res_gen, res_pd)
    diff_gd = max_diff(res_gen, res_ddb)

    same_2dec = all(
        round(res_gen[key], 2) == round(res_pd[key], 2) == round(res_ddb[key], 2)
        for key in res_gen
    )

    print("\n--- Result Verification ---")
    print(f"Group count: Gen={len(res_gen)}, Pandas={len(res_pd)}, DuckDB={len(res_ddb)}")
    print(f"Max abs diff (Gen vs Pandas): {diff_gp:.10f}")
    print(f"Max abs diff (Gen vs DuckDB): {diff_gd:.10f}")
    print(f"Exact match at 2 decimals:    {same_2dec}")

    print("\n--- Schema Inference: DuckDB vs Pandas ---")

    ddb_schema = duckdb.sql(
        f"DESCRIBE SELECT * FROM '{CSV_PATH}'"
    ).fetchall()

    pd_dtypes = pd.read_csv(CSV_PATH, low_memory=False).dtypes

    for column, ddb_type, *_ in ddb_schema:
        print(
            f"{column:<12} | DuckDB: {ddb_type:<10} | Pandas: {pd_dtypes[column]}"
        )


if __name__ == "__main__":
    main()
