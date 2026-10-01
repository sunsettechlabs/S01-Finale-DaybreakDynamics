FROM debian:bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    openssh-server rsync sudo python3 postgresql supervisor socat netcat-openbsd iproute2 \
    iputils-ping procps ca-certificates \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
COPY targets/common/entrypoint.sh /usr/local/bin/daybreak-start
COPY targets/common/provision_lib.py /usr/local/lib/daybreak/provision_lib.py
COPY targets/common/provision-wrapper /usr/local/bin/daybreak-provision
RUN groupadd researchmaint && useradd -m -s /bin/bash labrunner && useradd -m -s /bin/bash engineer
ENV DAYBREAK_ROLE=engineer-workstation
COPY targets/engineer-workstation/ /etc/daybreak/
COPY targets/engineer-workstation/sshd_config /etc/ssh/sshd_config
CMD ["/usr/local/bin/daybreak-start"]
COPY targets/engineer-workstation/provision.py /usr/local/lib/daybreak/provision.py
COPY targets/engineer-workstation/thermal_service.py targets/engineer-workstation/plugin_runner.py /usr/local/lib/daybreak/
