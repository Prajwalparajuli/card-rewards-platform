# Pinned versions

Rule: newest version that every downstream tool supports. Pin the exact version; never `latest`.
Pin each tool when its milestone starts, and record it here.

| Component | Version | Pinned in | Milestone | Why this version |
|---|---|---|---|---|
| Python | 3.12 | .python-version | M0 | Supported by Airflow, dbt, GE and PySpark together |
| PostgreSQL | 18.7 | compose.yaml | M0 | Debezium 3.7 supports PG 14 to 18, not 19 (checked 2026-12-09) |
| SeaweedFS | 4.52 | compose.yaml | M0 | Latest stable (2026-11-02) |
| Flyway | 13.15.0 | compose.yaml | M1 | Latest release; Redgate docs list PostgreSQL 18 as verified (checked 2026-12-21) |

## Compatibility rules to check when pinning later tools
- Debezium (M2): PostgreSQL version supported; Kafka Connect 3.1+; Java 17+.
- Spark + Iceberg (M3): iceberg-spark-runtime must match the Spark minor version and Scala version.
- Trino + Polaris (M3/M4): Trino's Iceberg REST catalog support must match Polaris.
- dbt-trino (M4): must match the dbt-core minor version.
- Airflow (M5): install with the official constraints file for Python 3.12.