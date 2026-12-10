# 1. Run the local stack in WSL2 with Docker Desktop

- Status: Accepted
- Date: 2026-12-09

## Context
<!-- Both machines are Windows. The stack is Linux-first. CI runs on Ubuntu. What goes wrong on native Windows? -->

## Decision
<!-- WSL2 + Ubuntu 24.04, repo in the Linux file system, Docker Desktop WSL2 backend, .wslconfig limits. -->

## Alternatives considered
<!-- 1. Native Windows: why rejected?
     2. Docker Engine installed inside Ubuntu with apt: leaner and closer to a server. Why not chosen? -->

## Consequences
<!-- Good: ...  Costs: Docker Desktop must be started by hand; licence applies only to companies over 250 employees / $10M; repo must never live under /mnt/c. -->