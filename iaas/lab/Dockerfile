FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        openssh-server sudo curl ca-certificates iproute2 iptables \
        ufw fail2ban unattended-upgrades rsync tar gzip \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /var/run/sshd /data /home/iaas/.ssh \
    && useradd -m -s /bin/bash iaas \
    && echo "iaas ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/iaas \
    && chmod 440 /etc/sudoers.d/iaas \
    && ssh-keygen -A

COPY sshd_config /etc/ssh/sshd_config
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh && chown -R iaas:iaas /home/iaas /data

EXPOSE 22
VOLUME ["/data"]
ENTRYPOINT ["/entrypoint.sh"]
