# CouchOS

A Steam Machine style gaming OS for a Xeon workstation with an NVIDIA Quadro M4000.

It logs in automatically and opens Steam **Big Picture** at startup, so it boots straight into a controller-friendly TV interface like a console. Exit Big Picture and you're on a full KDE Plasma desktop. Updates are atomic with automatic rollback. It's built on [Bazzite](https://bazzite.gg) (NVIDIA desktop edition), the open-source SteamOS alternative. Your own changes sit on top, and GitHub rebuilds the image every day.

```
SteamOS (Valve)                 CouchOS (yours)
-----------------------         ------------------------------------
Arch Linux base                 Fedora Atomic base (via Bazzite)
Steam Gaming Mode at boot       Auto-login + Steam Big Picture at boot
KDE Plasma Desktop Mode         KDE Plasma desktop           (same)
Proton for Windows games        Proton for Windows games     (same)
A/B image updates               bootc image updates + rollback
Valve builds it                 GitHub Actions builds it daily from this repo
```

**Why Big Picture instead of Steam Gaming Mode?** Bazzite's Gaming Mode needs an NVIDIA card from the Turing generation or newer (GTX 16 / RTX). The M4000 is Maxwell (2015), so CouchOS uses the `bazzite-nvidia` base, which ships NVIDIA's long-term 580 driver, the last branch that supports Maxwell. NVIDIA plans quarterly security updates for that branch through 2028.

---

## Hardware

| Part | Notes |
|---|---|
| **GPU: Quadro M4000 (8 GB)** | Roughly GTX 970-class. **DisplayPort outputs only**, so use a DisplayPort-to-HDMI adapter or cable for a TV (an *active* one for 4K 60 Hz). |
| **RAM: 64 GB (4× 16 GB DDR4-2666)** | Plenty, and four sticks run in quad-channel. It may show 2133 or 2400 in the BIOS; the RAM runs at the fastest speed the Xeon supports. |
| **SSD: 1 TB WD Blue** | Install target. Installing erases it completely. |
| **Network** | Wired ethernet recommended, especially for Moonlight streaming. |

### What to expect

| Runs well | Playable with tuning | Not realistic |
|---|---|---|
| Indie, 2D and older 3D games at 1080p | Games up to ~2020 at 1080p low–medium | Newest AAA games, ray tracing |
| Retro emulation through GameCube/PS2/Wii era (RetroDECK) | Esports titles (CS2, Rocket League, etc.) | Games with Linux-blocked anti-cheat (some competitive shooters) |

For big new releases, **Moonlight** (preinstalled) can stream from a stronger gaming PC running Sunshine.

---

## Part 1: The build on GitHub

This repo is already set up at https://github.com/JScranton-Eng/couch-os.

- **Build:** **Actions → Build container image** builds the OS and publishes it to `ghcr.io/jscranton-eng/couch-os:latest`. It runs every day on its own (picking up the latest Bazzite, Steam, drivers and kernel) and whenever you change a file. To run it now, open that workflow and click **Run workflow**.
- **Image visibility:** the OS image is **private**. The workstation logs in with a read-only key to download it (set up in Part 2, Step 5). Private container images are currently free on GitHub. If you ever want to skip the key, make it public: your GitHub profile → **Packages → couch-os → Package settings → Change visibility → Public**.

---

## Part 2: Install on the workstation

You need the workstation, the 1 TB SSD installed in it, a **16 GB or larger USB 3.0 stick** (bigger is fine; flashing erases the whole stick), a TV or monitor, a keyboard, and ideally a controller.

> ⚠️ **Installing erases the 1 TB SSD completely.** If any other drives are in the workstation, unplug them during the install so you can't pick the wrong one.

### Step 1: BIOS settings
Enter the BIOS (usually **F2** on Dell, **F10** on HP, **F1** on Lenovo):
- **Secure Boot → Disabled.** Simplest with NVIDIA drivers; see "Secure Boot" below to turn it back on later.
- **Boot mode: UEFI** (not Legacy/CSM).

### Step 2: Make the installer USB
1. Download the installer: **https://download.bazzite.gg/bazzite-nvidia-stable-live-amd64.iso**
   (This is what bazzite.gg's picker gives for **Desktop → NVIDIA → GTX (older cards) → KDE Plasma → Steam Gaming Mode: No**.)
2. Flash it to the USB stick with **Fedora Media Writer**, **balenaEtcher**, or **Rufus** (in Rufus, choose *DD image mode* if it asks).

### Step 3: Install
1. Plug in the USB stick, power on, and open the one-time boot menu (usually **F12** on Dell/Lenovo, **F9** on HP). Pick the USB stick.
2. In the installer, select the **1 TB SSD**, choose to **erase/use all space**, and create your user account and password.
3. Install, then reboot and remove the USB stick.
4. If a blue **MokManager** screen appears, choose **Continue boot** (Secure Boot is off).

### Step 4: First boot
It boots to the KDE desktop. Connect to the network and let it finish any first-time setup.

### Step 5: Switch it to CouchOS
1. **Create a read-only download key** (any computer): on GitHub go to **Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token**. Check **only `read:packages`**, pick a long expiration (or none), generate it, and copy it. Don't share it or save it in this repo.
2. On the workstation, open **Konsole** (the terminal).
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
6. It now logs in by itself and opens Steam Big Picture. Sign in to Steam with your controller. To confirm the version, exit Big Picture, open Konsole and run:
   ```bash
   couch-os status
   ```
   It should say **CouchOS (Bazzite NVIDIA base)**. Google Chrome, Moonlight and RetroDECK install by themselves in the background within a few minutes of going online, and Firefox is removed. Chrome is the default web browser.

   **Claude Code** is built in: open Konsole and run `claude`, then follow the browser prompt to sign in. It needs a paid Claude plan (Pro, Max, Team or Enterprise) or an Anthropic Console account; the free plan doesn't include Claude Code.

From now on the box updates from **your** image.

### Optional: your own installer ISO
If you'd rather have a one-step CouchOS installer (handy for a second box), go to **Actions → Build disk images → Run workflow**. When it finishes, download the ISO from the run's **Artifacts** section and flash it the same way. Installs from it update from your image once you've added the read-only key (Step 5, items 1–3).

---

## Recommended Steam settings for the M4000

- In **Big Picture → Settings → Display**, use **1080p** output even on a 4K TV.
- In each game, start at **1080p, medium** settings and turn things up or down from there. Use FSR (if the game offers it) for heavier games.
- A **framerate cap** of 60 (or 30–40 in heavy games) keeps things smooth. Use the game's own setting or MangoHud.

---

## Everyday use

| Want to... | Do this |
|---|---|
| Change settings without a terminal | **CouchOS Control Center**. It opens behind Big Picture at login, so hold Select + Start to reach it; B goes back to Big Picture. Also on the taskbar, in the app menu and as a Steam tile. Turn off the login behaviour: `couch-os center autostart off` |
| Update | Automatic. Bazzite's updater pulls your newest image in the background and applies it on reboot. To do it now: `couch-os update` |
| Updates stopped working | Your download key probably expired. Make a new one (Part 2, Step 5.1) and re-run the `podman login` command in Step 5.3 |
| Undo a bad update | `couch-os rollback` then reboot, **or** pick the previous entry in the boot menu |
| Get to the desktop | **Hold Select + Start for 1 second** (Xbox: View + Menu; PlayStation: Share + Options). Big Picture keeps running in the background, and the Control Center is waiting there |
| Close a game or window | **Hold Select + B for 1 second** (Xbox: View + B; PlayStation: Share + Circle). Frozen game? Hold it again within 10 seconds to force-quit. Big Picture and the Control Center are never closed |
| Back to Big Picture | Hold Select + Start again, or click **Big Picture** on the taskbar |
| Open Chrome, Moonlight, RetroDECK, YouTube or Spotify with a controller | Library → **Non-Steam** tab in Big Picture. On the desktop, Chrome, Moonlight and RetroDECK are pinned to the taskbar |
| Family games | **SuperTuxKart** (kart racing, up to 4 players) and **GCompris** (learning activities, ages 2-10) tiles in Steam |
| Karaoke | **Karaoke** tile (UltraStar Deluxe). Put songs in **Music → Karaoke**; USB mics work |
| Your own movies and shows | **Kodi** tile. Add folders or network shares in Kodi's Videos menu |
| Video calls on the TV | **Google Meet** / **Zoom** tiles (USB webcam; allow camera and mic the first time) |
| Kids' videos | **YouTube Kids** tile |
| Family photo slideshow | Put photos in **Pictures → Family** (or send them from your phone with KDE Connect). Starts by itself after 5 idle minutes, never during videos or games. Any button closes it. `couch-os photoframe auto off` / `couch-os photoframe minutes 10` |
| Smoother heavy games | Control Center → **Game Boost** → pick the game → a preset (sharper upscaling, 60 fps cap, overlay). Upscaling needs GE-Proton and the game set to full screen at e.g. 1280x720 |
| Documents and printing | **LibreOffice** in the app menu; Control Center → **Printers** to add a printer |
| Drivers and firmware | Control Center → **Drivers & GPU**: driver version, update now, firmware updates for supported devices (SSDs, USB receivers, some controllers), GPU Monitor. The NVIDIA driver comes with CouchOS updates; if an update ever brings a driver that can't run your GPU (NVIDIA's 590+ dropped Maxwell/Pascal), CouchOS discards it before it installs |
| Erase a drive | App menu → **Drive Eraser** (or `couch-os erase`): pick a USB stick or extra drive, choose complete erase (SSD erase command, or zeros over everything) or quick, format as exFAT, NTFS or ext4. Your CouchOS drive is never listed, and you type the drive's name to confirm |
| BIOS settings | Control Center → **BIOS Settings**: see each setting next to the CouchOS recommendation, **Apply all recommended**, set a **Scheduled power-on** time, or restart into BIOS setup. Changes ask for your password and apply at the next restart. Only safe settings are offered; storage, boot mode, Secure Boot and memory stay in BIOS setup (F1). Terminal: `couch-os bios` |
| Netflix, Disney+, Prime Video, Hulu, Crunchyroll, Twitch, Xbox Cloud Gaming, GeForce NOW | **Couch apps** tiles (Library → Non-Steam). They open full-screen; close with Steam button → Exit game |
| Update, Wi-Fi, remote access, ProtonUp-Qt | **Control Center** (Select + Start, or its Steam tile). Steam keeps two system tiles: Control Center and Family Settings |
| Sleep, restart, shut down | Control Center → **Power**. **Wake with controller** (on by default) lets a controller button wake CouchOS from sleep: works with USB receivers and Bluetooth adapters; some pads can't. Wake from your phone via Moonlight works too |
| TV turns on with CouchOS | Control Center → **TV** (Fire TV and other Android TV sets). One-time: on the TV, Settings → My Fire TV → Developer Options → **ADB debugging** on, then Search and choose **Always allow** on the TV. The TV then turns on and switches to CouchOS's HDMI input whenever CouchOS starts or wakes; optionally it turns off when CouchOS sleeps or shuts down (not on restart). The graphics card has no HDMI-CEC, so this works over the network instead |
| TV input switching | Turning on (or plugging in) a controller switches the TV to CouchOS (turn off on the same page). The **TV** tile can also switch the TV to CouchOS, to Fire TV home, or to another HDMI input, and the phone buttons include *TV: show CouchOS* and *TV: Fire TV home*. No password: a polkit rule allows only these switches |
| Controller batteries | Shown at the top of Control Center → **Controllers**; an on-screen warning appears when a pad drops to 15% (again only after it's charged) |
| Weather and photo frame calendar | Control Center → **Photo Frame** → Weather town (shows at the top right of the Control Center and on the photo frame: now, today's high and low, the next 3 days; type your town, e.g. Boston, MA; °F or °C) and Calendar (paste a calendar's private iCal link, e.g. Google Calendar → Settings → your calendar → Secret address in iCal format). Weather from Open-Meteo, no account |
| Remote desktop help | Control Center → **Remote Access** → Remote desktop from your PC: turn on the RDP server and add a remote desktop user, then on your PC use Remote Desktop Connection to CouchOS's Tailscale address. Only Tailscale addresses can connect |
| Big Picture watchdog | In console mode, if Steam crashes or closes, Big Picture reopens by itself (after 3 crashes in 10 minutes it stops and asks for a support report). Off: Console Settings → Reopen Big Picture if Steam closes |
| Health alerts and monthly clean-up | On-screen warnings for CPU/GPU heat (3 minutes at 90 °C), less than 20 GB free, or a failing drive (checked daily). Once a month CouchOS clears shader caches of uninstalled games, thumbnails, unused app parts and old logs (Trash is never emptied). Both switch off in Health & Storage |
| Screen on with a controller | KDE only counts keyboard, mouse and touch as activity, so the controller service turns the display on whenever CouchOS wakes (`kscreen-doctor --dpms on`) and reports controller button presses as activity, so a controller wakes the screen and keeps it from dimming. The controller lock does the same while it has the controllers |
| Power while asleep | The Bluetooth adapter, controller receivers and wired controllers (and the hubs in between) are never powered down to save energy, awake or asleep; Bluetooth is switched back on after waking. The wired network card listens for Wake-on-LAN while asleep or off (also needs BIOS Settings → Wake from network). The TV is woken at power-on as well as after sleep |
| Controller wake and reconnect | Wake with a controller (Controllers tile) enables wake through the whole USB chain (controller, hubs, USB 2 and 3 controllers) and re-applies it before each sleep. Paired Bluetooth controllers are trusted automatically (so they reconnect on their own) and marked as allowed to wake the PC; Bluetooth is set for fast reconnects and re-pairing without on-screen confirmation. **Controllers → Which controllers can wake CouchOS?** shows what each controller supports |
| Internet speed test | Control Center → **Wi-Fi & Speed → Internet speed test**: download, upload and response time (Cloudflare's speed test, no account), the connection in use, and whether it's enough for 4K streaming and cloud gaming |
| No password screen after sleep | KDE's own lock (after waking or when idle) is off by default (`/etc/xdg/kscreenlockerrc`): it needs a typed password a controller can't give, and it delays sleep. The controller lock below replaces it |
| Controller lock | Off until you switch it on: **Controllers → Controller lock at startup and wake**. Switching it on asks you to create a button code (4-8 presses of the D-pad, A, B, X, Y, LB, RB) and enter it again to confirm; then CouchOS asks for it when it starts and when it wakes from sleep. Switching it off needs the code and forgets it (switching on again asks for a new one). Forgot it? Hold Select for 5 seconds and type your account password. Meant to keep kids out, not as security against someone with a keyboard |
| What's new | After an update, a notification says so; the Control Center shows the changes the next time you open it. Any time: **Help** |
| Pair a controller | Control Center → **Controllers** → Pair a new controller, then follow the on-screen pairing-mode steps. Paired pads can be reconnected or forgotten there; Bluetooth headphones are in Bluetooth settings on the same page |
| Switch sound to TV, headphones or speakers | Control Center → **Sound Output**. Playing sound moves with it |
| Play CouchOS games on another screen | Control Center → **Game Streaming** → Turn streaming on (sets up Sunshine), then Pair: open Moonlight on the phone, tablet or PC and enter its PIN |
| Control Center layout | Four rows: everyday (Big Picture, **TV**, **Controllers**, Sound, Power), home (Wi-Fi & Speed, Phone, Remote Access, Game Streaming, **Photo Frame**), games and apps (Game Boost, ProtonUp-Qt, Console Settings, Reinstall Apps, Printers) and care (**Update** with Roll back, Health & Storage with Drive Eraser, Drivers & GPU, BIOS, **Help**). Each tile holds everything about its subject; **Help → Find a setting** lists every option A to Z with its tile and opens it |
| Console mode, start screen, Control Center at login, Big Picture watchdog | Control Center → **Console Settings** (controller settings are in **Controllers**, the slideshow in **Photo Frame**) |
| Temperatures, drive condition, clean-up, support report | Control Center → **Health & Storage**: System health; Drive health (SMART wear, and restores the full size of a drive that shows too small because of a hidden area); Free up space (caches of uninstalled games, temporary files, trash, unused app parts, old logs; your previous version is kept for Update → Roll back); **Create a support report** saves a text file to Documents (serial numbers and passwords left out) to attach when asking for help |
| Big Picture opens on Home instead of the Library | `couch-os console home` (back to Library: `couch-os console library`) |
| Reach the box from anywhere (Moonlight away from home, remote help) | **Remote Access** tile, or `couch-os remote setup`. Scan the QR code with your phone and sign in to Tailscale there |
| Normal login screen instead of auto-login | `couch-os console off` (turn back on with `couch-os console on`) |
| See GPU load and temperature | `couch-os gpu` |
| Check the NVIDIA driver | `couch-os driver` |
| Use Claude Code (AI assistant in the terminal) | Open Konsole and run `claude` |
| More Bazzite tools | `ujust` |

**Controller-first:** CouchOS adds its tiles to each Steam account's library automatically at login, with CouchOS artwork: apps, Couch apps and system tiles. They all appear on the Library's **Non-Steam** tab. If you remove one from Steam it stays removed. Tiles for apps that are still installing appear at a later login.

**Phone as a remote (KDE Connect):** install the **KDE Connect** app on your phone (Google Play, F-Droid or the App Store), join the same Wi-Fi as CouchOS, then open **Phone (KDE Connect)** in the Control Center and pair. Your phone can then act as a touchpad and keyboard for the desktop, control media, and send files and links both ways. CouchOS also adds one-tap buttons under **Run command** in the phone app: Big Picture, Control Center, Close game or window, Volume up/down, Mute, Sound: next output, Photo frame, Sleep, Restart and Shut down. Commands you add yourself are kept.

**GE-Proton (ProtonUp-Qt):** if a Windows game won't run or runs badly, open **ProtonUp-Qt** (Steam tile or Control Center) → Add version → **GE-Proton** → Install. Restart Steam, then in that game: Properties → Compatibility → choose GE-Proton.

**Collections (optional, one minute):** Steam keeps collections in its own cloud-synced database, which CouchOS doesn't edit (so it can never scramble yours). To group the tiles: Library → Collections → **New collection** (e.g. "CouchOS Apps" and "CouchOS System"), then on each tile: ☰/options → **Add to collection**.

**Intro video:** CouchOS installs its intro as a Steam startup movie. Pick it once: Big Picture → Settings → **Customization** → Startup Movie → `couchos-intro`. It plays whenever Big Picture starts.

**Family (Steam Families):** Steam Families replaced Family View. Open the **Family Settings** tile (or store.steampowered.com/account/familymanagement), create a Steam family, add your child's Steam account as a *child*, then set what they can play, daily playtime limits, and whether they can use the Store, Community and chat. On the TV, switch accounts from the Big Picture menu. Note: parental controls cover Steam games; the CouchOS website and app tiles are on every account.

**Controller layout for websites:** YouTube (VacuumTube), Xbox Cloud Gaming and GeForce NOW work with a controller as-is. Netflix, Disney+ and Prime Video are point-and-click, so the first time you open one: Steam button → Controller settings → Browse templates → **Web Browser**. Steam remembers it per tile.

**Retro games as their own Steam tiles:** after RetroDECK's first-run setup, open RetroDECK → Configurator → Steam Tools → **Automatic Steam Sync** → Yes. Then mark games as ★ favorites in RetroDECK. When you exit RetroDECK they're added to Steam with cover art and controller layouts (restart Steam to see them). Unfavorite a game to remove it.

Auto-login means anyone who turns the box on is logged in. That's normal for a console, but turn it off with `couch-os console off` if that matters to you.

---

## Customizing your OS

Edit files on GitHub. Every change triggers a rebuild, and the box picks it up on its next update.

| What | Where |
|---|---|
| Apps installed automatically (Flathub) | `system_files/usr/share/couch-os/flatpaks`: one app ID per line; put `-` in front of an ID to remove that app |
| Default web browser | `build_files/build.sh`, section 4 (currently Google Chrome) |
| Claude Code release channel | `build_files/build.sh`, section 5: change `rpm/stable` to `rpm/latest` for every release as soon as it ships |
| System packages (Fedora RPMs) | `build_files/build.sh`: add to the `dnf5 install` line |
| Any file you want baked into the OS | Put it under `system_files/` at the same path it should have on the system (e.g. `system_files/etc/...`) |
| OS name | `OS_NAME=` in `build_files/build.sh` |
| Logo, boot screen, wallpaper, Steam artwork | Replace `branding/source/couchos-logo.png`, then run `python3 branding/generate.py` and commit the results |
| Taskbar pins and wallpaper | `system_files/usr/share/plasma/shells/org.kde.plasma.desktop/contents/updates/couch-os-desktop-v1.js`. It runs once per user, so save changes under a new name (`-v2.js`) |
| Desktop colours | `system_files/usr/share/color-schemes/CouchOS.colors` (or pick another scheme in System Settings → Colors) |
| Controller shortcut | `system_files/usr/libexec/couch-os-padshortcut` (buttons and hold time). Off: `systemctl --user disable --now couch-os-padshortcut` |
| Couch apps (website tiles) | `system_files/usr/share/couch-os/webapps`: one `key \| Name \| web address` per line. Run `python3 branding/generate.py` to make tile art for new ones |
| App and system tiles in Steam | `APPS` list in `system_files/usr/libexec/couch-os-steam-library` |
| Base image (e.g. a future RTX card, for Steam Gaming Mode) | `FROM` line in `Containerfile` → `ghcr.io/ublue-os/bazzite-deck-nvidia:stable` |

Bazzite's own docs cover the base system in depth: https://docs.bazzite.gg

---

## Secure Boot (optional)

To turn Secure Boot back on, open a terminal and run `ujust enroll-secure-boot-key`. Enter `universalblue` if prompted for a password, then reboot. On the blue MokManager screen choose **Enroll MOK** and enter `universalblue` again. Then turn Secure Boot back on in the BIOS.

---

## Repo layout

```
Containerfile                      Base image + build steps
build_files/build.sh               Branding, packages, services
system_files/                      Files copied into the OS
  usr/bin/couch-os                 Helper command
  usr/share/couch-os/flatpaks      Default app list
  usr/libexec/couch-os-firstboot-apps    First-boot app installer
  usr/libexec/couch-os-autologin         Console-mode auto-login
  usr/libexec/couch-os-bigpicture        Opens Big Picture at login
  usr/libexec/couch-os-steam-library     Adds CouchOS tiles to Steam (controller launch)
  usr/libexec/couch-os-webapp            Opens a Couch app full-screen in Chrome
  usr/libexec/couch-os-action            System tiles: update, restart, shut down, Wi-Fi...
  usr/share/couch-os/webapps             Couch apps list
  usr/share/konsole/CouchOS.*            Big TV-readable terminal for system tiles
  usr/libexec/couch-os-bpm               Big Picture <-> desktop switching
  usr/libexec/couch-os-padshortcut       Controller shortcuts (hold Select + Start / Select + B)
  usr/share/couch-os/kwin/close.js       Window-manager script that closes the window in front
  usr/bin/couch-os-photoframe            Family photo slideshow (Pictures/Family)
  usr/libexec/couch-os-photoframe-idle   Starts it when the TV is idle
  usr/libexec/couch-os-gameboost         Game Boost presets (edits Steam launch options safely)
  usr/libexec/couch-os-drivers           Drivers & GPU page, firmware list, update driver guard
  usr/libexec/couch-os-health            Health & Storage: sensors, drive health, clean-up, support report
  usr/libexec/couch-os-sound             Sound Output switcher (pactl)
  usr/libexec/couch-os-bt                Controller pairing (bluetoothctl)
  usr/libexec/couch-os-wake              Wake from sleep with controllers (udev rule + boot service)
  usr/libexec/couch-os-phonebuttons      CouchOS buttons for KDE Connect phones (Run command)
  usr/libexec/couch-os-tv                TV power and inputs over the network (adb + Wake-on-LAN), sleep hook,
                                         services, controller udev rule, polkit rule for input switching
  usr/libexec/couch-os-frameinfo         Photo frame weather (Open-Meteo) and calendar (iCal)
  usr/libexec/couch-os-padbattery        Controller battery levels and low-battery warning (user service)
  usr/share/couch-os/release, whats-new  Version number and release notes shown after updates
  usr/libexec/couch-os-steamwatch        Big Picture watchdog (user service)
  usr/libexec/couch-os-healthwatch       Heat, storage and drive alerts (user service); drive check timer
  build_files/bluetooth-settings.py      Bluetooth settings for controllers (fast reconnect, re-pairing)
  usr/libexec/couch-os-padlock          Controller lock screen (user service) and its KWin keep-on-top script
  usr/libexec/couch-os-erase             Drive Eraser (never offers the system drive)
  usr/libexec/couch-os-bios              BIOS Settings (Lenovo think-lmi), safe settings list only
  usr/share/couch-os/kwin/bpm.js         Window-manager script used to hide/show Big Picture
  usr/libexec/couch-os-theme             Applies the CouchOS desktop theme once per user
  usr/bin/couch-os-center                CouchOS Control Center (PyQt6, controller-friendly)
  usr/share/couch-os/center/             Control Center icons
  usr/libexec/couch-os-admin             Fixed admin actions for the Control Center (via pkexec)
  usr/share/polkit-1/actions/org.couchos.admin.policy   Password prompt rules for it
  usr/share/color-schemes/CouchOS.colors Desktop colour scheme
  usr/share/couch-os/movies/             Big Picture intro (startup movie)
  etc/xdg/autostart/couch-os-bigpicture.desktop
  usr/share/applications/couch-os-bigpicture.desktop   "Big Picture" taskbar launcher
  usr/share/plymouth/themes/couchos/     Boot screen (logo + loading bar)
  usr/share/plasma/look-and-feel/org.couchos.splash/   Desktop loading screen
  usr/share/plasma/shells/.../updates/couch-os-desktop-v1.js   Taskbar pins + wallpaper
  usr/share/backgrounds/couchos/         Wallpaper
  usr/share/couch-os/steam-art/          Steam library artwork
  usr/lib/systemd/system/couch-os-*.service
  usr/lib/systemd/user/couch-os-steam-library.service
branding/                          Logo source + generator for all artwork
disk_config/iso.toml               Installer ISO settings
.github/workflows/build.yml        Daily image build → ghcr.io
.github/workflows/build-disk.yml   Optional installer ISO build
image-template.env                 Image name + your GitHub username
Justfile                           Build commands used by the workflows
```

Built from the Universal Blue [image-template](https://github.com/ublue-os/image-template) (Apache-2.0).
