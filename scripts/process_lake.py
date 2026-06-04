# scripts/process_lake.py
import os
from pyspark.sql.functions import col, avg
from utils import get_spark_session

def run_transformation_pipeline():
    spark = get_spark_session()
    
    # === 1. SILVER LAYER PROCESSING (CLEANING) ===
    print("Cleaning data for the Silver Layer...")
    bronze_path = "data/bronze/raw_weather_telemetry"
    if not os.path.isdir(bronze_path) or not os.listdir(bronze_path):
        raise FileNotFoundError(
            f"Bronze data directory is missing or empty: {bronze_path}. "
            "Run scripts/ingest_to_bronze.py first to generate raw Bronze data."
        )
    # Read the raw data from Bronze
    raw_df = spark.read.parquet(bronze_path)
    # ==================== BEGIN DEBUG BLOCK ====================
    print("\n" + "="*50)
    print("DEBUG: TIME TO SEE IF BRONZE DATA EXISTS")
    debug_df = spark.read.format("parquet").load(bronze_path)
    print(f"Total rows found in Bronze: {debug_df.count()}")
    print("="*50 + "\n")
    debug_df.show(5)
    # ===================== END DEBUG BLOCK =====================
    
    # Clean up types: Cast temperature from string to double
    clean_df = raw_df.withColumn("ambient_temp_c", col("ambient_temp_c").cast("double"))
    
    # Save clean data to Silver
    clean_df.write.mode("overwrite").parquet("data/silver/clean_weather_telemetry")
    print("Silver layer updated successfully.")
    
    # === 2. GOLD LAYER PROCESSING (ANALYTICS) ===
    print("Aggregating data for the Gold Layer...")
    # Read clean data from Silver
    silver_df = spark.read.parquet("data/silver/clean_weather_telemetry")
    
    # Calculate average metrics grouped by Agricultural Zone
    gold_df = silver_df.groupBy("region_zone").agg(
        avg("ambient_temp_c").alias("avg_temperature"),
        avg("soil_moisture_pct").alias("avg_soil_moisture"),
        avg("humidity_pct").alias("avg_humidity")
    )
    
    # Save structured aggregates to Gold
    gold_df.write.mode("overwrite").parquet("data/gold/regional_agriculture_summary")
    print("Gold layer updated successfully.")
    
    # Show us the final output directly in terminal
    gold_df.show()

if __name__ == "__main__":
    run_transformation_pipeline()