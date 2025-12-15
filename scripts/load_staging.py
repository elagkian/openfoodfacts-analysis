import pandas as pd


def load_csv_to_staging(engine, csv_path: str, table: str, rename=None, chunksize=200_000):
    rename = rename or {}
    for chunk in pd.read_csv(csv_path, chunksize=chunksize):
        chunk = chunk.rename(columns=rename)
        # keep everything as string for staging
        chunk = chunk.astype("string")
        chunk.to_sql(table, engine, if_exists="append",
                     index=False, method="multi", chunksize=10_000)
