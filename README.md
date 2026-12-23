# Card Rewards Data Platform

An end-to-end data platform for synthetic credit card transactions and rewards:
PostgreSQL -> Debezium/Kafka -> Spark -> Iceberg -> dbt -> Superset, with the batch path also on AWS.

> Status: M1 (Source and generator) in progress. All data is synthetic; no real credit card numbers are used.

## Run locally
Requires WSL2 (Ubuntu 24.04) or Linux, Docker Desktop (or Docker Engine) with Compose v2+, uv and make.

```bash
cp .env.example .env   # then set the secrets
make up                # starts PostgreSQL and SeaweedFS, waits until healthy
make migrate           # applies any pending database migrations
make seed              # loads customers, cards, merchants and reward rules
make smoke             # checks Postgres and S3 end to end
make                   # lists all commands
```

| Service | Address |
|---|---|
| PostgreSQL | localhost:5432 |
| S3 API (SeaweedFS) | http://localhost:8333 |
| Filer UI (SeaweedFS) | http://localhost:8888 |

Versions and compatibility rules: [docs/versions.md](docs/versions.md). Design decisions: [docs/adr](docs/adr).
