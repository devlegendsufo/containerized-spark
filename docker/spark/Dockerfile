FROM eclipse-temurin:21-jdk-jammy

# Install Python and essential utilities
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        python3-venv \
        curl \
        wget \
        procps \
        tini \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/*


# Java configuration
ENV JAVA_HOME=/opt/java/openjdk

# Python configuration
ENV PYSPARK_PYTHON=/usr/bin/python3
ENV PYSPARK_DRIVER_PYTHON=/usr/bin/python3

# Add Java to executable search path
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# Spark version
ARG SPARK_VERSION=4.2.1

# Spark installation directory
ENV SPARK_HOME=/opt/spark

# Add Spark executables to PATH
ENV PATH="${SPARK_HOME}/bin:${SPARK_HOME}/sbin:${PATH}"

# Download and install Apache Spark
RUN mkdir -p /opt && \
    curl -fSL \
      "https://dist.apache.org/repos/dist/release/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop3.tgz" \
      -o /tmp/spark-${SPARK_VERSION}-bin-hadoop3.tgz && \
    curl -fSL \
      "https://dist.apache.org/repos/dist/release/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop3.tgz.sha512" \
      -o /tmp/spark-${SPARK_VERSION}-bin-hadoop3.tgz.sha512 && \
    cd /tmp && \
    sha512sum -c spark-${SPARK_VERSION}-bin-hadoop3.tgz.sha512 && \
    tar -xzf spark-${SPARK_VERSION}-bin-hadoop3.tgz -C /opt && \
    mv /opt/spark-${SPARK_VERSION}-bin-hadoop3 /opt/spark && \
    rm -f /tmp/spark-${SPARK_VERSION}-bin-hadoop3.tgz*
