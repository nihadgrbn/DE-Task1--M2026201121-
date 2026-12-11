import os
import time
import pandas as pd
import pyarrow.parquet as pq

CSV_PATH = "sales_2026201121.csv"
RUNS = 3

FILES = {
    "CSV": "sales_2026201121_clean.csv",
    "JSON Lines": "sales_2026201121.jsonl",
    "Parquet (snappy)": "sales_2026201121_snappy.parquet",
    "Parquet (zstd)": "sales_2026201121_zstd.parquet",
}


def avg_time(func, runs=RUNS):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        func()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times)


def file_size_mb(path):
    return os.path.getsize(path) / (1024 * 1024)


def main():
    print("Reading and cleaning CSV...")
    df = pd.read_csv(CSV_PATH, dtype={"amount": str})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype(float)

    results = []

    p = FILES["CSV"]
    t_write = avg_time(lambda: df.to_csv(p, index=False))
    t_full = avg_time(lambda: pd.read_csv(p))
    t_col = avg_time(lambda: pd.read_csv(p, usecols=["amount"]))
    results.append(("CSV", file_size_mb(p), t_write, t_full, t_col))

    p = FILES["JSON Lines"]
    t_write = avg_time(lambda: df.to_json(p, orient="records", lines=True, force_ascii=False))
    t_full = avg_time(lambda: pd.read_json(p, lines=True))
    t_col = avg_time(lambda: pd.read_json(p, lines=True)[["amount"]])
    results.append(("JSON Lines", file_size_mb(p), t_write, t_full, t_col))

    p = FILES["Parquet (snappy)"]
    t_write = avg_time(lambda: df.to_parquet(p, engine="pyarrow", compression="snappy", index=False))
    t_full = avg_time(lambda: pd.read_parquet(p, engine="pyarrow"))
    t_col = avg_time(lambda: pd.read_parquet(p, engine="pyarrow", columns=["amount"]))
    results.append(("Parquet (snappy)", file_size_mb(p), t_write, t_full, t_col))

    p = FILES["Parquet (zstd)"]
    t_write = avg_time(lambda: df.to_parquet(p, engine="pyarrow", compression="zstd", index=False))
    t_full = avg_time(lambda: pd.read_parquet(p, engine="pyarrow"))
    t_col = avg_time(lambda: pd.read_parquet(p, engine="pyarrow", columns=["amount"]))
    results.append(("Parquet (zstd)", file_size_mb(p), t_write, t_full, t_col))

    print(f"\nEach measurement is the average of {RUNS} runs:\n")
    print(f"{'Format':<18} | {'Size (MB)':>10} | {'Write (s)':>10} | {'Full read (s)':>12} | {'amount (s)':>11}")
    print("-" * 72)
    for name, size, tw, tf, tc in results:
        print(f"{name:<18} | {size:>10.2f} | {tw:>10.4f} | {tf:>12.4f} | {tc:>11.4f}")

    pf = pq.ParquetFile(FILES["Parquet (zstd)"])
    meta = pf.metadata
    amt_col = meta.row_group(0).column(3)
    print("\n--- Parquet (zstd) Metadata ---")
    print(f"Row count: {meta.num_rows:,}")
    print(f"Row group count: {meta.num_row_groups}")
    print(f"Compression (amount): {amt_col.compression}")
    print(f"amount min / max (RG 0): {amt_col.statistics.min} / {amt_col.statistics.max}")


if __name__ == "__main__":
    main()