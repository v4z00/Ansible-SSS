🇬🇧 [English](GUIDE.md) | 🇩🇪 [Deutsch](BEDIENUNGSANLEITUNG.md)

# Trustee guide

[Project README](../README.md) · [Start here](START-HERE.md)

For people entrusted with recovery letters. The quick start gives the operating sequence; this guide explains preparation, verification, security and follow-up. The README link works in the project source; the copied offline kit contains these guides but not the project README.

## Contents

- [Responsibilities and preparation](#responsibilities-and-preparation)
- [Prepare and test the recovery computer](#prepare-and-test-the-recovery-computer)
- [Opening and recovery](#opening-and-recovery)
- [Verify and use the result](#verify-and-use-the-result)
- [Finish, rollback and incident response](#finish-rollback-and-incident-response)
- [Troubleshooting](#troubleshooting)

## Responsibilities and preparation

Keep your personal letter sealed and separate from the other letters; report a broken seal to the contact named in the letter. Know the documented conditions for opening, the emergency contact, intended account, location of the vault copy and how to obtain the complete offline kit without the controller. Access to the kit alone is not a substitute for the letters.

The administrator selects separate master and infrastructure thresholds. Each participating trustee must provide a distinct share from the same set, category and format; the first share identifies the required number. Never assume that the number of people is the same as the number of shares without checking the letters and assignment. A checksum catches transcription errors, not forged or substituted letters: verify provenance independently.

Before distribution, the administrator should arrange an authorized recovery test for master and infrastructure and check any independently protected KDBX copy. A test set does not prove that the actual account password or second factor works; test actual access only when authorized and without exposing it.

## Prepare and test the recovery computer

Obtain the entire `offline` folder from the administrator and keep its files together on a trusted local computer. Prepare while package repositories are reachable, and disconnect the computer for actual recovery. Do not rely on an unprepared computer during an outage.

| Platform | Preparation and start |
|---|---|
| Windows 10/11 | Extract the whole folder locally and open `start-html.bat`. WSL, Ubuntu, a Linux account and a restart may be needed on first use; approve any restart separately. |
| macOS | Install [Homebrew](https://brew.sh) yourself beforehand. As a regular user open `start-html.command` or run `bash start-html.sh`; missing packages may be installed. |
| Debian / Ubuntu | Run `bash start-html.sh` in the offline folder. Missing Python or `ssss` can be installed from repositories with administrator privileges. |

Test that the service starts and the local browser page opens. The launcher prints a complete `127.0.0.1` address with a temporary port and per-run path. Open that address only on the same computer; keep it private and keep the launcher window open. The HTML file opened directly merely shows instructions. On macOS/Linux, `bash start-html.sh --no-browser` starts without automatically opening the browser. The service is local; it is not a substitute for physically securing the machine.

## Opening and recovery

1. Together verify the reason for opening, emergency contact, intended account, set ID and category. Verify each letter's origin and check that enough distinct shares are present.
2. Disconnect the prepared machine, ensure nobody unauthorized can see the screen, and turn off recording. Follow [Start here](START-HERE.md): select language and category, then enter every character of the first share, including checksum and all `~`-separated blocks.
3. Enter exactly the number of distinct shares indicated by the form. It checks matching set, category and format; the local service reconstructs the value. On an error check original letters and correct input. Other fields remain while editing; changing language or category, **Clear**, leaving the page or successful recovery clears them.
4. Choose **Reveal for this session** only when safe. The result is cleared 60 seconds after successful recovery. Clear sooner when finished. Do not photograph the screen, log shares, or send them through chat, mail, support tickets or cloud tools.

For the terminal-only alternative run `python3 recover.py` from the offline folder in a private local terminal without redirection. It may invoke the prerequisite installer if `ssss-combine` is missing. Shares are requested without echo; verify the displayed set, category and threshold. Type `REVEAL` to display the result, preserving spaces between its printed markers. Close the terminal and consider scrollback afterward.

## Verify and use the result

For master access use the documented Vaultwarden account and server. A recovered TOTP setup secret belongs only in the trusted authenticator specified by the procedure; use a 2FA recovery code only in the documented recovery flow. Arrange replacement of a consumed single-use code. For infrastructure access use its separate documented account and procedure.

Preserve all password spaces. Confirm the recovered access through the authorized procedure; do not infer success solely from a checksum or displayed result. An offline KDBX copy can require its own password, key file or other prerequisites: verify these independently. The intended service may require network access; restore connectivity only on the appropriate system and according to the agreed security procedure, not by exposing the offline recovery machine unnecessarily.

## Finish, rollback and incident response

Choose **Clear**, close the browser, press Ctrl+C in the launcher, and verify that the local service stopped. Close the terminal. Store or reseal letters separately as required. Record participants, time, reason, set ID and outcome without shares, credentials or screenshots. Inform the designated contact and replace any consumed one-time recovery code.

If the wrong category or set was selected, clear the form and restart with the correct letters; this does not change an account. If an account or factor was changed, use that service's documented authorized recovery or rollback procedure; this tool does not undo account changes. Escalate a lost, exposed or suspicious letter. A new set does not invalidate an old one: rotate the underlying credentials and redistribute new letters when revocation is required.

Clearing or deleting is not secure erasure of browser state, terminal scrollback, swap, backups, snapshots or print queues. Follow the incident procedure for potential copies and credential exposure. Never place the complete plaintext set in backups or logs.

## Troubleshooting

- **Missing file:** recopy the entire offline folder and retain the launcher, HTML, `recover.py` and prerequisite scripts together.
- **Missing prerequisites:** prepare while repositories are reachable; Debian/Ubuntu may require sudo or root, macOS requires preinstalled Homebrew. On Windows finish WSL and Ubuntu setup, including any separately approved restart.
- **No browser or page:** keep the launcher running and open its complete printed address on the same machine. Opening the HTML directly does not perform recovery. On Linux a graphical session is needed for automatic browser opening.
- **Invalid shares or failed recovery:** check category, set ID, distinct share IDs, format and every character including checksum and `~` blocks. Check source authenticity separately. If the problem persists, contact the designated administrator without disclosing any shares.
- **Result vanished:** the browser clears it 60 seconds after successful recovery. Repeat the authorized procedure if needed; do not disable safeguards or record the secret.
