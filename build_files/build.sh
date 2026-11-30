#!/bin/bash
# Runs once inside the container build. Everything here becomes part of the OS image.
set -ouex pipefail

OS_NAME="CouchOS"

### 1. Copy our config files (system_files/) into the image root
cp -avf /ctx/system_files/. /
chmod 0755 /usr/libexec/couch-os-firstboot-apps /usr/bin/couch-os

### 2. Branding: show "CouchOS" in system info while keeping Bazzite's IDs,
###    so Bazzite's own update and setup scripts keep working.
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"${OS_NAME} (Bazzite Deck base)\"/" /usr/lib/os-release

### 3. Extra packages
# --skip-unavailable keeps the build from failing if Fedora renames a package.
#   igt-gpu-tools     -> intel_gpu_top, a live GPU load monitor for Intel graphics
#   libva-utils       -> vainfo, confirms hardware video decode works (Moonlight streaming)
#   intel-media-driver-> VA-API driver for 7th-gen Intel (usually already present)
dnf5 install -y --skip-unavailable \
    igt-gpu-tools \
    libva-utils \
    intel-media-driver

### 4. Services
# Installs the apps listed in /usr/share/couch-os/flatpaks on first boot
systemctl enable couch-os-firstboot-apps.service
