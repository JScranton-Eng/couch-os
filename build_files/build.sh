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
    /usr/libexec/couch-os-bigpicture \
    /usr/libexec/couch-os-steam-library \
    /usr/libexec/couch-os-webapp \
    /usr/libexec/couch-os-action \
    /usr/libexec/couch-os-bpm \
    /usr/libexec/couch-os-padshortcut \
    /usr/libexec/couch-os-theme \
    /usr/libexec/couch-os-admin \
    /usr/bin/couch-os-center \
    /usr/bin/couch-os-photoframe \
    /usr/libexec/couch-os-photoframe-idle \
    /usr/libexec/couch-os-gameboost \
    /usr/libexec/couch-os-bios \
    /usr/libexec/couch-os-drivers \
    /usr/libexec/couch-os-erase \
    /usr/libexec/couch-os-health \
    /usr/libexec/couch-os-sound \
    /usr/libexec/couch-os-bt \
    /usr/libexec/couch-os-wake \
    /usr/libexec/couch-os-phonebuttons \
    /usr/libexec/couch-os-tv \
    /usr/libexec/couch-os-frameinfo \
    /usr/libexec/couch-os-padbattery \
    /usr/libexec/couch-os-steamwatch \
    /usr/libexec/couch-os-healthwatch \
    /usr/libexec/couch-os-guestwifi \
    /usr/libexec/couch-os-padlock \
    /usr/lib/systemd/system-sleep/couch-os-wake \
    /usr/lib/systemd/system-sleep/couch-os-tv

### 2. Branding: show "CouchOS" in system info while keeping Bazzite's IDs,
###    so Bazzite's own update and setup scripts keep working.
sed -i "s/^PRETTY_NAME=.*/PRETTY_NAME=\"${OS_NAME} (Bazzite NVIDIA base)\"/" /usr/lib/os-release

### 3. Extra packages
# --skip-unavailable keeps the build from failing if Fedora renames a package.
#   nvtop -> live GPU load/temperature/VRAM monitor (works with NVIDIA)
dnf5 install -y --skip-unavailable \
    nvtop
# Controller shortcut (hold Select + Start) reads gamepads with python-evdev.
# Not optional: fail the build if it's missing rather than ship a dead shortcut.
dnf5 install -y python3-evdev
python3 -c "import evdev"
# CouchOS Control Center (PyQt6) and KDE Connect (phone as remote/keyboard)
dnf5 install -y python3-pyqt6-base kde-connect
# Printer setup page used by the Control Center's Printers tile
dnf5 install -y --skip-unavailable print-manager
# Drive Eraser: exFAT and NTFS formatting
dnf5 install -y --skip-unavailable exfatprogs ntfsprogs
# Health page: drive health (SMART) and hidden-area check
dnf5 install -y --skip-unavailable smartmontools hdparm
# TV power control (Fire TV / Android TV over the network)
dnf5 install -y --skip-unavailable android-tools
# Photo frame calendar: expand repeating events. Fedora doesn't package
# recurring-ical-events, so pinned, checksummed copies go in CouchOS's own folder.
python3 -m pip --version >/dev/null 2>&1 || dnf5 install -y python3-pip
python3 -m pip install --no-cache-dir --no-deps --require-hashes --only-binary=:all: \
    --target /usr/lib/couch-os/python -r /ctx/calendar-requirements.txt
rm -rf /usr/lib/couch-os/python/bin
PYTHONPATH=/usr/lib/couch-os/python python3 -c "import recurring_ical_events, x_wr_timezone, icalendar"
# Bluetooth: controllers reconnect (and re-pair) on their own
python3 /ctx/bluetooth-settings.py /etc/bluetooth/main.conf
# Remote desktop help (Plasma's RDP server)
dnf5 install -y --skip-unavailable krdp
# Guest Wi-Fi QR code on the TV
dnf5 install -y --skip-unavailable python3-qrcode
python3 -c "from PyQt6 import QtWidgets"

