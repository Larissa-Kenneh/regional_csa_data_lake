# scripts/ingest_to_bronze.py
import random
from datetime import datetime
from utils import get_spark_session

def simulate_raw_csa_data():
    spark = get_spark_session()
    
    # 1. Simulate raw records from different agricultural sectors in Southwest Cameroon
    zones = ["Kumba", "Buea", "Limbe", "Mamfe", "Ndian"]
    raw_data = []
    
    print("Generating simulated climate and soil data...")
    for i in range(1, 101):  # Generate 100 rows of fake sensor outputs
        record = {
            "sensor_id": f"SNSR_{random.randint(100, 999)}",
            "region_zone": random.choice(zones),
            "timestamp": datetime.now().isoformat(),
            "ambient_temp_c": str(random.uniform(18.5, 36.0)),  
            "soil_moisture_pct": random.uniform(10.0, 85.0),
            "humidity_pct": random.uniform(40.0, 95.0)
        }
        raw_data.append(record)
        
    # 2. Convert python list to a Spark Dataframe
    df = spark.createDataFrame(raw_data)
    
    # ⭐ FIX: The print statement must be INSIDE the function where 'df' exists!
    print(f"Rows generated to send to Bronze: {df.count()}")
    
    # 3. Write data to the Bronze directory as a Parquet file
    bronze_path = "data/bronze/raw_weather_telemetry"
    df.write.mode("overwrite").parquet(bronze_path)
    print(f"Success! Raw data safely ingested into Bronze layer: {bronze_path}")

# This is the root execution block
if __name__ == "__main__":
    simulate_raw_csa_data()