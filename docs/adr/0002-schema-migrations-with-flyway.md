# 2. Manage the databse schema with Flyway migrations

- Status: Accepted
- Date: 2026-12-14

## Context
- The Postgres source schema will change across milestones where M2 tests a breaking change on purpose.
- Two dev machines and CI must build the identical schema with no manual steps.
- Debezium reads these tables, so schema changes must be tracked and repeatable. 

## Decision
- Use Flyway Community with versioned plain-SQL migrations in `db/migrations/`.
- Run it as a one-time Docker container under the `tools` Compose profile, through `make migrate`.
- Pin the image tag in `docs/versions.md`.
- Never edit an applied migration; fix forward with a new version.

## Alternatives considered
- `dbmate`: Would work; rejected because Flyway is more widely used, which matters for a portfolio project.
- `Alembic`: rejected for the reason it is built around SQLAlchemy, an ORM we don't otherwise need, and migrations are written in Python, not plain SQL.
- `Hand-run SQL scripts`: though this might be the simplest approach, doing so retains no history, no order, and no protection against edits. 

## Consequences
- Good: Repeatable, reruns are safe, history lives inside the database, and plain SQL is easy to review.
- Bad: No free undo, so rollbacks are written by hand as new migrations and the Java image adds a larger first download(slow on weak Wi-Fi). Flyway's `flyway_schema_history` table lives in the database. Debezium must exclude it from capture. 