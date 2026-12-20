FROM apache/spark:latest

USER root

# Install Python 3 and pip if not already present, plus any packages you need
RUN apt-get update && \
    apt-get install -y --no-install-recommends python3 python3-pip && \
    ln -sf /usr/bin/python3 /usr/bin/python && \
    rm -rf /var/lib/apt/lists/*

# Tell Spark/PySpark which Python interpreter to use on driver and workers
ENV PYSPARK_PYTHON=python3
ENV PYSPARK_DRIVER_PYTHON=python3

# Switch back to the non-root spark user included in the official image
USER spark
WORKDIR /opt/spark/work-dir