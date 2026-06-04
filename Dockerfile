# Use a base image with Python and Java (required for Spark)
FROM openjdk:11-jdk-slim

# Set environment variables
ENV SPARK_VERSION=3.3.0 \
    HADOOP_VERSION=3.3.1 \
    PYTHON_VERSION=3.9 \
    PYSPARK_PYTHON=/usr/bin/python3 \
    PYSPARK_DRIVER_PYTHON=/usr/bin/python3

# Install Python and dependencies
RUN apt-get update && apt-get install -y \
    python3.9 \
    python3-pip \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download and install Spark
WORKDIR /opt
RUN wget -q https://archive.apache.org/dist/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop3.tgz \
    && tar -xzf spark-${SPARK_VERSION}-bin-hadoop3.tgz \
    && mv spark-${SPARK_VERSION}-bin-hadoop3 spark \
    && rm spark-${SPARK_VERSION}-bin-hadoop3.tgz

# Set Spark home
ENV SPARK_HOME=/opt/spark \
    PATH=$SPARK_HOME/bin:$PATH

# Copy requirements and install Python dependencies
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy scripts and data
COPY scripts/ ./scripts/
COPY data/ ./data/

# Expose Spark UI port
EXPOSE 4040

# Default command
CMD ["python", "scripts/ingest_to_bronze.py"]
