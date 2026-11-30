#!/bin/bash
# Runs once inside the container build. Everything here becomes part of the OS image.
set -ouex pipefail

OS_NAME="CouchOS"

### 1. Copy our config files (system_files/) into the image root
cp -avf /ctx/system_files/. /
chmod 0755 \
    /usr/bin/couch-os \
    /usr/libexec/couch-os-firstboot-apps \
    /usr/libexec/couch-os-autologin \
    /usr/libexec/couch-os-bigpicture

### 2. Branding: show "CouchOS" in system info while keeping Bazzite's IDs,
###    so Bazzite's own update and setup scripts keep working.
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"${OS_NAME} (Bazzite NVIDIA base)\"/" /usr/lib/os-release

### 3. Extra packages
# --skip-unavailable keeps the build from failing if Fedora renames a package.
#   nvtop -> live GPU load/temperature/VRAM monitor (works with NVIDIA)
dnf5 install -y --skip-unavailable \
    nvtop

### 4. Services
# Installs the apps listed in /usr/share/couch-os/flatpaks on first boot
systemctl enable couch-os-firstboot-apps.service
# Logs the main user in automatically so the box boots straight to Steam
systemctl enable couch-os-autologin.service
