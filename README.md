# Noorix

Noorix is a small Debian 13 (Trixie) amd64 live system with an XFCE desktop,
the Debian live installer, and Noor, a local Ollama chat assistant.

## What Noor can do

Noor can answer in-scope questions with the local model. Its built-in commands
are deliberately limited to:

- `/find WORDS` — search filenames under the current user's home directory.
- `/open Firefox`, `/open Files`, `/open Text Editor`, or `/open Calculator` —
  open one fixed, allow-listed desktop application.
- `/status` — show basic local OS, memory, uptime, and home-disk status.

These local actions use Python APIs and fixed application names. Noor never
passes model output to a shell, accepts arbitrary application arguments, uses
`sudo`, or exposes tools to the model. Chat content is not saved by Noor. The
model and Ollama are downloaded after installation, not included in the ISO.
If setup or model download fails, the desktop and Noor's local actions still
work; chat shows an offline/setup message.

First boot uses a system setup service to install Ollama and download the
model. That one-time system setup is separate from Noor: Noor's desktop
process runs as the logged-in user and has no root, shell, or Ollama
administration interface. If the machine was offline at first boot, connect
to the internet and retry with `sudo systemctl start noor-model-setup.service`.
To inspect setup errors, use
`sudo journalctl -u noor-model-setup.service -b`.

## Build on GitHub Actions

Push this repository to GitHub and run **Build Noorix ISO** from the Actions
tab, or push a change to `main`. The workflow runs live-build in a Debian
Trixie container, enforces an ISO size below 2 GB, writes a SHA-256 checksum,
and uploads both files as an artifact.

The build is also reproducible locally on a Debian Trixie amd64 machine with
network access and the packages installed by `.github/workflows/build-iso.yml`:

```sh
sudo apt-get update
sudo apt-get install -y live-build debootstrap xorriso squashfs-tools \
  grub-pc-bin grub-efi-amd64-bin mtools dosfstools syslinux-common isolinux \
  rsync ca-certificates
sudo lb config
sudo lb build
stat -c '%n %s bytes' live-image-amd64.hybrid.iso
sha256sum live-image-amd64.hybrid.iso
```

The result is a hybrid ISO image intended for amd64 PCs and USB media.
`auto/config` defines the live-build configuration.

## Test in a virtual machine

1. Download `live-image-amd64.hybrid.iso` and its `.sha256` artifact.
2. Verify it with `sha256sum -c live-image-amd64.hybrid.iso.sha256`.
3. Boot the ISO in a disposable QEMU/VirtualBox/VMware guest with at least
   4 GB RAM and a 20 GB virtual disk. Test both the live desktop and the
   installer's guided partitioning in the guest; do not select a physical
   disk by mistake.
4. With networking enabled, wait for the first-boot model setup to finish.
   Check its progress in the system journal if needed. Start Noor from the
   Applications menu or its XFCE autostart entry, then test `/status`, `/find`,
   `/open Firefox`, and a normal in-scope chat question.
5. Repeat with networking disabled. Noor's local commands should remain
   available, while chat should explain that the local model is not ready.

A local build in Debian Trixie produced a 1.24 GB bootable hybrid ISO and a
verified SHA-256 checksum. The [GitHub Actions build](https://github.com/azeemkhan-ai/Noorix/actions/runs/51076511063)
also succeeded and uploaded the `noorix-amd64-iso` artifact. The image has not
yet been boot-tested in a VM or installed. A successful build does not replace
VM testing or a real installation test.

## Write to a USB drive

Writing an image erases the selected drive. Confirm the device path carefully
before running a command. On Linux, replace `/dev/sdX` with the whole USB
device (not a partition):

```sh
sha256sum -c live-image-amd64.hybrid.iso.sha256
sudo dd if=live-image-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress conv=fsync
```

On Windows or macOS, use a reputable image writer such as balenaEtcher and
select the verified ISO. Do not select your system disk.

## Model, license, and resource estimate

Noor uses `qwen2.5:0.5b` with a custom Modelfile. The Qwen2.5 0.5B model family is published under Apache-2.0. See the [Qwen
model card](https://huggingface.co/Qwen/Qwen2.5-0.5B) and [Ollama model
library](https://ollama.com/library/qwen2.5:0.5b). The Ollama quantized
download is approximately 400 MB (tag size varies). Model weights alone do
not describe runtime memory: allow roughly 1 GB or more for inference and use
a machine with at least 4 GB RAM for the desktop plus assistant. These are
planning estimates, not benchmarks measured on Noorix hardware. Review the
upstream model terms before redistributing a built image.

## Known limits

- The model requires a network connection for its first download. Ollama and
  the model are intentionally absent from the ISO to keep it small.
- Offline mode does not provide model chat, but the desktop and local actions
  remain usable.
- The model may provide inaccurate answers. It has no shell, file-opening,
  privilege-escalation, or general system-control interface.
- ISO size and build reproducibility depend on Debian repository contents at
  build time; CI fails if the resulting ISO is 2 GB or larger.
- Only Debian's `main` archive is enabled to keep the image limited to free
  software. Some Wi-Fi or graphics hardware may need additional firmware that
  is not included.
- Official Debian and Ollama websites could not be reached from the initial
  implementation environment due to DNS/network restrictions. The license,
  model-size, and RAM information above should be rechecked against current
  upstream documentation before release.
