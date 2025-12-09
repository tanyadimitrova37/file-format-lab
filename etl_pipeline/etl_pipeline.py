from idlelib.pyparse import trans

import pandera.errors

from config.settings import BUCKET_NAME, FOLDER_PREFIX, FULL_CSV_PATH, FULL_JSON_PATH, FULL_PARQUET_PATH
from extract.extract_data import extract_csv, extract_json, extract_parquet, extract_db_data
from load.load_to_postgres import load_to_postgres
from transform.transform import transform_data
from validations.pandera_validation import validate_sales_data
from config.settings import USER, PASSWORD, HOST, PORT, DATABASE

if __name__ == '__main__':
    sales_df_csv = extract_csv(bucket = BUCKET_NAME, full_path = FOLDER_PREFIX + FULL_CSV_PATH)
    sales_df_parquet = extract_parquet(bucket = BUCKET_NAME, full_path = FOLDER_PREFIX + FULL_PARQUET_PATH)

    transform_csv_df = transform_data(sales_df_csv)
    transform_parquet_df = transform_data(sales_df_parquet)

    try:
        valid_df_csv = validate_sales_data(sales_df_csv)
        print("DataFrame(CSV) is valid")
    except pandera.errors.SchemaError as e:
        raise ValueError(f"DataFrame validation failed: {e}")

    try:
        valid_df_parquet = validate_sales_data(sales_df_parquet)
        print("DataFrame(parquet) is valid")
    except pandera.errors.SchemaError as e:
        raise ValueError(f"DataFrame validation failed: {e}")

    load_to_postgres(valid_df_csv, "validate_csv_data", f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}")
    load_to_postgres(valid_df_parquet, "validate_parquet_data", f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DATABASE}")


