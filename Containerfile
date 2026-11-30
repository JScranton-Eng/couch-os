# CouchOS: a Steam Machine style OS for small-form-factor PCs
# (built for a Lenovo ThinkCentre M710q with Intel HD 630 graphics)

# Build context: scripts and config files, kept out of the final image
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

# Base image: Bazzite "Deck" edition
#  - Boots straight into Steam Game Mode (gamescope), just like SteamOS
#  - KDE Plasma "Desktop Mode" one click away
#  - Immutable, atomic updates with rollback
#  - Mesa drivers for Intel/AMD graphics (correct choice for the M710q's Intel iGPU)
#
# If you ever move to a PC with an NVIDIA card, change this to:
#   FROM ghcr.io/ublue-os/bazzite-deck-nvidia:stable
FROM ghcr.io/ublue-os/bazzite-deck:stable

RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh

# Verify the final image is a valid bootable container
RUN bootc container lint
