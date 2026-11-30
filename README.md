# CouchOS

A Steam Machine style gaming OS for a Lenovo ThinkCentre M710q (or any small Intel/AMD PC).

It boots straight into Steam's console interface (Game Mode), just like SteamOS on the Steam Deck and Steam Machine. Desktop Mode (KDE Plasma) is one menu click away, and updates are atomic with automatic rollback. It's built on [Bazzite](https://bazzite.gg) (Deck edition), the open-source SteamOS clone. Your own changes sit on top, and GitHub rebuilds the image every day.

```
SteamOS (Valve)                 CouchOS (yours)
-----------------------         ------------------------------------
Arch Linux base                 Fedora Atomic base (via Bazzite)
gamescope + Steam Game Mode     gamescope + Steam Game Mode  (same)
KDE Plasma Desktop Mode         KDE Plasma Desktop Mode      (same)
Proton for Windows games        Proton for Windows games     (same)
A/B image updates               bootc image updates + rollback
Valve builds it                 GitHub Actions builds it daily from this repo
```

---

## What to expect on the M710q

The M710q has **Intel HD 630 integrated graphics** and no slot for a graphics card. That's far below a real Steam Machine or a Steam Deck, so pick games to match:

| Works well | Playable with tuning | Not realistic |
|---|---|---|
| Indie and 2D games (Hades, Stardew, Celeste, Vampire Survivors) | Older 3D games (2010–2016 era) at 720p, low settings | Recent AAA games running locally |
| Retro emulation up through GameCube/PS2 era (RetroDECK) | Lighter esports titles | Games with Linux-blocked anti-cheat (some competitive shooters) |
| **Streaming from a stronger PC with Moonlight** (any game) | | |

**Streaming is how you play big games on this box.** Run Sunshine (free) on a gaming PC, and CouchOS's preinstalled Moonlight app plays anything that PC can run, on your TV, over wired ethernet.

### Cheap hardware upgrades that matter

1. **RAM: use two sticks (2× 8 GB DDR4 SO-DIMM).** Integrated graphics share system memory, and dual-channel roughly doubles the GPU's memory bandwidth. A single stick is the most common reason these boxes game poorly.
2. **The 520 GB SSD:** the M710q takes an M.2 2280 NVMe drive *or* a 2.5" SATA drive. Either works.
3. **Use wired ethernet** if you plan to stream with Moonlight.

---

## Part 1: The build on GitHub

This repo is already set up at https://github.com/JScranton-Eng/couch-os.

- **Build:** **Actions → Build container image** builds the OS and publishes it to `ghcr.io/jscranton-eng/couch-os:latest`. It runs every day on its own (picking up the latest Bazzite, Steam, Mesa drivers and kernel) and whenever you change a file. To run it now, open that workflow and click **Run workflow**. A build takes about 20–40 minutes.
- **Image visibility:** the OS image is **private**. The M710q logs in with a read-only key to download it (set up in Part 2, Step 5). Private container images are currently free on GitHub. If you ever want to skip the key, make it public: your GitHub profile → **Packages → couch-os → Package settings → Change visibility → Public**.

---

## Part 2: Install on the M710q

You need the M710q (with at least 8 GB of RAM, or the installer can fail), the 520 GB SSD installed in it, a 16 GB+ USB 3.0 stick, a TV or monitor, a keyboard, and ideally a controller.

> ⚠️ **Installing erases the 520 GB SSD completely.**

### Step 1: BIOS settings
Power on and tap **F1** to enter the BIOS.
- **Security → Secure Boot → Disabled.** This is simplest. You can turn it back on later; see "Secure Boot" below.
- **Startup:** make sure boot mode is **UEFI** (not Legacy/CSM).
- Save and exit with **F10**.

### Step 2: Make the installer USB
1. Go to **bazzite.gg** and pick: **Desktop / HTPC** → GPU **Intel** → **Steam Gaming Mode: Yes**. That downloads the *Bazzite Deck* installer, which is the base CouchOS is built on.
2. Flash it to the USB stick with **Fedora Media Writer**, **balenaEtcher**, or **Rufus** (in Rufus, choose *DD image mode* if it asks).

### Step 3: Install
1. Plug in the USB stick, power on and tap **F12** for the boot menu. Pick the USB stick.
2. In the installer, select the **520 GB SSD** as the destination, choose to **reclaim/erase all space**, and create your user account and password.
3. Install, then reboot and remove the USB stick when the screen goes black.
4. If a blue **MokManager** screen appears, choose **Continue boot** (Secure Boot is off).

### Step 4: First boot
It boots straight into Steam's console interface. Connect to the network, sign in to Steam, and let it finish updating.

### Step 5: Switch it to CouchOS
1. **Create a read-only download key** (any computer): on GitHub go to **Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token**. Check **only `read:packages`**, pick a long expiration (or none), generate it, and copy it. Don't share it or save it in this repo.
2. On the M710q, press the **Steam** button → **Power → Switch to Desktop**, and open **Konsole** (the terminal).
3. Save the key so the system can download your private image, now and for every future update. Paste the key when it asks for a password:
   ```bash
   sudo mkdir -p /etc/ostree
   sudo podman login ghcr.io -u JScranton-Eng --authfile /etc/ostree/auth.json
   sudo chmod 600 /etc/ostree/auth.json
   ```
4. Switch to CouchOS:
   ```bash
   sudo bootc switch ghcr.io/jscranton-eng/couch-os:latest
   ```
5. When it finishes downloading, reboot:
   ```bash
   systemctl reboot
   ```
6. After the reboot, check it in Desktop Mode:
   ```bash
   couch-os status
   ```
   It should say **CouchOS (Bazzite Deck base)**. Moonlight and RetroDECK install by themselves in the background within a few minutes of going online.

From now on the box updates from **your** image.

### Optional: your own installer ISO
If you'd rather have a one-step CouchOS installer (handy for setting up a second box), go to **Actions → Build disk images → Run workflow**. When it finishes, download the ISO from the run's **Artifacts** section and flash it the same way. Installs from it update from your image automatically.

---

## Recommended Steam settings for Intel HD 630

In Game Mode, press the **⋯ (Quick Access)** button → **Performance** while a game is running:
- **Framerate limit:** 30 or 40 FPS gives a smoother, steadier picture than an unstable 45–60.
- **Scaling filter: FSR**, with the game set to 720p. You get a sharper image at much lower cost than native 1080p.

In **Settings → Display**, set the output resolution to **1080p** even on a 4K TV. 4K output alone costs this GPU noticeable performance.

---

## Everyday use

| Want to... | Do this |
|---|---|
| Update | Automatic. Bazzite's updater pulls your newest image in the background and applies it on reboot. To do it now: `couch-os update` |
| Updates stopped working | Your download key probably expired. Make a new one (Part 2, Step 5.1) and re-run the `podman login` command in Step 5.3 |
| Undo a bad update | `couch-os rollback` then reboot, **or** pick the previous entry in the boot menu |
| Desktop Mode | Steam button → Power → Switch to Desktop |
| Back to Game Mode | Double-click **Return to Gaming Mode** on the desktop |
| See GPU load | `couch-os gpu` |
| Check video decoding for streaming | `couch-os video-check` |
| More Bazzite tools | `ujust` (e.g. `ujust setup-decky` for Decky Loader plugins) |

---

## Customizing your OS

Edit files on GitHub. Every change triggers a rebuild, and the box picks it up on its next update.

| What | Where |
|---|---|
| Apps installed automatically (Flathub) | `system_files/usr/share/couch-os/flatpaks`: one app ID per line |
| System packages (Fedora RPMs) | `build_files/build.sh`: add to the `dnf5 install` line |
| Any file you want baked into the OS | Put it under `system_files/` at the same path it should have on the system (e.g. `system_files/etc/...`) |
| OS name | `OS_NAME=` in `build_files/build.sh` |
| Base image (e.g. a future PC with an NVIDIA card) | `FROM` line in `Containerfile` → `ghcr.io/ublue-os/bazzite-deck-nvidia:stable` |

Bazzite's own docs cover the base system in depth: https://docs.bazzite.gg

---

## Secure Boot (optional)

To turn Secure Boot back on, open a terminal in Desktop Mode and run `ujust enroll-secure-boot-key`. Enter `universalblue` if prompted for a password, then reboot. On the blue MokManager screen choose **Enroll MOK** and enter `universalblue` again. Then turn Secure Boot back on in the BIOS (F1).

---

## Repo layout

```
Containerfile                      Base image + build steps
build_files/build.sh               Branding, packages, services
system_files/                      Files copied into the OS
  usr/bin/couch-os                 Helper command
  usr/share/couch-os/flatpaks      Default app list
  usr/libexec/couch-os-firstboot-apps
  usr/lib/systemd/system/couch-os-firstboot-apps.service
disk_config/iso.toml               Installer ISO settings
.github/workflows/build.yml        Daily image build → ghcr.io
.github/workflows/build-disk.yml   Optional installer ISO build
image-template.env                 Image name + your GitHub username
Justfile                           Build commands used by the workflows
```

Built from the Universal Blue [image-template](https://github.com/ublue-os/image-template) (Apache-2.0).
