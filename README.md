# Daybreak Dynamics — Season 1 finale

A standalone fictional Docker range for learners who completed Cyber Bytes Season 1. Begin with Kali, investigate interconnected terminal attack paths, retrieve the research archive, and demonstrate control of a protected simulated thermal-test process.

Read [the engagement packet](docs/engagement-packet.md) before starting. Optional [hints](docs/hints.md) are in a separate document. Instructor solutions and solution tests are kept outside this learner repository.

## Requirements

- Docker Engine with Docker Compose, or Docker Desktop.
- Bash, Python 3, and OpenSSH `ssh-keygen` on the host.
- A Linux or macOS terminal; sufficient disk space for Kali and Debian images.
- Basic Linux, networking, SSH, and Season 1 knowledge.

The initial build downloads packages and may take several minutes and several gigabytes of disk space. Subsequent resets reuse cached images. Targets and Kali have been exercised on ARM64 and on AMD64 under emulation; native Intel/AMD hardware has not yet been verified.

## Deploy once; investigate the whole mission

From this directory:

```bash
docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["name"])'
./scripts/playground reset
docker inspect attacker --format '{{index .Config.Labels "com.docker.compose.project"}}'
docker exec -it attacker bash
```

Both project-name checks must print `daybreak-terminal-finale`. Check the first **before** running reset. If either prints `daybreak-playground`, you are using the older web-based Daybreak lab; its Edge host serves HTTP on port 80 and follows a different mission path.

Kali includes Nmap, rsync, SSH/SFTP, proxychains4, sshpass, netcat, Python, curl, tmux, and common archive/hash tools. A PostgreSQL client and socat are also installed, but neither is required for the mission. Tools have been tested inside the container, including Nmap scans through an earned tunnel. No solution helpers or recovered credentials are installed in Kali.

Reset restores the entire mission to its starting state, replaces educational credentials/keys, clears thermal results, and assigns a fresh run identifier. There are no episode selections or replay scripts.

When finished:

```bash
./scripts/playground down
```

Both commands work when invoked by absolute path from another directory. `down` also works after a failed startup. It removes this project's state and leaves sources and cached images.

## Scope and containment

All company, staff, research, credentials, and equipment are fictional. Work only inside this range or on explicitly authorized systems. Overheating is a software simulation; nothing controls physical equipment.

Kali starts on one internal segment. Deeper systems require earned access and pivots. No service is published to the host; there are no privileged containers, host-data mounts, or Docker socket mounts.

The attacker container is named `attacker`, matching Season 1. Stop any existing Season 1 deployment with its own `./scripts/lab down EPISODE_NUMBER` before starting this lab. Daybreak refuses to delete an unrelated attacker container or overlapping foreign Docker network.

## Diagnostics

From this directory:

```bash
docker compose -p daybreak-terminal-finale ps
docker compose -p daybreak-terminal-finale logs
```

If `rsync` is missing in Kali, check which lab owns the container:

```bash
docker inspect attacker --format '{{index .Config.Labels "com.docker.compose.project"}}'
```

It should print `daybreak-terminal-finale`. The terminal lab uses its own Kali image tag and verifies `rsync` during the container health check. If the container belongs to another lab, stop that lab with its own teardown command and run `./scripts/playground reset` here.

On an address conflict, stop the owning deployment through its normal teardown command before retrying. Do not publish target ports as a troubleshooting shortcut. If a target was changed during investigation, use reset to restore a clean mission.
