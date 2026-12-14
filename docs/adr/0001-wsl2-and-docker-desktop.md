# 1. Run the local stack in WSL2 with Docker Desktop

- Status: Accepted
- Date: 2026-12-09

## Context
Every service in this platform is a Linux container, and CI runs on Linux, so developing inside WSL2 with Ubuntu and Docker Desktop's WSL2 backend gives local parity with CI and production without leaving Windows. 
- Both machines run Windows 11 with 32 GB RAM.
- Every tool in the stack ships as Linux images, and CI will run on `ubuntu-latest`.
- What breaks on native Windows: CRLF line endings make shell scripts fail in containers, there's no `make` or bash, and paths and permissions behave differently.

## Decision
- WSL2 with Ubuntu 24.04, and the repo at `~/code` (the Linux file system).
- Docker Desktop with its WSL2 backend and Ubuntu integration.
- A `.wslconfig` cap of 20 GB RAM, 16 of 24 CPUs and 8 GB swap, leaving about 12 GB for Windows.

## Alternatives considered
- Native Windows: rejected for the reasons above, plus files under `/mnt/c` are 5 to 10 times slower for Docker.
- Docker Engine inside Ubuntu (apt): leaner, no extra Docker VM, and closer to real server. Not chosen because Desktop was already installed, its dashboard shows memory per container, and it's free for personal use. If the Docker desktop's overhead hurts once the full stack runs, docker engine inside Ubuntu can be considered.

## Consequences
- Good: the same environment as CI, and both machines set up the same way.
- Costs: Docker Desktop must be started by hand, though `make check` catches it. The repo must never live under `/mnt/c`. The memory cap means running only the profiles a milestone needs. The Windows Insider build can occasionally break WSL. 