### 4. Default web browser: Google Chrome (installed on first boot from Flathub)
# Bazzite already keeps its defaults in /etc/xdg/mimeapps.list; add ours to it.
MIMEAPPS=/etc/xdg/mimeapps.list
if [[ ! -f "$MIMEAPPS" ]]; then
    echo "[Default Applications]" > "$MIMEAPPS"
fi
for mime in x-scheme-handler/http x-scheme-handler/https text/html application/xhtml+xml; do
    sed -i "\|^${mime}=|d" "$MIMEAPPS"
    sed -i "/^\[Default Applications\]/a ${mime}=com.google.Chrome.desktop" "$MIMEAPPS"
done

### 5. Claude Code (Anthropic's AI coding assistant for the terminal)
# Installed from Anthropic's official signed dnf repository (stable channel).
# Updates arrive through the daily CouchOS rebuild.
CLAUDE_KEY=/etc/pki/rpm-gpg/RPM-GPG-KEY-claude-code
CLAUDE_FPR="31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE"
curl -fsSL https://downloads.claude.ai/keys/claude-code.asc -o "$CLAUDE_KEY"
GNUPGHOME="$(mktemp -d)"
export GNUPGHOME
# Refuse to continue unless the key is Anthropic's published release key
if ! gpg --show-keys --with-colons "$CLAUDE_KEY" | grep -q "^fpr:::::::::${CLAUDE_FPR}:"; then
    echo "Claude Code signing key fingerprint mismatch; aborting." >&2
    exit 1
fi
rpm --import "$CLAUDE_KEY"
cat > /etc/yum.repos.d/claude-code.repo <<REPO
[claude-code]
name=Claude Code
baseurl=https://downloads.claude.ai/claude-code/rpm/stable
enabled=1
gpgcheck=1
gpgkey=file://${CLAUDE_KEY}
REPO
dnf5 install -y claude-code
# Leave the repo file in place but disabled: the image rebuild handles updates.
sed -i 's/^enabled=1/enabled=0/' /etc/yum.repos.d/claude-code.repo
rm -rf "$GNUPGHOME"
unset GNUPGHOME
rpm -q claude-code

### 6. Boot splash: CouchOS Plymouth theme
# Script themes need Plymouth's script plugin, plus the label plugin for text
# (status messages, password prompt). Both are separate packages on Fedora.
dnf5 install -y plymouth-plugin-script plymouth-plugin-label
# Bazzite keeps its theme choice in plymouthd.defaults; point it at ours and
# drop any /etc override so ours wins.
sed -i 's/^Theme=.*/Theme=couchos/' /usr/share/plymouth/plymouthd.defaults
grep -q '^Theme=couchos$' /usr/share/plymouth/plymouthd.defaults
if [[ -f /etc/plymouth/plymouthd.conf ]]; then
    sed -i '/^Theme=/d' /etc/plymouth/plymouthd.conf
fi

# The splash lives inside the initramfs, so rebuild it.
# Mirrors Bazzite's own build-initramfs.sh (same dracut options).
QUALIFIED_KERNEL="$(dnf5 repoquery --installed --queryformat='%{evr}.%{arch}' kernel)"
INITRAMFS="/usr/lib/modules/${QUALIFIED_KERNEL}/initramfs.img"
[[ -d "/usr/lib/modules/${QUALIFIED_KERNEL}" ]]
OS_RELEASE=/usr/lib/os-release
TMP_OS_RELEASE="$(mktemp --tmpdir 'os-release-XXXXXXXXXX')"
cp "$OS_RELEASE" "$TMP_OS_RELEASE"
sed -Ei -e '/^((OSTREE_)?(IMAGE_)?VERSION|PRETTY_NAME|BUILD_ID|BOOTLOADER_NAME|IMAGE_ID)=/d' "$OS_RELEASE"
DRACUT_NO_XATTR=1 /usr/bin/dracut \
    --no-hostonly \
    --kver "$QUALIFIED_KERNEL" \
    --reproducible \
    -v \
    --add fido2 \
    -f "$INITRAMFS"
