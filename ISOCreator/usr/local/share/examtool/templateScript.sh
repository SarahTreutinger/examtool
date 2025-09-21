#!/bin/bash
USERNAME={{USERNAME}}
PASSWORD={{PASSWORD}}

useradd -m -s /bin/bash "$USERNAME"
echo "$USERNAME:$PASSWORD" | chpasswd
useradd -m -s /bin/bash -G sudo "admin"

apt update
apt install -y build-essential gdb ufw 

STUDENT_UID=$(id -u "$USERNAME")

CUSTOM_FOLDER="/root/CustomFiles"
DEST_FOLDER="/home/$USERNAME/CustomFiles"

if [ -d "$CUSTOM_FOLDER" ]; then
  cp -r "$CUSTOM_FOLDER" "$DEST_FOLDER"
  chown -R "$USERNAME:$USERNAME" "$DEST_FOLDER"
else
  echo "[WARNUNG] $CUSTOM_FOLDER existiert nicht. Nichts kopiert."
fi

# == CUSTOM COMMANDS ==

# == CUSTOM COMMANDS ==

cat <<EOF > /etc/systemd/system/student-netlock.service
[Unit]
Description=Block outbound network traffic for student user
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/sbin/iptables  -A OUTPUT -m owner --uid-owner $STUDENT_UID -j DROP
ExecStart=/usr/sbin/ip6tables -A OUTPUT -m owner --uid-owner $STUDENT_UID -j DROP
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF

mkdir -p /etc/systemd/system/multi-user.target.wants
ln -sf ../student-netlock.service \
  /etc/systemd/system/multi-user.target.wants/student-netlock.service

deluser "$USERNAME" sudo 2>/dev/null || true
chmod 750 /bin/su

rm -- "$0"