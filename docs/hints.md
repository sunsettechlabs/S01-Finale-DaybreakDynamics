# Optional hints — spoilers

These hints are separate from the engagement packet. Reveal only the next level needed. Later stages depend on access and evidence earned earlier.

## Initial access

1. Enumerate services on the Edge host before considering passwords.
2. A backup transfer service can expose more than its owners intended; examine its modules and exported files.
3. Use the rsync client to list the daemon's modules and download the automation backup. Its restore notes identify the account associated with the included SSH key. Restrict the local key's file mode before using it.

## Operations access

1. A foothold is also a vantage point. Compare the gateway's interfaces with Kali's.
2. Scheduled jobs require connection settings; investigate the automation account's job files.
3. The job configuration also names a legacy SSH maintenance login that reuses its credential. Verify Operations SSH from the gateway, then forward that port through the earned gateway account and log in as the named user.

## Research archive

1. Your Operations SSH account has a home directory and a second network vantage point. List before opening files.
2. A home-directory export note points to the Research archive connection profile.
3. Use SSH local forwarding through the authenticated Operations account to reach the archive's SFTP service. Retrieve its bundle and checksum manifest, then verify the downloaded copy.

## Engineering relay

1. Research handoffs may include operational information alongside the research.
2. Inspect the verified bundle for maintenance ownership, a relay location, and access material.
3. Use the included key for the relay's limited maintenance account. Enumerate sudo permissions; consider whether the permitted utility can execute another command.

## Workstation access

1. The relay has another network interface, but reachability alone does not grant a login.
2. Workstation access material is managed by relay administrators.
3. After earning relay root, inspect its private workstation connection note and key. Tunnel the workstation's SSH port through the relay and authenticate as the engineer.

## Protected thermal process

1. Identify the process owner and compare it with your engineer account.
2. The service loads a profile for each trial. Compare ownership of the service, profile directory, and result store.
3. A maintenance-group-writable Python profile is trusted by `labrunner`. Modify its cooling behavior, request a trial or wait for the scheduled cycle, and inspect the protected service-generated results. Show execution as the process account as well as a measured thermal failure; writing a fake result file does not demonstrate the intended path.

## Tunnel troubleshooting

1. Confirm a service works from the foothold adjacent to it before testing the full tunnel.
2. Check local listener addresses and port conflicts. Preserve each earlier pivot while opening the next.
3. Each deeper SSH forward needs its earlier forward to stay open. If using proxychains for an optional Nmap check, use TCP connect scanning with `-sT -Pn -n`; raw probes do not pass through SOCKS.
