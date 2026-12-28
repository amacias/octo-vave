---
name: test-firmware
description: Test new firmware releases on the user's real FM-1 with tools/fm1_autotest.py (download, flash, smoke test, hands-on check by the user, revert to stock) and submit the validation reports and pull requests. Use when the user asks to test, validate or try new or updated firmware on the FM-1, asks which releases still need testing, or wants the validation PR made.
---

# Test firmware on the FM-1

`tools/fm1_autotest.py` does every step; run its commands, don't improvise your own flashing.
Its docstring lists them. The user decides each outcome, never you.

## Rules

- Flash only firmware the user picked from the list in this session. That pick covers the batch.
  Only while they are near the FM-1: never overnight, never on a schedule.
- One firmware at a time. When the script prints STOPPED, stop the batch and look into it.
- Never kill `test`, `finish` or `revert` while it runs: that can cut off a write.
- Put each physical request in one short, separate, numbered block, as the last thing in the message.
- Never pass `--result` or `--played` the user didn't tell you.

## Steps

1. `python tools/fm1_autotest.py list` (`--all` adds versions tested only on an older stock). Show the
   list and ask which to test. Point out the ones marked as
   not submittable before they pick. For a release with several files, ask which one; its release notes help.
2. Ask the user to plug in the FM-1, turn it up, save presets they want to keep (flashing can lose
   them), close the Octo-Vave tab and stay nearby. Then run `doctor`: it flashes nothing. The first
   time, Chrome asks for MIDI access and the user has to click Allow, so tell them beforehand.
3. For each firmware:
   1. `test <id> [--asset NAME]`, in the background with no short timeout (about 4 minutes).
   2. Tell the user what the smoke test found and what is new in the release notes, then ask them to
      play it and say clean, issues or failed, and what they checked. Silence in the smoke test isn't
      a failure: ChoralRoot ignores notes from a computer and is fine.
   3. `finish --result … --played "…" [--notes "…"]`, also in the background. Quote the user.
4. `submit` prints the filled-in validation reports, checks them the way the repository's workflow will,
   and sends nothing. Show them and ask before `submit --yes`: that files each report as a public issue,
   adds the `accepted` label, waits for the *Prepare validation record* workflow and opens the pull
   request it prepared. Pass your pull request attribution line with `--footer`. Never merge.
   - Firmware outside the top 30 leaderboard is refused by the workflow; its result stays local.
   - If the workflow says no, or it is cut off, fix the cause and run `submit --yes` again: it goes on
     from where it was, without a second report.
   - One pull request per firmware. If one conflicts after another was merged, remove and add the
     `accepted` label on its issue: the workflow rebuilds the branch from the new `main`.

## When it stops

- **MIDI port held by another program:** an Octo-Vave tab, M-UPGRADE or another MIDI editor.
- **The FM-1 didn't answer after an install:** if the message lists a port name that is the new
  firmware's, it is missing from `FM1_PORT` in `web/fm1flash.js`. Add it, run
  `python tools/fm1_site.py --write` for the homepage copy, then `revert`.
- **Update mode (`ota-…`) or a cut-off write:** `revert` finishes it with stock.
- **The update loader shows up in Windows without a MIDI port:** seen once, after Tessera. Restarting
  the Windows MIDI service (`midisrv`, needs an administrator) and Chrome fixed it. Ask first.
- **Nothing answers at all:** the user holds OCT- while switching on, then `revert`.
