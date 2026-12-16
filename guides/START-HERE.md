🇬🇧 [English](START-HERE.md) | 🇩🇪 [Deutsch](START-HIER.md)

# Start here: recover access together

[Project README](../README.md) · [Trustee guide](GUIDE.md)

These instructions are for trustees using an **already prepared** recovery kit. For administration and installation see the README. Links to the project README are for the source checkout; the copied offline kit contains the guides but not the project README.

## Contents

- [Before the emergency](#before-the-emergency)
- [Start the local service](#start-the-local-service)
- [Recover and check](#recover-and-check)
- [Finish and return to a safe state](#finish-and-return-to-a-safe-state)
- [Troubleshooting and terminal alternative](#troubleshooting-and-terminal-alternative)

## Before the emergency

1. Keep each original letter sealed and separate. Check the opening conditions, emergency contact, intended account and set ID. Arrange for the required distinct trustees to participate; master and infrastructure can have different thresholds.
2. Obtain the **complete** `offline` folder from the administrator and the documented vault copies. Prepare a trusted recovery computer and test it with authorized test material before an emergency. Do not send real shares to support or put them in cloud services.
3. While package repositories are reachable, prepare and test prerequisites. The launchers may install missing Python and `ssss`; on Debian/Ubuntu this requires package repository access and administrator privileges. On macOS install [Homebrew](https://brew.sh) yourself beforehand and run as a regular user; Homebrew may install missing packages. On Windows the first run can require WSL, Ubuntu, a Linux account and a restart. Arrange any restart explicitly beforehand; do not assume one is authorized.
4. For actual recovery disconnect the prepared computer from the network. Protect the screen and keyboard from observers and disable recording. A test of launch readiness without real shares is not a test of the actual credentials: test those separately with authorization.

## Start the local service

Keep all kit files together on a local drive. Start from the copied `offline` folder:

| Computer | Start |
|---|---|
| Windows 10/11 | Extract the whole folder to a local drive and open `start-html.bat`. Leave its window open. |
| macOS | Open `start-html.command` in Finder, or run `bash start-html.sh` in Terminal as a regular user. |
| Debian / Ubuntu | Run `bash start-html.sh` in the offline folder. |

The launcher prints a local address and normally opens the browser. If it does not, enter the **complete address shown** in a browser on the same computer. It uses `127.0.0.1`, a temporary port and a per-run path; do not share the address. Opening the HTML file directly only displays startup instructions. Keep the launcher running. To suppress automatic browser opening on macOS/Linux use `bash start-html.sh --no-browser`, then open the printed address locally.

## Recover and check

1. Choose **English** and the intended master or infrastructure category. Confirm that the letters are from the same set and category; check their origin separately.
2. Enter the first complete share, including checksum and all `~`-separated blocks. The form reads the threshold from it and asks for that exact number of distinct shares. Enter one from each participating trustee. Do not mix sets, categories or formats.
3. Start recovery. Correct any transcription error against the original letter; the form retains other entries while editing. Changing language or category, choosing **Clear**, leaving the page or successful recovery clears the share fields.
4. When no one else can see the screen, choose **Reveal for this session**. Preserve spaces in the password. The result is cleared 60 seconds after recovery, not 60 seconds after reveal. Verify access using the intended documented account and procedure; check any separate KDBX requirements. The [trustee guide](GUIDE.md) explains second factors and follow-up.

Checksums detect transcription errors; they do not establish that a letter is authentic. Confirm the letter's origin and the recovered access independently.

## Finish and return to a safe state

Choose **Clear**, close the browser, then press Ctrl+C in the launcher and close the terminal. Verify the service has stopped. Keep letters sealed and separated according to the agreed procedure. Record participants and set ID without recording shares, passwords or screenshots. Coordinate replacement of used recovery codes, credential rotation and new letters when needed. A new set does **not** revoke an old set; rotate the underlying credentials to revoke its access.

Closing the UI is not guaranteed secure erasure: consider browser state, terminal scrollback, swap, print queues, backups and snapshots under the site's incident procedure.

## Troubleshooting and terminal alternative

- If files are missing, recopy the entire offline folder; keep the launcher, `recover.py`, HTML and prerequisite scripts together.
- If packages are missing, reconnect only under the approved preparation procedure, install prerequisites and disconnect again. On macOS, install Homebrew separately. On Windows complete WSL/Ubuntu setup and any separately approved restart before retrying.
- If the page does not open, use the complete printed address on the same computer; the service is local, not a remote website. Check that the launcher is still running. Directly opening the HTML does not perform recovery.
- If recovery fails, recheck category, set ID, distinct trustees and every character, including checksums and blocks. Do not paste shares into chat or troubleshooting reports.

For terminal-only recovery, from the offline folder run `python3 recover.py` in a private local terminal without redirection. If `ssss-combine` is missing, it can invoke the prerequisite installer, so prepare first. Enter shares at the hidden prompts; check displayed category, set and threshold. Type `REVEAL` only when safe to display the result. The terminal output includes the password between markers; preserve spaces. Close the terminal afterward and account for scrollback. This is an alternative, not a rollback of the underlying account.
