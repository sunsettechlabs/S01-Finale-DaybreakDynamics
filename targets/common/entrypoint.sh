#!/bin/bash
set -euo pipefail
mkdir -p /run/sshd /run/daybreak-thermal/requests /srv/rsync/automation-backups
ssh-keygen -A >/dev/null
if [[ "$DAYBREAK_ROLE" == research-db ]]; then
  if [[ ! -f /var/lib/postgresql/data/PG_VERSION ]]; then
    install -d -o postgres -g postgres -m 0700 /var/lib/postgresql/data
    runuser -u postgres -- /usr/lib/postgresql/15/bin/initdb -D /var/lib/postgresql/data --auth-local=peer --auth-host=scram-sha-256 >/dev/null
    cp /etc/daybreak/postgresql.conf /var/lib/postgresql/data/postgresql.conf
    cp /etc/daybreak/pg_hba.conf /var/lib/postgresql/data/pg_hba.conf
    chown postgres:postgres /var/lib/postgresql/data/*.conf
  fi
fi
exec /usr/bin/supervisord -n -c /etc/daybreak/supervisord.conf
