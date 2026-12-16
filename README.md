🇬🇧 [English](README.md) | 🇩🇪 [Deutsch](README.de.md)

# Ansible-SSS

[![CI (staging)](https://github.com/v4z00/Ansible-SSS/actions/workflows/ci.yml/badge.svg?branch=staging)](https://github.com/v4z00/Ansible-SSS/actions/workflows/ci.yml?query=branch%3Astaging)

Give several people a way to recover access together. Each trustee receives a personal letter with one or two shares. A configurable quorum reconstructs the Vaultwarden master password or a separate infrastructure password. The master set can also contain a TOTP setup secret or a 2FA recovery code.

[![Herunterladen & Ausführen](https://img.shields.io/badge/Herunterladen_%26_Ausf%C3%BChren-ZIP-blue?style=for-the-badge)](https://github.com/v4z00/Ansible-SSS/archive/refs/heads/main.zip)

For standalone use, extract the ZIP on Debian and follow [Set up on Debian](#set-up-on-debian). For an existing Ansible controller, use the [add-on instructions](#optional-controller-integration).

## Contents

- [Recovery](#what-a-recovery-looks-like)
- [Setup and safe export](#set-up-on-debian)
- [Recover and verify](#recover-and-verify-access)
- [Controller integration](#optional-controller-integration)
- [Architecture, updates and troubleshooting](#architecture-updates-and-troubleshooting)
- [Development](#development) · [Ecosystem](#ecosystem)

Detailed [installation](INSTALL.md) · [quick start](guides/START-HERE.md) · [trustee guide](guides/GUIDE.md).

## What a recovery looks like

With the example 2-of-3 quorum, any two appointed trustees can bring their letters to an offline computer. They open the recovery page, choose the same category and enter one share from each letter. The tool checks that the shares belong to the same set and verifies the recovered value. A trustee holding only one share cannot complete this example alone.

The [quick start](guides/START-HERE.md) is for the people opening the letters. The [trustee guide](guides/GUIDE.md) covers checking the result and using the recovery material. The administrator uses [examples/](examples/) to define the quorum and letter recipients before distribution.

**Release 0.1.2** adds this walkthrough. Existing letters and recovery kits can be used as before.

## Set up on Debian

Use the machine that will generate the letters. If you downloaded the ZIP above, enter the extracted `Ansible-SSS-main` directory and skip the first two commands. Review `run.sh` and `setup.yml` locally before running setup.

```bash
git clone --branch main https://github.com/v4z00/Ansible-SSS.git
cd Ansible-SSS
sudo install -d -m 0700 /root/sss-config
sudo test -e /root/sss-config/config.yml || sudo install -m 0600 examples/config.yml.example /root/sss-config/config.yml
sudo test -e /root/sss-config/trustees.yml || sudo install -m 0600 examples/trustees.yml.example /root/sss-config/trustees.yml
sudoedit /root/sss-config/config.yml /root/sss-config/trustees.yml
```

The two `install -m` commands initialize new files. **On an existing system, keep the private originals.** For a migration, copy the local settings and old `treuhaender.yml` to the two private paths above as root, mode 0600. Existing German field names and installed generator settings are supported. Existing SSS1 and SSS2 letters retain their original threshold.

Enter the real contact, storage locations and conditions for opening the letters. Assign IDs 1 through `shares` exactly once per category. Use `false` for a trustee without a share in that category. The example starts at 2 of 3 in each category. Each accepts 2–20 shares and up to 1,000 possible quorums. Choose `language: en` or `de`, then set `confirmed: true`.

```bash
bash run.sh --check
bash run.sh
bash start-generator.sh --validate
bash start-generator.sh
```

Setup installs Ansible, Python and `ssss` as needed and prepares `/root/rescue/SSS` on this machine. `run.sh --check` needs an existing Ansible installation. The preview and the real setup both build a complete candidate kit in a private temporary directory under `/root` and validate it there, including the settings and the Python version. Setup then installs exactly those files. If installation fails, it restores the previous kit and its configuration. After a power failure, run setup again to restore it. Setup and the generator cannot run at the same time. The generator needs Python 3.11 or later (Debian 12, Ubuntu 24.04). `--validate` and `--cleanup` never install packages. Generation requires a private terminal. Every valid combination is tested before the letters are written. Each trustee gets only their own letter. Keep other letters, raw output and the generator configuration private. For a one-off language change, use `bash start-generator.sh --lang de`.

### Export and automatic deletion

All letters together form a complete plaintext key set. The generator keeps this set only during the export:

1. A run writes a hidden `.work-` directory (mode 0700, files 0600) under `/root/rescue/SSS/ausgaben`, checks every file and commits it to disk. Only then does the set get its final name. The generator prints `Created` and waits. Never use a `.work-` directory.
2. Print the letters or copy them to encrypted removable storage, for example from a second root terminal. Copy `manifest.json` too if you need a record of the set. It contains names and settings without shares.
3. Check the export, then type `EXPORTED`. The generator deletes the whole directory.

Errors, Ctrl+C and a closed terminal also delete the set. In that case, generate a new one. A power failure, `SIGKILL` or a suspended process can leave files behind. The generator refuses to create another set until you remove them with `--cleanup`. Use a local file system: the generator stops if directory changes cannot be synced to disk.

**After upgrading from an earlier version,** delete the sets that older runs left behind. Check first that all letters have been distributed. The command lists the sets and asks for confirmation:

```bash
bash start-generator.sh --cleanup
```

If setup stops because Python is too old, run `sudo python3 files/generate.py --cleanup` from this checkout.

### Backup exclusions

Exclude `/root/rescue/SSS/ausgaben` from every file backup, snapshot replication and sync job on this machine. This project does not configure backup software. Set and test the exclusion there. A backup or VM snapshot taken during an export can contain every share.

Deletion removes the files from the file system. It does not overwrite SSD cells, existing snapshots, backups or print queues. If an earlier set may have reached a backup, remove it there as well. If that is not possible, change the underlying credentials and generate new letters. Use an encrypted disk for the generator.

## Recover and verify access

Prepare the recovery computer before an emergency. Give trustees the entire `/root/rescue/SSS/offline` folder and access to the documented vault copies. The browser and CLI read the threshold from the first share and verify the set, category and checksum locally. While you correct a share, the browser keeps the others until you recover access, choose **Clear**, switch language or category, or leave the page. Test master, infrastructure and any separate KDBX access before distribution. A fresh set does not revoke old shares. Rotate the underlying credentials when revocation is required. [Quick start](guides/START-HERE.md) · [Trustee guide](guides/GUIDE.md)

## Optional controller integration

On a controller with Allgm 0.8.1 or later, back up the local `versions.txt` and add these two lines once. Keep the existing module entries and the empty final token field. For a controller that verifies signed releases, provision the [SSS release trust rule](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md#provision-controller-trust) through your trusted provisioning channel first.

```text
# addon=SSS
SSS|0.0.0|https://github.com/v4z00/Ansible-SSS.git|
```

From the controller directory, preview the stable update:

```bash
bin/control update-check --remote
```

The plan covers all registered modules. Proceed only if it reports no conflicts or trust errors and you intend to apply every listed change:

```bash
bin/control update-check --apply
bin/control module-versions
bin/control sss --help
```

The add-on installs under `playbooks/security/sss`. Keep private inputs under `/root/sss-config`, using the mounted examples to create missing files. Run `bin/control sss --check` to preview kit setup and `bin/control sss --setup` to install the recovery tools locally. Generate letters separately in a private terminal.

## Development

Work on `staging`. Enable the Git hooks with `git config core.hooksPath .githooks`. Install Python 3.11+, Node.js for the browser tests, Ansible and the two `ssss` programs. Run:

```bash
python3 -m unittest discover -s tests -v
ansible-playbook -i localhost, --connection local --syntax-check setup.yml
python3 .githooks/staging_manifest.py verify HEAD
```

This project was developed with AI assistance. Reports about unclear instructions and recovery failures are welcome. Please use synthetic data in issues. [MIT license](LICENSE)

## Architecture, updates and troubleshooting

| Path | Purpose |
|---|---|
| `examples/` | Templates for private settings and trustees |
| `files/` | Generator, recovery and installation components |
| `setup.yml` | Local Ansible playbook |
| `guides/` | Trustee instructions in both languages |
| `integration/` | Controller add-on integration |
| `tests/` | Automated checks |

Use Debian-family Linux with Python 3.11+, administrator access and package repository access for setup. The recovery kit needs its platform prerequisites installed before disconnecting. The scripts do not define a project-specific environment variable for configuration; settings belong in the private YAML files. `DISPLAY` and `WAYLAND_DISPLAY` affect graphical recovery on Linux.

The ZIP is a moving `main` snapshot, not an authenticated release. Verify its origin and, when available, compare its checksum or signature against a value obtained independently before extracting or executing it. Review the scripts. For an update, back up private configuration and the installed offline kit securely, inspect the new source, then repeat setup and test recovery with authorized trustees. Setup restores the previous kit on installation failure; after interruption rerun setup. Restoring a saved kit is a manual operation and does not revoke shares: rotate credentials if compromised. Do not overwrite private configuration with examples.

If preview reports missing Ansible, install it before `--check`. Check ownership and modes if private input validation fails. If generation refuses because of residual sets, verify distribution before `--cleanup`. See [installation and troubleshooting](INSTALL.md).

## Ecosystem

| Project | Purpose |
|---|---|
| [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.md) | Controller, inventory and signed updates |
| [Ansible-Homelab](https://github.com/v4z00/Ansible-Homelab/blob/main/README.md) | Additional infrastructure roles for the controller |
| [Ansible-TUI](https://github.com/v4z00/Ansible-TUI/blob/main/README.md) | Terminal interface, catalog and jobs |
| [Ansible-SSS](README.md) | Secret sharing as a separate project or add-on |
| [Windows-Core-DC](https://github.com/v4z00/Windows-Core-DC/blob/main/README.md) | PowerShell tools for domain controllers |
| [V4Z00-Mail-Relay](https://github.com/v4z00/V4Z00-Mail-Relay/blob/main/README.md) | SMTP relay with Postfix and Compose (WIP) |
