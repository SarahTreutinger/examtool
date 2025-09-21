#!/bin/bash
USERNAME=student
PASSWORD=secure1234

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
apt install python3 python3-venv python3-pip python3-dev python3-setuptools python3-wheel python-is-python3 -y
wget -qO- https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor > packages.microsoft.gpg
sudo install -D -o root -g root -m 644 packages.microsoft.gpg /etc/apt/keyrings/packages.microsoft.gpg
echo "deb [arch=amd64,arm64,armhf signed-by=/etc/apt/keyrings/packages.microsoft.gpg] https://packages.microsoft.com/repos/code stable main" |sudo tee /etc/apt/sources.list.d/vscode.list > /dev/null
rm -f packages.microsoft.gpg

sudo apt install apt-transport-https -y
sudo apt update -y
sudo apt install code -y # or code-insiders

sed -i 's|Exec=/usr/share/code/code|Exec=/usr/bin/code --no-sandbox|g' /usr/share/applications/code.desktop
sed -i 's|Exec=/usr/bin/code --new-window|Exec=/usr/bin/code --no-sandbox --new-window|g' /usr/share/applications/code.desktop

echo "alias code='code --no-sandbox'" >> /etc/bash.bashrc

EXT_DIR_USER="/home/$USERNAME/.vscode/extensions"
UDD_USER="/home/$USERNAME/.config/Code"
mkdir -p "$EXT_DIR_USER" "$UDD_USER"
chown -R "$USERNAME:$USERNAME" "/home/$USERNAME/.vscode" "/home/$USERNAME/.config"

sudo -u "$USERNAME" HOME="/home/$USERNAME" \
  /usr/bin/code --no-sandbox \
  --user-data-dir="$UDD_USER" \
  --extensions-dir="$EXT_DIR_USER" \
  --install-extension ms-python.python --force

sudo -u "$USERNAME" HOME="/home/$USERNAME" \
  /usr/bin/code --no-sandbox \
  --user-data-dir="$UDD_USER" \
  --extensions-dir="$EXT_DIR_USER" \
  --install-extension ms-python.vscode-pylance --force

chown -R "$USERNAME:$USERNAME" "$EXT_DIR_USER" "$UDD_USER"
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