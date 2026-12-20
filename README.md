
# Apache Spark 4.2.1 on Docker

A containerised Apache Spark development environment built with Docker and Docker Compose. This project provides a local, distributed Spark Standalone cluster for developing, executing and investigating PySpark workloads.

The objective is to establish a production-inspired data engineering environment where Spark infrastructure, application execution, resource allocation, networking and supporting services can be understood and managed independently.

The environment currently runs **Apache Spark 4.2.1**, Java 21 and Python 3, with a Spark Master, three Worker nodes and a dedicated Spark Client.

---

## Architecture

![Apache Spark standalone cluster architecture](spark_architecture.jpeg)

The environment uses Spark's Standalone cluster manager.

The Spark Client submits applications to the Spark Master. The Master coordinates resource allocation across registered Worker nodes, where Spark Executors are launched to execute application tasks.

The current configuration uses **client deployment mode**. The Driver runs inside the Spark Client container, while Executors execute on the Worker containers.

### Deployed cluster topology

```text
                         Docker Compose
                    Internal Network
                            |
                  +-------------------+
                  |    Spark Client   |
                  |                   |
                  |    PySpark        |
                  |    spark-submit   |
                  |    Driver         |
                  +---------+---------+
                            |
                            | Spark RPC
                            | Port 7077
                            |
                  +---------v---------+
                  |    Spark Master   |
                  |                   |
                  | Resource Manager  |
                  | Cluster Scheduler |
                  +---------+---------+
                            |
             +--------------+--------------+
             |              |              |
       +-----v------+ +-----v------+ +-----v------+
       |  Worker 1  | |  Worker 2  | |  Worker 3  |
       |            | |            | |            |
       | Executor   | | Executor   | | Executor   |
       | Resources  | | Resources  | | Resources  |
       | 2 Cores    | | 2 Cores    | | 2 Cores    |
       | 2 GB       | | 2 GB       | | 2 GB       |
       +------------+ +------------+ +------------+
```

### Cluster resources

| Component | Configuration |
|---|---|
| Spark version | 4.2.1 |
| Java version | 21 |
| Python | Python 3 |
| Cluster manager | Spark Standalone |
| Deployment mode | Client |
| Master nodes | 1 |
| Worker nodes | 3 |
| Cores per Worker | 2 |
| Memory advertised per Worker | 2 GB |
| Total advertised CPU cores | 6 |
| Total advertised Worker memory | 6 GB |

> **Note:** Advertised Spark resources are scheduling capacities, not Docker-enforced container resource limits.

---

## Technology stack

| Technology | Responsibility |
|---|---|
| Apache Spark 4.2.1 | Distributed data processing |
| PySpark | Python API for Spark |
| Java 21 | JVM runtime |
| Python 3 | Application runtime |
| Docker | Containerisation and runtime isolation |
| Docker Compose | Local service orchestration |
| uv | Local Python project and dependency management |
| VS Code | Development environment |
| Git | Source control and version management |

### Why Docker?

Docker provides a consistent runtime for Spark applications and their dependencies.

Instead of installing and configuring Spark independently on the host machine, the project packages the runtime into a reusable Docker image.

The same image can be used by the Master, Worker and Client services, with each container receiving a different startup command according to its responsibility.

Docker also provides isolated networking and service discovery, allowing containers to communicate using their Compose service names.

### Why Docker Compose?

Docker Compose defines the local infrastructure declaratively.

It manages Spark services, startup commands, networking, port mappings, volume mounts and restart policies.

This makes it possible to recreate the cluster without manually provisioning individual containers.

---

## Project structure

```text
docker-spark/
│
├── applications/
│   └── batch/
│       └── spark_smoke_test.py
│
├── docker/
│   └── spark/
│       └── Dockerfile
│
├── docker-compose.yml
│
├── spark_architecture.jpeg
│
├── README.md
│
└── .gitignore
```

### Directory responsibilities