cp "$TMP_OS_RELEASE" "$OS_RELEASE"
rm "$TMP_OS_RELEASE"
chmod 0600 "$INITRAMFS"
# Fail the build (rather than ship a blank boot screen) if the theme or the
# script engine didn't make it into the initramfs.
lsinitrd "$INITRAMFS" > /tmp/initramfs-files.txt
grep -q 'plymouth/themes/couchos/couchos.script' /tmp/initramfs-files.txt
grep -q 'plymouth/script.so' /tmp/initramfs-files.txt
rm /tmp/initramfs-files.txt

### 7. Login screen wallpaper
# Bazzite sets the Plasma Login Manager background in this file; point it at ours.
PLM_DEFAULTS=/usr/lib/plasmalogin/defaults.conf
if [[ -f "$PLM_DEFAULTS" ]]; then
    sed -i -E 's#^(Image|PreviewImage)=.*#\1=file:///usr/share/backgrounds/couchos/couchos-login.png#' "$PLM_DEFAULTS"
    grep -q 'couchos-login.png' "$PLM_DEFAULTS"
else
    echo "WARNING: $PLM_DEFAULTS not found; login screen keeps the default wallpaper" >&2
fi

### 8. Firewall: let KDE Connect find and talk to your phone
# Opens KDE Connect's ports (1714-1764 TCP/UDP) and local discovery (mDNS)
# in the default zone. No effect if the zone already allows them.
if command -v firewall-offline-cmd >/dev/null; then
    ZONE="$(firewall-offline-cmd --get-default-zone)"
    firewall-offline-cmd --zone="$ZONE" --add-service=kdeconnect || echo "kdeconnect already allowed in $ZONE"
    firewall-offline-cmd --zone="$ZONE" --add-service=mdns || echo "mdns already allowed in $ZONE"
    # Game Streaming (Sunshine host for Moonlight). Nothing listens unless streaming is turned on.
    for p in 47984/tcp 47989/tcp 48010/tcp 47998/udp 47999/udp 48000/udp 48002/udp 48010/udp; do
        firewall-offline-cmd --zone="$ZONE" --add-port="$p" >/dev/null || echo "$p already open in $ZONE"
    done
    # Remote desktop (RDP) only from Tailscale addresses, never the open network
    firewall-offline-cmd --zone="$ZONE" --add-rich-rule='rule family="ipv4" source address="100.64.0.0/10" port port="3389" protocol="tcp" accept' \
        || echo "RDP over Tailscale already allowed in $ZONE"
fi

### 9. Services
# Installs the apps listed in /usr/share/couch-os/flatpaks on first boot
systemctl enable couch-os-firstboot-apps.service
# Logs the main user in automatically so the box boots straight to Steam
systemctl enable couch-os-autologin.service
# Reads the BIOS settings at boot so the Control Center can show them (Lenovo only)
systemctl enable couch-os-bios-cache.service
# Blocks updates whose NVIDIA driver can't run this GPU (590+ dropped Maxwell/Pascal)
systemctl enable couch-os-driver-guard.path
# Lets controllers and their receivers wake the PC from sleep
systemctl enable couch-os-wake.service
# TV on at boot/wake and optionally off at shut down (only once set up in Power -> TV)
systemctl enable couch-os-tv-on.service couch-os-tv-off.service
# Daily drive health check (for alerts) and monthly system clean-up
systemctl enable couch-os-drivecheck.timer couch-os-autoclean-system.timer
# Paired controllers: trusted (so they reconnect by themselves) and allowed to wake the PC
systemctl enable couch-os-btfix.service
# Adds the CouchOS app, Couch app and system tiles to the Steam library (per user, at login)
systemctl --global enable couch-os-steam-library.service couch-os-phonebuttons.service couch-os-phonebuttons.path
# Controller shortcut: hold Select + Start to switch Big Picture <-> desktop
systemctl --global enable couch-os-padshortcut.service
# Family photo slideshow when the TV is idle
systemctl --global enable couch-os-photoframe-idle.service couch-os-padbattery.service \
    couch-os-steamwatch.service couch-os-healthwatch.service couch-os-autoclean.timer \
    couch-os-padlock.service
# Remote access (Tailscale ships with Bazzite but is off by default). It stays
# idle until you sign in with "couch-os remote setup" or the Remote Access tile.
systemctl enable tailscaled.service
