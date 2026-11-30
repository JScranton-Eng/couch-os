# CouchOS: a Steam Machine style OS
# (built for a Xeon workstation with an NVIDIA Quadro M4000)

# Build context: scripts and config files, kept out of the final image
FROM scratch AS ctx
COPY build_files /
COPY system_files /system_files

# Base image: Bazzite desktop edition (KDE Plasma) with NVIDIA drivers
#  - "bazzite-nvidia" ships NVIDIA's long-term 580 driver branch, the last one
#    that supports Maxwell/Pascal cards like the Quadro M4000
#  - Immutable, atomic updates with rollback
#  - Steam Gaming Mode needs a Turing (GTX 16 / RTX) or newer NVIDIA card, so
#    CouchOS logs in automatically and opens Steam Big Picture instead
#
# If you ever move to an RTX card, you can switch to Steam Gaming Mode with:
#   FROM ghcr.io/ublue-os/bazzite-deck-nvidia:stable
# and drop the autologin/Big Picture pieces in build.sh.
FROM ghcr.io/ublue-os/bazzite-nvidia:stable

RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=cache,dst=/var/cache \
    --mount=type=cache,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh

# Verify the final image is a valid bootable container
RUN bootc container lint
