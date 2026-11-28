<p align="center">
  <img src="docs/img/octo-hero.svg" width="180" alt="Octo-Vave: an orange octopus">
</p>

<h1 align="center">Octo-Vave</h1>

<p align="center"><i>by Artificial Music</i></p>

<p align="center">
  <b>Every free firmware for the M-VAVE FM-1, in one place: found, ranked, downloaded, checked, and played.</b><br>
  Look for the orange octopus <img src="docs/img/octo.svg" height="16" alt="orange octopus">: tested on a real FM-1.<br>
  <a href="https://amacias.github.io/octo-vave/"><b>Homepage</b></a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="https://github.com/amacias/octo-vave/issues/new?template=validation-report.yml">Report a validation</a>
</p>

<p align="center">
  <img src="docs/img/firmware.jpg" alt="The Octo-Vave Firmware page: official cards, safety tips and the octopus legend">
</p>

## <img src="docs/img/octo.svg" height="24" alt=""> Quick start

**Windows:** [download the installer](https://github.com/amacias/octo-vave/releases/latest/download/Octo-Vave-win64.msi)
([release notes and SHA256](https://github.com/amacias/octo-vave/releases/latest)), double-click it, then open
**Octo-Vave** from the Start menu or the desktop. No Python, no administrator prompt. The installer isn't
code-signed yet, so Windows may say *Windows protected your PC*: click **More info**, then **Run anyway**.
Then continue at step 4.

**From source (macOS, Linux, or Windows without the installer):**

1. **Get Python 3.** That's all: Octo-Vave uses the standard library only. Nothing to `pip install`.
2. **Get Octo-Vave.** `git clone` this repository, or use the green **Code** button → **Download ZIP** and unzip it.
3. **Run it.**
   ```
   python server.py        # on Windows you can also double-click start.cmd
   ```
4. **Plug in the FM-1 over USB**, press **Connect** and allow MIDI + SysEx. The FM-1 is picked automatically.
5. You land on the **Firmware** page. Browse the cards, read the tags, and look for the
   <img src="docs/img/octo.svg" height="16" alt="orange octopus"> orange octopus.

## <img src="docs/img/octo.svg" height="24" alt=""> What is Octo-Vave?

The FM-1 is a tiny 6-operator FM synth, and its community has turned it into much more: groove
boxes, chord harps, a ReBirth-style 909/808/303, a self-playing ambient garden, a sampler that
records from your phone. Those projects live on different GitHub pages and web installers, each with
its own downloads, checksums and way back to stock.

Octo-Vave gathers them into one local web app:

- **Finds and ranks** every free FM-1 firmware: official, the community top 10 (by GitHub stars and
  downloads), free closed-source projects, and the next 20 under *Also popular*.
- **Tags every card** so you know what you're getting:
  an egg, cracked open for open source or whole for closed source;
  a green check when the release publishes a checksum;
  a blue first-aid cross when the project's installer can put stock firmware back;
  and, on the right of the same icon row, a bronze **OG** seal when a stock firmware version is needed first,
  plus how it installs: a globe for the **web** installer, a snake for a **Python** script, an **M** for M-UPGRADE.
- **Downloads into a local library** and verifies each file's SHA256 against what the project publishes.
- **Stamps validated firmware with an orange octopus** <img src="docs/img/octo.svg" height="16" alt="">
  after a hands-on session on a real FM-1: installed, played, and reverted to stock. The card shows
  the SHA256 of the exact file that was tested, so a copy downloaded anywhere else can be checked against it.
- **Plays and edits the FM-1** from the browser: a key bed modeled on the device, perform and FX
  controls, a full DX7-style voice editor, a patch library, MIDI tools, and a guided **Sound check**.

Everything runs on your computer: a small Python server on `127.0.0.1` and a page in your browser.
No account, no cloud. Octo-Vave flashes only validated firmware, only the exact tested file, and only when
you press **Install**; anything else goes through each project's own installer.

## <img src="docs/img/octo.svg" height="24" alt=""> The orange octopus

<img src="docs/img/octo.svg" height="20" alt="orange octopus"> **Orange is the stamp of validation.**
A firmware gets it only after someone has installed it on a real FM-1, played it, run the Sound check,
and reverted to stock (V16 since the V16 rebase, V15 before), with everything working. The colour tells you how it went:

| Octopus | Meaning |
|---|---|
| <img src="docs/img/octo.svg" height="20" alt="orange"> orange | Validated cleanly: install, play and revert all worked |
| purple | Validated with issues: it works, with a workaround described in the notes |
| red | Failed validation |
| grey | Validated before, but the project has a newer release that hasn't been tested yet |

**See every validated firmware, with an Install button for each, on the
[homepage's All Validated Firmware list](https://amacias.github.io/octo-vave/#validated).** The app shows
the same list at the bottom of its Firmware page. The records, with notes from each session, are in
[`firmware/validated.json`](firmware/validated.json). How a session runs: [VALIDATION.md](VALIDATION.md).

<p align="center">
  <img src="docs/img/closed-validated.jpg" alt="Free closed-source cards and the Validated firmware list">
</p>

## <img src="docs/img/octo.svg" height="24" alt=""> The firmware

The community top 10, ranked by ln(1 + stars) + ln(1 + downloads), with the tags and octopus on each card:

<p align="center">
  <img src="docs/img/top10.jpg" alt="Community top 10 firmware cards">
</p>

Up close: screen capture, author, docs and source links, the three tags, and the octopus.

<p align="center">
  <img src="docs/img/cards.png" width="720" alt="Felucca and SLOOP cards, both with an orange octopus">
</p>

### Gallery

Screens from each project (images belong to their projects; click through to each one):

<table>
<tr>
<td align="center" width="25%"><a href="https://www.m-vave.com/product?id=fm-1"><img src="web/img/fw/official.jpg" width="160" alt="Stock"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>Stock</b><br><sub>M-VAVE · factory 6-op FM, the way back</sub></td>
<td align="center" width="25%"><a href="https://github.com/m-vave/fm1_open"><img src="web/img/fw/fm1open.png" width="160" alt="FM-1 Open"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>FM-1 Open</b><br><sub>M-VAVE · official open firmware + workbench</sub></td>
<td align="center" width="25%"><a href="https://github.com/hugelton/Felucca"><img src="web/img/fw/felucca.png" width="160" alt="Felucca"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>Felucca</b><br><sub>hugelton · multi-engine synth the others build on</sub></td>
<td align="center" width="25%"><a href="https://github.com/isod89/sloop-fm1"><img src="web/img/fw/sloop.png" width="160" alt="SLOOP"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>SLOOP</b><br><sub>3dSam (isod89) · live 4-track groovebox</sub></td>
</tr>
<tr>
<td align="center"><a href="https://github.com/Quixotic7/ChoralRootFM1"><img src="web/img/fw/choralroot.png" width="160" alt="ChoralRoot"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>ChoralRoot</b><br><sub>Quixotic7 · Orchid-style chord instrument</sub></td>
<td align="center"><a href="https://github.com/charlesvestal/fm1-amb"><img src="web/img/fw/amb1.png" width="160" alt="AMB-1"></a><br><img src="docs/img/octo.svg" height="14" alt="validated"> <b>AMB-1</b><br><sub>Charles Vestal · self-playing generative ambient</sub></td>
<td align="center"><a href="https://github.com/charlesvestal/fm1-x0x"><img src="web/img/fw/x0x.png" width="160" alt="X0X"></a><br><b>X0X</b><br><sub>Charles Vestal · ReBirth-style 909/808/303 box</sub></td>
<td align="center"><a href="https://github.com/keremimo/melodee"><img src="web/img/fw/melodee.png" width="160" alt="Melodee"></a><br><b>Melodee</b><br><sub>keremimo · synth + sequencer with boot protection</sub></td>
</tr>
<tr>
<td align="center"><a href="https://github.com/charlesvestal/fm1-fomni"><img src="web/img/fw/fomni.png" width="160" alt="FoMni"></a><br><b>FoMni</b><br><sub>Charles Vestal · Omnichord-style chord harp</sub></td>
<td align="center"><a href="https://github.com/jasonpersinger/ghoulbox-fm1-dungeon-synth"><img src="web/img/fw/ghoulbox.png" width="160" alt="GHOULBOX"></a><br><b>GHOULBOX</b><br><sub>Jason Persinger · dungeon synth and dark ambient</sub></td>
<td align="center"><a href="https://github.com/zednaked/jangada"><img src="web/img/fw/jangada.png" width="160" alt="Jangada"></a><br><b>Jangada</b><br><sub>zednaked · superwave analog + mod matrix</sub></td>
<td align="center"><a href="https://github.com/illuminus5/skiff"><img src="web/img/fw/skiff.png" width="160" alt="Skiff"></a><br><b>Skiff</b><br><sub>illuminus5 · 6-track groovebox with p-locks</sub></td>
</tr>
<tr>
<td align="center"><a href="https://baudgirl.com/work/FM-1+VA"><img src="web/img/fw/fm1va.png" width="160" alt="FM-1+VA"></a><br><b>FM-1+VA</b><br><sub>Baud Girl · the first custom firmware: VA engine + 64-step sequencer (free, closed source)</sub></td>
<td align="center"><a href="https://beashoko.github.io/april-os/"><img src="web/img/fw/aprilos.png" width="160" alt="April OS"></a><br><b>April OS</b><br><sub>beashoko · SK-1-style sampler (free, closed source)</sub></td>
<td></td>
<td></td>
</tr>
</table>

Only free firmware is listed; paid packages never are. The ranking is refreshed with **Check for
updates**, so the top 10 on your screen may differ from this snapshot.

## <img src="docs/img/octo.svg" height="24" alt=""> Play it too

<p align="center">
  <img src="docs/img/home.jpg" alt="FM-1 Home: perform controls, quick FX and the FM-1 key bed">
</p>

**FM-1 Home** puts the synth on screen: voice and clock controls, quick FX toggles, a key bed that
mirrors the FM-1's own (play it from your computer keyboard), favorite patches, and a full DX7-style
voice editor whose notes are saved with each patch.

<p align="center">
  <img src="docs/img/sound-check.jpg" alt="Sound check: Run all tests, mode that follows the loaded firmware, and per-step answers">
</p>

**Sound check** proves by ear that the firmware on your FM-1 answers MIDI. Each step plays a short
test and you mark what you heard; **Run all tests** walks through them all. The mode follows the
firmware the FM-1 reports, and results are kept per firmware.

## <img src="docs/img/octo.svg" height="24" alt=""> Tabs in detail

| Tab | What it does |
|---|---|
| Firmware | The exploration hub, and the page the app opens on. An orange octopus is the stamp of validation (see above). The ranking comes from a nightly scan of the [awesome-fm-1](https://github.com/cicloid/awesome-fm-1) list and GitHub search, which ranks every free, open-source firmware with a `.fwsc` release by ln(1+stars) + ln(1+downloads): top 10 as cards, #11–#30 under **Also popular**. Official cards: Stock, FM-1 Open. Curated cards lead with a real screen capture from the project (`web/img/fw/`, credited in `catalog.json`); a project that enters the top 10 without a curated entry gets a card from its GitHub metadata with a placeholder screen and a *not curated yet* marker. The repository's nightly Action runs that scan with its own token and publishes the result, with every card's release list, as `docs/data/firmware.json`; **Check for updates** downloads that one file (no GitHub API, so no rate limit), and the header shows when it was published. Until then the app uses the copy it came with. The same scan refreshes `firmware/directory.json`, the leaderboard snapshot; `python tools/fm1_discover.py` runs the scan by hand. Free closed-source firmware (FM-1+VA, April OS) has no stars or downloads to rank by, so it gets its own curated, unranked section; FM-1+VA's versions and SHA256s are read from its install page, and FM-1 Open's from open.m-vave.com (M-VAVE publishes there before its GitHub mirror, with a SHA256SUMS file per release). Paid firmware is never listed. Each card carries two tags: an egg, cracked open for open source or whole for closed source, and a green check when the latest release publishes a checksum (grey = no or unknown, details in the tooltip). All of a card's icons sit in one row under its buttons: docs and source links, then those two tags. A grey octopus means *untested*: a newer release hasn't been tested yet. Every firmware's validation shows the stock it was tested on, at the right end of the card's icon row and on its All Validated Firmware line: a blue **V16** seal once it's rebased on stock V16, a pink **V15** seal until then (temporary, until everything is rebased). A version that failed on V16 has no Install button, even if it passed on V15 (FM-1+VA 102: installed from V16, its menus and presets are corrupted). A validated card shows the tested file's pinned SHA256 with a Copy button. Downloads go into `firmware/library/` with SHA256 checks; a downloaded card's button reads *Downloaded*, or *Validated* when a passing validation pins that file. Below the cards come **Also popular** and then **All Validated Firmware**: one line per firmware with its newest tested version, the same on the homepage; older tested versions stay in `validated.json`. Opening **More** on a card opens the other cards in its row too. **Install** on a card puts that firmware's newest validated file on the FM-1, going back to stock V16 first when needed (see Flashing below); without a passing validation it stays greyed out. **Installer** opens the project's own installer. |
| FM-1 Home | Everything FM-1 on one page. **Perform**: connection and logged firmware, voice program ◀▶, MIDI clock, Panic, and an **FX ▾** pull-down (six FX units, FX channel, Send all, Save to Patches). The **FM-1 key bed**: 27 pill keys F–G with the device's OP1–OP6 / PIT / GLO / MONO / POLY labels in black and teal, OCT− / OCT+ (or ← →; at octave 4 it spans F3–G5). **Favorite patches** below the key bed. The **Voice editor**: full DX7-layout SysEx editor (`F0 43 10 pp qq vv F7`), 6 operators, algorithm, feedback, LFO, pitch EG, name, operator on/off, `.syx` import/export, randomize, and **Notes** that are saved with the patch in Patches and come back when it is loaded. **About the FM-1** at the bottom: specs, MIDI implementation, things to try, firmware history, sources. Sections fold up; pick sections, theme and accent under **Customize**. |
| Patches | Firmware-aware patches in `data/patches/*.json` (schema v2): each records the firmware it was made for (`firmware: {id, version}`) and a `format`. The list shows both, filters by firmware (default: the one logged on the device), sorts or groups by firmware. Sending a patch made for another firmware asks for confirmation on the card; formats with no known transport can be stored but not sent. Star a patch to pin it on FM-1 Home; ✎ on a row edits its name and hashtags. Older patches load as stock patches and are upgraded when saved. Patches are personal data: `data/` is git-ignored, so they never go into the repository (back them up with Export / JSON or by copying `data/patches/`). |
| Play & MIDI | A plain MIDI I/O utility for the FM-1 under any firmware (the app only ever lists and uses the FM-1's ports, never other MIDI gear on the same hub): ports, note channel, SysEx spacing, controllers (mod, bend, aftertouch, sustain), Program Change with bank and any CC, a raw hex sender with Identity request, and a classic 3-octave keyboard (computer keys Z–M / Q–U). The **MIDI monitor** uses standard CC and SysEx manufacturer names, filters by type and exports the log as text. **CC discovery** shows each controller's standard name, last value and range; click a row to resend it. |
| Sound check | Guided listening tests with BEFORE/AFTER captions and Heard / Didn't hear / Not sure answers. **Stock M-VAVE** mode (8 steps) tests the stock map: FX CCs, SysEx voice editing, Program Change. **Generic MIDI** mode (11 steps) uses only standard MIDI, for community firmware: channel scan, velocity, sustain, mod wheel, bend, aftertouch, Program Change, clock sync, All Notes Off and a configurable CC probe. **Run all tests** plays every step in turn and waits for each answer. Auto mode follows the MIDI port: "FM-1 Midi" is stock, anything else ("Felucca", "AMB-1 FM-1", "USB-Midi") gets Generic; when the port shows stock but the log says otherwise (after a revert), Stock V15 is logged automatically. A manual mode lasts until the loaded firmware changes. A re-run greys out the earlier answer until a new one is clicked. Results are stored per mode and firmware in `data/settings.json`. |

## <img src="docs/img/octo.svg" height="24" alt=""> Validating firmware

A firmware card gets an octopus once that firmware has been **installed, run and reverted to
stock V16 on a real FM-1** (V15 for records from before the V16 rebase). If the project then publishes a newer stable release, the octopus stays
but turns grey until that release is retested. Testing happens hands-on, not in the app: follow
[VALIDATION.md](VALIDATION.md) and record the result with
`python tools/fm1_validate.py add … [--result clean|issues|failed]`, which writes
`firmware/validated.json` and pins the tested file's SHA256. The bottom of the Firmware page lists
every tested firmware under **All Validated Firmware** (its newest tested version), and each validated card shows the
pinned SHA256 of the file that was tested.

- **Grey flips automatically.** A nightly GitHub Action ([watch-releases.yml](.github/workflows/watch-releases.yml))
  runs `tools/fm1_watch.py`, which checks every validated firmware for a newer stable release and
  marks superseded records with `"supersededBy": "<version>"`. The app and the homepage show those
  octopuses grey until the new release is validated. Run it yourself with `python tools/fm1_watch.py`.
- **Newcomers get a catalogue issue.** When a firmware climbs into the top 10 without an entry in
  `firmware/catalog.json`, the same Action files one issue (label `catalogue`) with a draft entry
  filled in from GitHub, to finish from the project's docs (`tools/fm1_newcomers.py`). Until then its
  card says "not curated yet" and its validations can't go into `validated.json`. Closing the issue
  without adding it keeps it from being filed again.
- **The homepage shows the live Firmware page.** The same nightly Action runs `tools/fm1_site.py`, which
  runs the full ranking and release scan and publishes the Firmware page's data, without anything from
  your computer, to `docs/data/firmware.json`. The app's Check for updates downloads that same file.
  After a complete scan it also refreshes `firmware/directory.json`. The homepage draws it with the app's own card code: `web/fwcards.js`
  and `web/css/firmware.css`, copied to `docs/` with the firmware screens. After changing those, run
  `python tools/fm1_site.py --write`; CI's `--check` fails when the copies differ.
- **Anyone can contribute a validation** for M-VAVE's own firmware or one on the top 30 leaderboard. Open a
  [validation report](https://github.com/amacias/octo-vave/issues/new?template=validation-report.yml)
  (the app's Validate + Submit fills it in). When a maintainer labels it `accepted`, a workflow
  checks the file against its release and prepares the record on a branch; the maintainer opens,
  reviews and merges the pull request. CI runs `python tools/fm1_validate.py check` on every pull request. Details in [VALIDATION.md](VALIDATION.md#contributing-a-validation).

## <img src="docs/img/octo.svg" height="24" alt=""> Catalog data for other tools

`firmware/catalog.json` and `firmware/validated.json` are meant to be read by other tools too.
Both carry `"schema_version": 1`. Within a schema version, changes are additive only: new optional
fields may appear, existing fields keep their names, types and meaning. Anything else bumps
`schema_version`. Raw URLs on the `main` branch:

- `https://raw.githubusercontent.com/amacias/octo-vave/main/firmware/catalog.json`
- `https://raw.githubusercontent.com/amacias/octo-vave/main/firmware/validated.json`

Fields other tools can rely on:

| File | Field | Meaning |
|---|---|---|
| catalog | `firmware[].id`, `name`, `author`, `kind`, `source`, `links` | the firmware and where it comes from |
| catalog | `traits.source` | `"open"` or `"closed"` |
| catalog | `traits.revert` | `true` when the project's installer can put stock V15 back |
| catalog | `traits.requires_stock_version` | stock version needed on the FM-1 before installing (`"V15"`), or `null` for none |
| catalog | `traits.install_method` | list of `"web"`, `"python"`, `"m-upgrade"` |
| validated | `validations[].id`, `version`, `file`, `sha256`, `date` | the exact file that was tested |
| validated | `validations[].result` | `"clean"`, `"issues"` or `"failed"` |
| validated | `validations[].steps` | `install`, `run`, `revert` as true/false |
| validated | `validations[].supersededBy` | set when a newer stable release exists (grey octopus: "untested") |
| validated | `validations[].stock` | the stock version the test installed from and reverted to, e.g. `"V16"` (the baseline since the V16 rebase); left out = `"V15"`. A firmware version can have one record per stock |
| validated | `validations[].method` | `"manual"` for a hands-on test reported by an FM-1 owner (the app's Validate and Submit, or a validation report); left out for records from validation sessions |

`python tools/fm1_validate.py check` validates both files.

## <img src="docs/img/octo.svg" height="24" alt=""> Flashing: what Octo-Vave does and doesn't do

Octo-Vave **downloads and organizes** firmware files, and it **installs validated firmware** when you
press **Install** on a firmware card or in the All Validated Firmware list:

- **Validated only.** An orange or purple octopus (a purple one shows its issues before you start),
  never a red one. The firmware's newest passing validation is what gets installed: if a newer
  release hasn't been tested yet, the button names the tested version (*Install v2.8.1*).
- **The exact tested file.** It's read from the library (downloaded first if needed) and checked
  against the SHA256 pinned in `validated.json`; any other file is refused.
- **Always through stock V16.** If the FM-1 doesn't report stock V16 (`FM-1_016`), one click installs
  stock V16 first, checks that the FM-1 reports it, then installs the firmware you picked. That's
  about 5 minutes instead of 2 to 3. Stock itself (V16, or V15 from its line in the list) installs
  in one step; going from V16 back to V15 garbles presets, and the dialog warns about it. The
  route was V15 until the V16 rebase. The reasons:
  - Validation tests stock → firmware → stock, never one firmware installed over another.
  - Several firmware install the same identity, which the FM-1 refuses as an update to the version
    it already runs: SLOOP, GHOULBOX and Hortator are all `FM-1_900`, and both ChoralRoot releases
    are `FM-1_920`.
  - If the FM-1 is left in update mode, it finishes with stock first.
- **Nothing runs on its own.** It installs only when you click, one firmware at a time, with the
  page open. It speaks the FM-1's own update protocol over Web MIDI SysEx (`web/fm1flash.js`,
  written from FM-1-RE's notes).
- **The homepage** has the same Install button on its Validated list, but it installs over stock
  only. On any other firmware it asks you to install Stock V16 first.

Everything else goes through the project's own tools:

- **Firmware not validated yet:** each project's web installer (Chrome/Edge over USB). Melodee and TransitFM1
  add interrupted-write protection; TransitFM1 is meant as a stop between firmwares.
- **FM-1 Open:** its Workbench page, which flashes itself and has its own *Restore original V15*.
- **Without the app:** M-UPGRADE (download `M-UPGRADE.zip` from the Official card) with `FM-1.fwsc` (M-VAVE's link now serves V16).

Windows MIDI ports are exclusive. Press **Release MIDI port** (Play & MIDI tab) or close the
Octo-Vave tab before running an installer or M-UPGRADE. USB rescue: hold **OCT−** while switching on.
Octo-Vave's Install logs what it puts on the device by itself. After flashing any other way,
log it under **On the device** so Octo-Vave knows what's running. The Voice editor and FX on
FM-1 Home only target the stock firmware, and a banner warns you otherwise.

Flashing firmware is at your own risk. Keep USB and power connected while flashing, and keep the
stock V16 file and M-UPGRADE at hand as the way back.

## <img src="docs/img/octo.svg" height="24" alt=""> Patch formats

Patch formats live in `firmware/formats/<firmwareId>.json`: how a patch is sent (DX7 SysEx, CC list,
parameters at CC / NRPN / SysEx addresses, raw SysEx, or not yet) and its known parameters, each
marked `confirmed` / `discovered` / `unknown`. Supporting a newly tested firmware is a new file, no
code change; see `firmware/formats/_example.json`. `official.json` describes the stock DX7 voice +
FX patch, and `midi-cc.json` captures CCs, SysEx and a program number for any firmware.
`GET /api/formats` serves the registry.

## <img src="docs/img/octo.svg" height="24" alt=""> Configuration

- `FM1_PORT`: the local port (default 8765).
- Check for updates downloads plain files from this repository, not the GitHub API. Only the scan tools
  (`tools/fm1_discover.py`, `tools/fm1_site.py --refresh`) use the API: anonymous (60 requests/hour)
  unless `GITHUB_TOKEN` is set, or `FM1_USE_GH=1` to use your GitHub CLI login.
- Developed and tested on Windows 11 with Chrome.

### Windows installer (MSI)

`python tools/build_msi.py --test` builds `dist/Octo-Vave-<version>-win64.msi` and tests it
(install, run, check, uninstall); `--publish` then puts it on a GitHub release as
`Octo-Vave-win64.msi`, the name the README and homepage download links use. The MSI bundles Python,
the server and the app, so nothing else needs installing: it installs per user without an
administrator prompt, adds Start menu and desktop shortcuts, and runs the app at the same address,
http://127.0.0.1:8765/. The installed app keeps its data in `%LOCALAPPDATA%\Octo-Vave`. At start
and on **Check for updates** it fetches this repository's current `validated.json`, `catalog.json`
and `directory.json`, and the nightly `docs/data/firmware.json` (into `data/live/`), so new validations
and rankings reach it without a new installer; offline,
it uses the copies it was built with. The recipe is `packaging/setup_msi.py` (cx_Freeze, Python 3.12);
in Claude Code, the `build-msi` skill runs the whole procedure.

## <img src="docs/img/octo.svg" height="24" alt=""> Layout

```
server.py               local server + JSON API (127.0.0.1 only, origin-checked)
start.cmd               Windows launcher
web/                    the app (index.html, app.js, dx7.js, fm1keys.js, fwcards.js, style.css, css/<feature>.css)
web/img/fw/             firmware screen captures (credited in catalog.json)
docs/                   homepage (GitHub Pages: index.html), its firmware data (data/) and copies
                        of the card code and styles (js/, css/, img/fw/), README images (img/)
.github/                workflows (nightly release watch, record checks), issue and PR templates
firmware/catalog.json   curated firmware cards + discovery settings
firmware/formats/       patch format registry (one file per firmware)
firmware/validated.json validated firmware records (the octopus)
firmware/library/       downloaded firmware files (per id/version, not committed)
data/                   settings, patches, firmware state, discovery/release caches (not committed)
tools/fm1_test.py       interactive command-line MIDI tester
tools/fm1_validate.py   record firmware validations (firmware/validated.json)
tools/fm1_discover.py   run firmware discovery from the command line
tools/fm1_watch.py      grey out validations superseded by new releases (nightly Action)
tools/fm1_newcomers.py  draft a catalogue issue for top-10 firmware without a catalog entry (nightly Action)
tools/fm1_site.py       publish the Firmware page's data and card code to the homepage (nightly Action)
tools/build_msi.py      build and test the Windows installer (dist/, build/ not committed)
packaging/              installer recipe (setup_msi.py) and app icon (octo.ico, from make_icon.py)
.claude/skills/         Claude Code skills for this project (build-msi)
```

## <img src="docs/img/octo.svg" height="24" alt=""> Notes

- The FM-1 doesn't send its current voice back over MIDI, so the voice editor starts from INIT, an
  import or a saved patch, and shows what was last sent. Save on the device to keep edits there.
- The DX7 parameter map comes from the official MIDI guide's SysEx description (0–155). The `.syx` import
  uses the standard DX7 VCED/VMEM formats.

## <img src="docs/img/octo.svg" height="24" alt=""> Credits

Every firmware here is the work of its authors: M-VAVE, hugelton, 3dSam (isod89), Charles Vestal,
keremimo, Quixotic7, Jason Persinger, zednaked, illuminus5, Baud Girl and beashoko. Screen captures
in `web/img/fw/` come from each project's own pages and remain theirs; the source of each is
listed in [`firmware/catalog.json`](firmware/catalog.json). Firmware files are never included in
this repository: Octo-Vave downloads them from each project. Discovery starts from the community's
[awesome-fm-1](https://github.com/cicloid/awesome-fm-1) list.

Octo-Vave is an independent project, not affiliated with or endorsed by M-VAVE.

## <img src="docs/img/octo.svg" height="24" alt=""> License

Octo-Vave's own code and docs are released under the [MIT License](LICENSE). The license doesn't
cover the firmware projects or their screen captures in `web/img/fw/`, which stay under their
authors' terms.

<p align="center"><img src="docs/img/octo.svg" width="48" alt=""><br><sub>Octo-Vave · by Artificial Music</sub></p>
