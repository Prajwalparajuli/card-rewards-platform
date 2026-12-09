# Card Rewards Data Platform

An end-to-end data platform for synthetic credit card transactions and rewards:
PostgreSQL -> Debezium/Kafka -> Spark -> Iceberg -> dbt -> Superset, with the batch path also on AWS.

> Status: M0 (Setup) in progress. All data is synthetic; no real credit card numbers are used.

## Run locally

Requires WSL2 (Ubuntu 24.04), Docker Desktop and uv. Setup stepps are added at the end of M0.
