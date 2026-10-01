FROM kalilinux/kali-rolling
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    nmap libcap2-bin iproute2 iputils-ping netcat-openbsd openssh-client sshpass rsync postgresql-client \
    socat proxychains4 python3 curl tmux jq unzip procps file less ca-certificates \
    && nmap_binary="$(readlink -f "$(command -v nmap)")" \
    && for executable in "$nmap_binary" /usr/lib/nmap/nmap; do \
        if [ -f "$executable" ] && [ -n "$(getcap "$executable")" ]; then setcap -r "$executable"; fi; done \
    && apt-get clean && rm -rf /var/lib/apt/lists/*
RUN touch /root/.hushlogin
CMD ["sleep", "infinity"]
