FROM debian:bookworm-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    openssh-server rsync sudo python3 postgresql supervisor socat netcat-openbsd iproute2 \
    iputils-ping procps ca-certificates \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
COPY targets/common/entrypoint.sh /usr/local/bin/daybreak-start
COPY targets/common/provision_lib.py /usr/local/lib/daybreak/provision_lib.py
COPY targets/common/provision-wrapper /usr/local/bin/daybreak-provision
ENV DAYBREAK_ROLE=engineering-relay
COPY targets/engineering-relay/ /etc/daybreak/
COPY targets/engineering-relay/sshd_config /etc/ssh/sshd_config
CMD ["/usr/local/bin/daybreak-start"]
COPY targets/engineering-relay/provision.py /usr/local/lib/daybreak/provision.py
