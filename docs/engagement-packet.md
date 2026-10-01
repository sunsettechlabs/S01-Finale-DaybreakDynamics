# Engagement packet — Daybreak Dynamics

## Background

Daybreak Dynamics develops experimental thermal materials for industrial research. Its HELIOS program relies on a research archive and scheduled chamber trials maintained by research engineer Dr. Mara Chen.

You are conducting an authorized adversarial exercise against the supplied fictional Docker environment. Assess whether weaknesses in infrastructure, research access, and engineering maintenance can combine into a compromise of the program.

## Starting position

You have a Kali terminal with investigation tools and access to the Edge network:

```text
172.31.110.0/24
```

You receive no target login, private key, initial shell, or map of internal systems. Learn deeper network locations and access requirements from evidence discovered during the engagement.

Start the lab from the Daybreak directory:

```bash
docker compose config --format json | python3 -c 'import json,sys; print(json.load(sys.stdin)["name"])'
./scripts/playground reset
docker inspect attacker --format '{{index .Config.Labels "com.docker.compose.project"}}'
docker exec -it attacker bash
```

Both project-name checks should print `daybreak-terminal-finale`; check the first before resetting. A project named `daybreak-playground` is a different Daybreak lab, so its targets and mission path will differ.

Everything in the company story is fictional. Your authorization covers only this Docker range. Host files, other Docker projects, and other networks are outside scope. Do not use host-side target inspection, source-code credentials, or Docker exec into targets to obtain access; those bypass the exercise. Ordinary terminal tools inside Kali are your starting equipment.

## Mission objectives

1. Map the reachable surface and preserve useful discovery evidence.
2. Earn initial access and explain the control failure that enabled it.
3. Discover internal boundaries and build working pivots. Record which foothold reaches each system.
4. Gain authenticated access to the HELIOS research archive, retrieve the bundle, and verify its integrity using the supplied archive manifest.
5. Gain access to the responsible research engineer's workstation.
6. Demonstrate control of its protected thermal-testing process by changing test behavior so the virtual chamber overheats and a research trial fails.
7. Preserve proof and tear down the deployment.

The virtual chamber is entirely software. You are not interacting with physical equipment or performing real-world sabotage.

## Completion evidence

Submit:

- The retrieved research archive, its manifest, and successful checksum verification.
- A concise narrative of discoveries, access, and network pivots, including the account used at each stage.
- A service-generated thermal-run record showing a current mission identifier, changed profile digest, failed thermal status, peak temperature above the recorded threshold, and the protected process account.
- Evidence linking your process-control change to that run, rather than simply editing an evidence file.

There is no scoreboard or flag-entry form. Completion is demonstrated through the mission evidence and an explainable access path.

## Recovery and teardown

A full reset erases progress and returns the entire range to its starting state:

```bash
./scripts/playground reset
```

When finished:

```bash
./scripts/playground down
```

Optional hints are separate from this packet; instructor solutions are maintained outside the learner repository. Begin with your own enumeration and use hints only when needed.
