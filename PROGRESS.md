# Noorix progress

## Current status

- [x] Confirmed the repository was empty; no previous `PROGRESS.md` existed.
- [x] Added the Debian Trixie amd64 live-build configuration, XFCE package
  selection, Debian Installer integration through live-build, and Noor
  application scaffold.
- [x] Added first-boot Ollama/model setup that is separate from the ISO build
  and does not block the rest of the system when network access is unavailable.
- [x] Added GitHub Actions build, ISO-size enforcement, checksum generation,
  README, and local unit tests.
- [x] Ran five Noor behavior/offline-safety unit tests and shell syntax checks.
- [x] Confirmed live-build now targets Trixie and the chroot contains Debian 13
  stable package versions.
- [x] Built and checksum-verified a 1,235,451,904-byte bootable hybrid ISO
  locally in the Debian Trixie container.
- [x] GitHub Actions run 51076511063 succeeded, passed all five tests, enforced
  the 2 GB size limit, and uploaded `noorix-amd64-iso`.
- [x] Produced `live-image-amd64.hybrid.iso` and its `.sha256` checksum.
- [ ] Boot the ISO in a VM, verify live desktop and installer, install it, and
  confirm Noor replies after model setup.

## Build and verification notes

- The repository was empty on 2026-12-22; there was no prior progress file.
- GitHub-hosted Ollama API documentation was reachable. Direct
  `debian.org`, `ollama.com`, and live-manual documentation could not be
  fetched because DNS resolution was unavailable in the environment.
- Debian Trixie package metadata was reachable from a container. The selected
  XFCE, live-config, and desktop app packages resolve; the installer is enabled
  through live-build's `--debian-installer live` option, not nonexistent
  `live-installer` package names.
- First live-build attempt reached target package installation and exposed a
  renamed Trixie package (`network-manager-gnome`); replaced it with
  `network-manager-applet` before retrying.
- The first build also exposed an auto-configuration path error: live-build
  reads `auto/config` at the project root. The incorrect build selected
  Debian testing, so it was stopped before producing an ISO. The config has
  been moved to the root-level location and the chroot source/package versions
  now confirm stable Trixie.
- Local output: `live-image-amd64.hybrid.iso` (1,235,451,904 bytes),
  SHA-256 `9a62f3072a7c79a21df18fa0f31cee66d7cbf34cd0162c20faf96c40461af35e`.
- GitHub Actions artifact SHA-256:
  `d391f5db8a92bee8de744ed40f942afd65fb79abdf45c91abc5256627bf9ce57`.
  The artifact is retained for 14 days in
  [Actions run 51076511063](https://github.com/azeemkhan-ai/Noorix/actions/runs/51076511063).
- The host is Ubuntu 24.04; the successful build ran inside a Debian Trixie
  container. No VM boot/install test has been performed; QEMU is not installed.
- The first hosted Actions run skipped the build because Docker closed stdin
  for `bash -s`; the workflow now passes `-i` so the script is delivered.
- Qwen2.5 0.5B is selected as an Apache-2.0, roughly 400 MB model. The stated
  runtime RAM figure is an estimate, not a measured result.

## Next steps

1. Run the GitHub Actions workflow and fix failures until it produces the ISO
   and checksum artifact.
2. Test the artifact in a VM with networking enabled and disabled; verify the
   installer and model reply, then record results here before calling the
   project done.
