🇬🇧 [English](INSTALL.md) | 🇩🇪 [Deutsch](INSTALL.de.md)

# Installation and operation

[README](README.md) · [Trustee quick start](guides/START-HERE.md) · [Trustee guide](guides/GUIDE.md)

## Contents

- [Prepare and obtain](#prepare-and-obtain)
- [Configure](#configure)
- [Preview and install](#preview-and-install)
- [Generate and export](#generate-and-export)
- [Update, recovery and diagnosis](#update-recovery-and-diagnosis)
- [Controller add-on](#controller-add-on)

## Prepare and obtain

Use a trusted Debian-family machine with an encrypted local filesystem, root or sudo access, Python 3.11+ and access to package repositories. Setup installs packages and changes the local machine. Review `run.sh`, `setup.yml` and the scripts first. Prepare the separate recovery machine and its dependencies while package repositories are reachable, then disconnect it for recovery. Windows first-time preparation can require a reboot; arrange it separately.

[Download main as ZIP](https://github.com/v4z00/Ansible-SSS/archive/refs/heads/main.zip). It is a changing source snapshot, not an authenticated release. Verify its origin; compare a checksum or signature against an independently trusted value when available. Inspect archive contents for unexpected paths before extraction and extract into a new private directory. Do not execute untrusted material. Alternatively obtain the public source with:

```bash
git clone --branch main https://github.com/v4z00/Ansible-SSS.git
cd Ansible-SSS
```

For ZIP use, enter the extracted `Ansible-SSS-main` directory instead. No token is needed for this public source.

## Configure

Existing private files must not be overwritten. For first use:

```bash
sudo install -d -m 0700 /root/sss-config
sudo test -e /root/sss-config/config.yml || sudo install -m 0600 examples/config.yml.example /root/sss-config/config.yml
sudo test -e /root/sss-config/trustees.yml || sudo install -m 0600 examples/trustees.yml.example /root/sss-config/trustees.yml
sudoedit /root/sss-config/config.yml /root/sss-config/trustees.yml
```

Set `sss.language` to `en` or `de`, provide contact, locations and purposes, and set `confirmed: true` after review. Define `threshold` and `shares` separately for master and infrastructure: 2–20 shares and at most 1,000 possible combinations per category. Assign each share ID from 1 to `shares` exactly once per category; `false` means no share. Templates begin with 2 of 3. Keep configuration root-owned, directory mode 0700 and files 0600; setup rejects symlinks and unsafe files. Existing German field names and `treuhaender.yml` can be migrated to the private paths without replacing the originals.

## Preview and install

`--check` requires Ansible already installed; it validates a complete candidate in a private temporary directory and previews changes, not a fully offline dry run. The normal setup may install Ansible, Python and `ssss` via package management:

```bash
bash run.sh --check
bash run.sh
bash start-generator.sh --validate
```

Setup installs the kit under `/root/rescue/SSS`; validation checks installed settings without installing packages. Setup and generator cannot run simultaneously. No project-specific environment variables configure these commands; on Linux `DISPLAY` and `WAYLAND_DISPLAY` affect graphical recovery.

## Generate and export

Only run in a private terminal on an encrypted local filesystem. Exclude `/root/rescue/SSS/ausgaben` from backups, snapshots and sync, and test the exclusions. All letters together are a complete plaintext key set.

```bash
bash start-generator.sh
```

For one run use `bash start-generator.sh --lang de` or `--lang en`. The generator tests valid combinations, creates a private `.work-` directory and only names the final set after syncing. Never use `.work-`. Once `Created` appears, print or copy each letter securely, and optionally `manifest.json` (names and settings, no shares). Check the export, then enter `EXPORTED` to delete the set. Give each trustee only their own letter. Errors and interruption normally delete it; power loss, `SIGKILL` or suspension can leave files.

After confirming distribution, list and remove leftover sets using the interactive command:

```bash
bash start-generator.sh --cleanup
```

Cleanup does not install packages. If Python is too old for setup, use `sudo python3 files/generate.py --cleanup` from the checkout. Deletion does not erase SSD cells, snapshots, backups or print queues. Remove leaked copies where possible; otherwise rotate credentials and issue new letters. New shares alone do not revoke old ones.

## Update, recovery and diagnosis

Back up private settings and the installed kit securely before reviewing and installing an update. On installation failure setup restores the previous kit; after power loss rerun setup. Restoring a saved kit is manual and must preserve private ownership and permissions. Test master and infrastructure access, and any separate KDBX requirements, on the prepared offline computer before distributing letters; see the [trustee guide](guides/GUIDE.md).

If preview cannot find Ansible, install it first. If settings fail validation, check field values, root ownership, exact modes and share assignments. If the generator reports leftover sets, check their distribution before cleanup. If directory changes cannot be synced, use a local filesystem. Keep sensitive output out of tickets and logs.

## Controller add-on

An existing Allgm controller 0.8.1 or later can install this project as an add-on; it is not a new installer. Back up `versions.txt`, provision the [signed-release trust rule](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md#provision-controller-trust) through a trusted channel when required, and add once:

```text
# addon=SSS
SSS|0.0.0|https://github.com/v4z00/Ansible-SSS.git|
```

From the controller directory run `bin/control update-check --remote`. The plan covers all modules: apply with `bin/control update-check --apply` only after reviewing every change and resolving conflicts or trust errors. Verify with `bin/control module-versions` and `bin/control sss --help`. `bin/control sss --check` previews setup; `bin/control sss --setup` installs the kit. Generate letters separately in a private terminal.
