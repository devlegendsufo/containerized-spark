# Apache Spark with Docker

A local development environment for running PySpark applications in Docker, orchestrated with Docker Compose. The target is Apache Spark 4.2, with PostgreSQL and Amazon S3 integrations planned.

## Architecture

![Apache Spark standalone cluster architecture](spark_architecture.jpeg)

The diagram shows a Spark standalone cluster: a client-side driver creates a `SparkContext` and communicates with the master, which coordinates work across worker executors. Executors run tasks in parallel.

## Development setup

- **Docker** provides the Spark and Python runtime used to execute application code.
- **Docker Compose** is intended to orchestrate the local Spark services.
- **uv** is used locally in VS Code to manage the Python project and dependencies; Python application code is intended to run inside the Docker container.

### Current status

- `Dockerfile` extends the official `apache/spark` image and configures Python for PySpark.
- `compose.yaml` is currently empty, so there is not yet a Compose stack to start.
- The Dockerfile currently uses the floating `apache/spark:latest` tag. Pin it to a Spark 4.2 image tag when that version is selected and available to keep the runtime reproducible.
- PostgreSQL and S3 are planned and are not configured yet.

## Planned integrations

- **PostgreSQL:** intended for Spark-related logs or metadata. The storage format and integration are still to be decided.
- **Amazon S3:** intended as object storage for Spark data.

## Project files

| File | Purpose |
| --- | --- |
| `Dockerfile` | Builds the Spark image with Python configured for PySpark. |
| `compose.yaml` | Intended to define and run the local services; configuration is pending. |
| `spark_architecture.jpeg` | Spark standalone cluster architecture diagram. |

## Next steps

1. Pin the Spark image to the intended Spark 4.2 release.
2. Define the Spark services and networking in `compose.yaml`.
3. Configure the local VS Code/uv workflow to submit Python applications to the container.
4. Add PostgreSQL and S3 configuration when their roles and credentials are defined.

> Do not put database passwords, AWS credentials, or other secrets in this README or commit them to the repository. Use local environment variables or an appropriate secrets manager when integrations are added.