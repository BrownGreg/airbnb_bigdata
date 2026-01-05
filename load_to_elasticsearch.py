import argparse
import pathlib
import pandas as pd
from elasticsearch import Elasticsearch, helpers


def row_to_doc(row: dict) -> dict:
    doc = {k: v for k, v in row.items() if pd.notna(v)}
    last_review = doc.get("last_review")
    if isinstance(last_review, pd.Timestamp):
        doc["last_review"] = last_review.isoformat()
    return doc


def generate_actions(df: pd.DataFrame, index: str):
    for row in df.to_dict(orient="records"):
        doc = row_to_doc(row)
        action = {
            "_index": index,
            "_source": doc,
        }
        doc_id = doc.get("id")
        if doc_id is not None:
            action["_id"] = doc_id
        yield action


def main(parquet_path: pathlib.Path, es_url: str, index: str, batch_size: int) -> None:
    if not parquet_path.exists():
        raise FileNotFoundError(f"Missing parquet file: {parquet_path}")

    df = pd.read_parquet(parquet_path)
    es = Elasticsearch(es_url)

    success = 0
    failed = 0
    for ok, result in helpers.streaming_bulk(
        es,
        actions=generate_actions(df, index),
        chunk_size=batch_size,
        raise_on_error=False,
        raise_on_exception=False,
    ):
        if ok:
            success += 1
        else:
            failed += 1
    print(f"Bulk done. success={success}, failed={failed}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send cleaned Airbnb data to Elasticsearch.")
    parser.add_argument(
        "--parquet",
        type=pathlib.Path,
        default=pathlib.Path("airbnb_clean.parquet"),
        help="Cleaned parquet file",
    )
    parser.add_argument(
        "--es-url",
        type=str,
        default="http://localhost:9200",
        help="Elasticsearch URL",
    )
    parser.add_argument(
        "--index",
        type=str,
        default="airbnb-listings",
        help="Target index name",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=2000,
        help="Bulk batch size",
    )
    args = parser.parse_args()

    main(args.parquet, args.es_url, args.index, args.batch_size)
