# Developing Octo-Vave

Octo-Vave is a small Python server (`server.py`, standard library only, `127.0.0.1`) and a web app
(`web/`). Run it with `python server.py`; `FM1_PORT` changes the port (default 8765). Developed and
tested on Windows 11 with Chrome.

## Firmware list

- **Ranking.** A nightly scan of the [awesome-fm-1](https://github.com/cicloid/awesome-fm-1) list and
  GitHub search ranks every free, open-source firmware with a `.fwsc` release by
  ln(1 + stars) + ln(1 + downloads): top 10 as cards, #11–#30 under *Also popular*. Closed-source
  firmware isn't listed, except FM-1+VA (`"original": true` in the catalog), shown with the originals.
  Paid firmware is never listed. `python tools/fm1_discover.py` runs the scan by hand.
- **Curated cards** lead with a real screen capture (`web/img/fw/`, credited in `catalog.json`). A
  project that enters the top 10 without a catalog entry gets a card from its GitHub metadata, marked
  *not curated yet*.
- **Releases.** FM-1+VA's versions and SHA256s are read from its install page, FM-1 Open's from
  open.m-vave.com (SHA256SUMS per release), everything else from GitHub releases.
- **Check for updates** downloads one file, `docs/data/firmware.json`, published by the nightly Action
  (no GitHub API from the app, so no rate limit). Until then the app uses the copy it came with.
- **Downloads** go into `firmware/library/` (installed app: `%LOCALAPPDATA%\Octo-Vave`) with SHA256 checks.

## Validation records

A validation is a hands-on session on a real FM-1: install, run, revert to stock V16 (V15 for records
from before the V16 rebase). [VALIDATION.md](VALIDATION.md) describes it. Results go into
`firmware/validated.json` with `python tools/fm1_validate.py add … [--result clean|issues|failed]`,
which pins the tested file's SHA256. In the app, saving a validation opens the
[validation report](https://github.com/amacias/octo-vave/issues/new?template=validation-report.yml)
form filled in; when a maintainer labels a report `accepted`, a workflow checks the file against its
release and prepares the record on a branch for review.

A version that failed on V16 gets no Install Stable, even if it passed on V15 (FM-1+VA 102).

## Automation

The nightly Action ([watch-releases.yml](.github/workflows/watch-releases.yml)):

- `tools/fm1_watch.py` marks validations superseded by a newer stable release (`"supersededBy"`):
  their octopus turns grey and Install Latest appears.
- `tools/fm1_site.py --refresh --write` runs the full ranking and release scan and publishes
  `docs/data/firmware.json` for the homepage and the app; after a complete scan it also refreshes
  `firmware/directory.json`, the offline leaderboard.
- `tools/fm1_newcomers.py` files one issue (label `catalogue`) for each top-10 firmware without a
  catalog entry, with a draft entry from GitHub. Closing it without adding it keeps it from being filed again.

CI ([check-records.yml](.github/workflows/check-records.yml)) runs `python tools/fm1_validate.py check`
and `python tools/fm1_site.py --check` on every pull request.

## Homepage

`docs/` is the GitHub Pages site. It draws the firmware with the app's own card code: `web/fwcards.js`,
`web/fm1flash.js` and `web/css/firmware.css` are copied to `docs/js/` and `docs/css/`, and the firmware
screens to `docs/img/fw/`. After changing them, copy them over; `fm1_site.py --check` fails when the
copies differ. On the homepage, Install Stable installs over stock only, and Install Latest installs an
untested release after a warning.

## Installing firmware

Install speaks the FM-1's own update protocol over Web MIDI SysEx (`web/fm1flash.js`, written from
FM-1-RE's notes). It installs only when you click, one firmware at a time:

- Only a passing validation's exact file, read from the library and checked against the SHA256 in
  `validated.json`. Install Latest installs the newest release only as part of a validation.
- Always by way of stock V16: if the FM-1 doesn't report `FM-1_016`, stock V16 goes on first (about
  5 minutes instead of 2 to 3). Validation tests stock → firmware → stock, and several firmware share
  an identity the FM-1 refuses as an update (SLOOP, GHOULBOX and Hortator are all `FM-1_900`).
  Going from V16 back to V15 garbles presets, and the dialog warns about it.

`tools/fm1_autotest.py` is the exception: it flashes releases nobody has validated yet, for testing. Only
the ones its user picks for that run, checked by SHA256, one at a time, each from stock and back to
stock, with someone at the FM-1. Never unattended.

Everything else goes through each project's own installer, or M-UPGRADE with `FM-1.fwsc`. After
flashing another way, log it under **On the device** on the Firmware tab.

## Data for other tools

`firmware/catalog.json` and `firmware/validated.json` carry `"schema_version": 1`. Within a schema
version, changes are additive only. Raw URLs:

- `https://raw.githubusercontent.com/amacias/octo-vave/main/firmware/catalog.json`
- `https://raw.githubusercontent.com/amacias/octo-vave/main/firmware/validated.json`

| File | Field | Meaning |
|---|---|---|
| catalog | `firmware[].id`, `name`, `author`, `kind`, `source`, `links` | the firmware and where it comes from |
| catalog | `original` | `true` for community firmware shown with the originals (FM-1+VA) |
| catalog | `traits.source` | `"open"` or `"closed"` |
| catalog | `traits.revert` | `true` when the project's installer can put stock back |
| catalog | `traits.requires_stock_version` | stock version needed before installing (`"V15"`), or `null` |
| catalog | `traits.install_method` | list of `"web"`, `"python"`, `"m-upgrade"` |
| validated | `validations[].id`, `version`, `file`, `sha256`, `date` | the exact file that was tested |
| validated | `validations[].result` | `"clean"`, `"issues"` or `"failed"` |
| validated | `validations[].steps` | `install`, `run`, `revert` as true/false |
| validated | `validations[].supersededBy` | set when a newer stable release exists |
| validated | `validations[].stock` | the stock the test installed from and reverted to, e.g. `"V16"`; left out = `"V15"` |
| validated | `validations[].method` | `"manual"` for a test reported from the app or a validation report |

## Patch formats

`firmware/formats/<firmwareId>.json` describes how a patch is sent (DX7 SysEx, CC list, CC / NRPN /
SysEx parameters, raw SysEx, or not yet) and its known parameters. A newly tested firmware needs a new
file, no code change; see `firmware/formats/_example.json`. `GET /api/formats` serves the registry.
Patches live in `data/patches/` (git-ignored) and record the firmware they were made for.

The FM-1 doesn't send its current voice back over MIDI, so the voice editor starts from INIT, an import
or a saved patch. The DX7 parameter map comes from the official MIDI guide (0–155); `.syx` import uses
the standard VCED/VMEM formats.

## GitHub API

Only the scan tools (`tools/fm1_discover.py`, `tools/fm1_site.py --refresh`) use the GitHub API:
anonymous (60 requests/hour) unless `GITHUB_TOKEN` is set, or `FM1_USE_GH=1` to use your GitHub CLI login.

## Windows installer (MSI)

`python tools/build_msi.py --test` builds `dist/Octo-Vave-<version>-win64.msi` (cx_Freeze, Python 3.12;
recipe in `packaging/setup_msi.py`) and tests it: install, run, check, uninstall. `--publish` puts it on
a GitHub release as `Octo-Vave-win64.msi`, the name the download links use. The installed app keeps its
data in `%LOCALAPPDATA%\Octo-Vave` and fetches the current catalog, validations and firmware list at
start and on Check for updates. In Claude Code, the `build-msi` skill runs the whole procedure.

## Layout

```
server.py               local server + JSON API (127.0.0.1 only, origin-checked)
start.cmd               Windows launcher
web/                    the app (index.html, app.js, dx7.js, fm1keys.js, fwcards.js, style.css, css/)
web/img/fw/             firmware screen captures (credited in catalog.json)
docs/                   homepage (GitHub Pages), its firmware data (data/), copies of the card code
                        and styles (js/, css/, img/fw/), README images (img/)
.github/                workflows (nightly release watch, record checks), issue and PR templates
firmware/catalog.json   curated firmware cards + discovery settings
firmware/formats/       patch format registry (one file per firmware)
firmware/validated.json validation records (the octopus)
firmware/library/       downloaded firmware files (not committed)
data/                   settings, patches, firmware state, caches (not committed)
tools/fm1_test.py       interactive command-line MIDI tester
tools/fm1_autotest.py   test new releases on a real FM-1 and submit the results (flash page: autotest.html)
tools/fm1_validate.py   record and check firmware validations
tools/fm1_discover.py   run firmware discovery from the command line
tools/fm1_watch.py      grey out validations superseded by new releases (nightly)
tools/fm1_newcomers.py  catalogue issues for uncatalogued top-10 firmware (nightly)
tools/fm1_site.py       publish the firmware list to the homepage (nightly)
tools/build_msi.py      build, test and publish the Windows installer
packaging/              installer recipe (setup_msi.py) and app icon
.claude/skills/         Claude Code skills for this project (build-msi, test-firmware)
```