| Directory / File | Purpose |
|---|---|
| `applications/` | PySpark application source code |
| `applications/batch/` | Batch processing workloads |
| `docker/spark/` | Spark Docker image definition |
| `Dockerfile` | Defines the Java, Python and Spark runtime |
| `docker-compose.yml` | Defines the Spark cluster infrastructure |
| `spark_architecture.jpeg` | Cluster architecture reference |
| `README.md` | Project documentation |

---

## Docker image

The project uses a custom Spark image based on the official Apache Spark Docker image.

The image is extended to provide a Python runtime compatible with PySpark applications.

The resulting image is tagged:

```text
spark-base:4.2.1
```

The image is shared by all Spark services, ensuring consistent Spark and JVM versions throughout the cluster.

### Image verification

The following commands were used to verify the runtime:

```bash
docker run --rm spark-base:4.2.1 java -version

docker run --rm spark-base:4.2.1 python3 --version

docker run --rm spark-base:4.2.1 which java

docker run --rm spark-base:4.2.1 which python3
```

The environment variables used by PySpark include:

```text
JAVA_HOME
PYSPARK_PYTHON
PYSPARK_DRIVER_PYTHON
```

---

## Docker Compose deployment

The Spark cluster is orchestrated using Docker Compose.

Five containers currently form the deployment:

| Service | Responsibility |
|---|---|
| `spark-master` | Coordinates the cluster and manages Worker registration |
| `spark-worker-1` | Provides distributed compute resources |
| `spark-worker-2` | Provides distributed compute resources |
| `spark-worker-3` | Provides distributed compute resources |
| `spark-client` | Submits applications and hosts the Driver in client mode |

### Network communication

Docker Compose creates an internal network for service-to-service communication.

Services communicate using their DNS-resolvable service names rather than hardcoded container IP addresses.

Important ports:

| Port | Service | Purpose |
|---|---|---|
| 7077 | Spark Master | Spark cluster communication |
| 8080 | Spark Master | Master Web UI |
| 6066 | Spark Master | REST submission interface |
| 4040 | Spark Client | Spark Application Web UI |
| 7078 | Spark Client | Driver RPC communication |
| 7079 | Spark Client | Driver Block Manager communication |

The Driver communication ports are configured explicitly to make connectivity predictable in client deployment mode.

---

## Development workflow

The development workflow separates local Python development from application execution.

`uv` manages the local Python project and dependencies in VS Code, while the Spark runtime and application execution are provided by Docker.

Application dependencies required at runtime must also be available inside the container.

### 1. Build the Spark image

```bash
docker build \
  -t spark-base:4.2.1 \
  -f docker/spark/Dockerfile .
```

### 2. Start the Spark cluster

```bash
docker compose up -d
```

### 3. Inspect running services

```bash
docker compose ps
```

### 4. Inspect Spark Master logs

```bash
docker compose logs spark-master
```

### 5. Inspect Worker registration

```bash
docker compose logs spark-worker-1
docker compose logs spark-worker-2
docker compose logs spark-worker-3
```

### 6. Access the Spark Client

```bash
docker compose exec spark-client bash
```

### 7. Submit a PySpark application

Applications can be submitted using Spark's `spark-submit` utility.

Example:

```bash
docker compose exec spark-client \
  spark-submit \
  --master spark://spark-master:7077 \
  --deploy-mode client \
  --executor-cores 1 \
  --executor-memory 1g \
  --total-executor-cores 6 \
  --conf spark.driver.host=spark-client \
  --conf spark.driver.bindAddress=0.0.0.0 \
  --conf spark.driver.port=7078 \
  --conf spark.blockManager.port=7079 \
  --conf spark.ui.port=4040 \
  /opt/applications/batch/spark_smoke_test.py
```

The application is submitted to the Master, which allocates executor resources across the available Workers.

---

## Monitoring and observability

Spark provides two separate Web UIs for monitoring the infrastructure and application execution.

### Spark Master Web UI

**URL:** `http://localhost:8080`

