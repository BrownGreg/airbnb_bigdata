import argparse
import pathlib
import pandas as pd

OPTIONAL_COLUMNS = ["description"]

REQUIRED_COLUMNS = [
    "id",
    "name",
    "host_id",
    "host_name",
    "neighbourhood_group",
    "neighbourhood",
    "latitude",
    "longitude",
    "room_type",
    "price",
    "minimum_nights",
    "number_of_reviews",
    "last_review",
    "reviews_per_month",
    "calculated_host_listings_count",
    "availability_365",
]

SELECTED_COLUMNS = REQUIRED_COLUMNS + OPTIONAL_COLUMNS


def clean_price(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(r"[^0-9,.-]", "", regex=True)
    cleaned = cleaned.str.replace(",", "", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


def to_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def build_location(lat: pd.Series, lon: pd.Series) -> pd.Series:
    lat_num = pd.to_numeric(lat, errors="coerce")
    lon_num = pd.to_numeric(lon, errors="coerce")
    has_both = lat_num.notna() & lon_num.notna()
    formatted = pd.Series([None] * len(lat_num))
    formatted.loc[has_both] = (
        lat_num.round(6).astype(str) + "," + lon_num.round(6).astype(str)
    )
    return formatted


def load_city(path: pathlib.Path, city: str) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")

    df = pd.read_csv(path, low_memory=False)
    df.columns = df.columns.str.strip()
    missing_required = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_required:
        raise ValueError(f"Columns missing in {path.name}: {missing_required}")

    for col in OPTIONAL_COLUMNS:
        if col not in df.columns:
            df[col] = None

    df = df[SELECTED_COLUMNS].copy()
    df["target_city"] = city

    df["price"] = clean_price(df["price"])
    df["latitude"] = to_numeric(df["latitude"])
    df["longitude"] = to_numeric(df["longitude"])
    df["location"] = build_location(df["latitude"], df["longitude"])

    df["minimum_nights"] = to_numeric(df["minimum_nights"])
    df["number_of_reviews"] = to_numeric(df["number_of_reviews"])
    df["reviews_per_month"] = to_numeric(df["reviews_per_month"])
    df["calculated_host_listings_count"] = to_numeric(
        df["calculated_host_listings_count"]
    )
    df["availability_365"] = to_numeric(df["availability_365"])

    df["last_review"] = pd.to_datetime(df["last_review"], errors="coerce")

    return df


def main(paris_path: pathlib.Path, lyon_path: pathlib.Path, output_path: pathlib.Path) -> None:
    paris_df = load_city(paris_path, "paris")
    lyon_df = load_city(lyon_path, "lyon")

    combined = pd.concat([paris_df, lyon_df], ignore_index=True)
    combined.to_parquet(output_path, index=False)
    print(f"Wrote cleaned data to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean Airbnb CSV data and export to Parquet.")
    parser.add_argument(
        "--paris",
        type=pathlib.Path,
        default=pathlib.Path("data/listings_paris.csv"),
        help="Path to Paris CSV",
    )
    parser.add_argument(
        "--lyon",
        type=pathlib.Path,
        default=pathlib.Path("data/listings_lyon.csv"),
        help="Path to Lyon CSV",
    )
    parser.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path("airbnb_clean.parquet"),
        help="Output parquet path",
    )
    args = parser.parse_args()

    main(args.paris, args.lyon, args.out)