The Master UI provides cluster-level visibility, including:

- Registered Worker nodes.
- Worker availability and status.
- Available CPU cores.
- Advertised memory resources.
- Running applications.
- Completed applications.
- Executor resource allocation.

### Spark Application Web UI

**URL:** `http://localhost:4040`

The Application UI provides execution-level visibility, including:

- Jobs and their execution status.
- Stages and stage dependencies.
- Tasks and task distribution.
- Executor activity.
- Storage and cached datasets.
- SQL execution plans and query metrics.

The Application UI is hosted by the Driver and is available while the application is running. A Spark History Server with event logging will be introduced to support historical inspection of completed applications.

---

## Verified functionality

The following capabilities have been successfully implemented and tested:

- [x] Custom Docker image built for Spark 4.2.1.
- [x] Java 21 runtime configured.
- [x] Python runtime configured for PySpark.
- [x] Docker Compose infrastructure deployed.
- [x] Spark Master successfully started.
- [x] Three Spark Workers registered with the Master.
- [x] Docker internal DNS and service communication verified.
- [x] Dedicated Spark Client deployed.
- [x] PySpark application submitted through `spark-submit`.
- [x] Six executor cores successfully allocated.
- [x] Distributed processing of a 10-million-record dataset.
- [x] Spark Master and Application Web UIs verified.

The initial deployment milestone is complete: the environment can successfully execute distributed PySpark workloads across multiple Docker containers.

---

## Planned integrations and enhancements

The project will progressively evolve into a more complete data engineering environment.

### 1. Storage and data infrastructure

#### Amazon S3 / S3-compatible storage

Object storage will provide a data lake foundation for Spark applications.

Planned capabilities:

- Reading and writing Parquet datasets.
- S3-compatible object storage for local development.
- Integration with Amazon S3.
- Data lake organisation and partitioning.
- Delta Lake integration.

MinIO is a candidate for the local S3-compatible implementation.

#### PostgreSQL

PostgreSQL will provide relational storage for supporting application metadata and infrastructure services.

Potential use cases include:

- Application metadata.
- Pipeline execution metadata.
- Data engineering control tables.
- Orchestration metadata.

Spark event logs will be stored separately using persistent filesystem or object storage, rather than treating PostgreSQL as Spark's native event-log backend.

### 2. Spark infrastructure improvements

- Docker CPU and memory limits.
- Persistent Docker volumes.
- Centralised Spark configuration.
- Spark History Server.
- Event logging and historical application monitoring.
- Health checks and service dependency management.
- Container security and non-root execution.
- Worker failure and recovery testing.

### 3. Distributed data processing

- Spark SQL and DataFrame API.
- Advanced partitioning and repartitioning.
- Shuffle optimisation.
- Join strategies and performance tuning.
- Parquet and Delta Lake processing.
- Batch ingestion pipelines.
- Structured Streaming.
- Checkpointing and fault-tolerance experiments.

### 4. Orchestration and platform engineering

- Apache Airflow integration.
- Containerised pipeline execution.
- Infrastructure configuration and automation.
- CI/CD for Spark applications.
- Metrics collection and monitoring.
- Prometheus and Grafana integration.

---

## Project objectives

The long-term objective is to build a local, distributed data engineering platform that demonstrates the core components of a modern data lakehouse environment.

The project will provide practical experience in:

1. Containerising distributed data processing systems.
2. Managing compute resources across multiple nodes.
3. Building and executing PySpark applications.
4. Understanding Spark's execution engine.
5. Integrating object storage and relational databases.
6. Developing batch and streaming data pipelines.
7. Implementing infrastructure observability and automation.
8. Applying production-oriented engineering practices to local development.

The environment is intended for development, experimentation and learning. It is not currently a production deployment.

---

## Current project milestone

**Apache Spark 4.2.1 Standalone cluster successfully deployed using Docker Compose, with three registered Worker nodes and verified distributed PySpark execution.**
