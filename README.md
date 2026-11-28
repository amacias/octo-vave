<p align="center">
  <img src="docs/img/octo-hero.svg" width="160" alt="Octo-Vave: an orange octopus">
</p>

<h1 align="center">Octo-Vave</h1>

<p align="center">
  <b>Every free firmware for the M-VAVE FM-1: find it, install it, play it.</b><br>
  <a href="https://github.com/amacias/octo-vave/releases/latest/download/Octo-Vave-win64.msi"><b>Download for Windows</b></a> ·
  <a href="https://amacias.github.io/octo-vave/">Homepage</a> ·
  <a href="https://github.com/amacias/octo-vave/issues/new?template=validation-report.yml">Report a validation</a>
</p>

<p align="center">
  <img src="docs/img/firmware.jpg" alt="The Octo-Vave Firmware page: Originals and the Top 10 firmware cards">
</p>

## <img src="docs/img/octo.svg" height="24" alt=""> Install

**Windows:** [download `Octo-Vave-win64.msi`](https://github.com/amacias/octo-vave/releases/latest/download/Octo-Vave-win64.msi),
double-click it, open **Octo-Vave** from the Start menu. If Windows says *Windows protected your PC*:
**More info** → **Run anyway** (the installer isn't code-signed yet).

<a id="run-from-source"></a>
**macOS / Linux:** with Python 3 (nothing to `pip install`):

```
git clone https://github.com/amacias/octo-vave && cd octo-vave
python server.py
```

Then plug in the FM-1 over USB, press **Connect** and allow MIDI + SysEx. Use Chrome or Edge.

## <img src="docs/img/octo.svg" height="24" alt=""> Firmware

| | |
|---|---|
| **Originals** | M-VAVE's Stock and FM-1 Open, and FM-1+VA by Baud Girl, the first custom firmware |
| **Top 10** | Open-source firmware ranked by GitHub stars and downloads |
| **Also popular** | #11–#30 |
| **Validated** | Every firmware tested on a real FM-1 |

| Button | |
|---|---|
| **Install Stable** | The validated version |
| **Install Latest** | A newer release nobody has validated yet: installing it walks you through validating it |

| Octopus | |
|---|---|
| <img src="docs/img/octo.svg" height="18" alt="orange"> orange | Validated |
| purple | Validated, with issues (see its notes) |
| red | Failed |
| grey | Newer release not validated yet |

<p align="center">
  <img src="docs/img/validated.jpg" alt="The Validated list: name and version, test date, description, Install Latest and Install Stable">
</p>

## <img src="docs/img/octo.svg" height="24" alt=""> Play

<p align="center">
  <img src="docs/img/home.jpg" alt="FM-1 Home: perform controls, quick FX and the FM-1 key bed">
</p>

| Tab | |
|---|---|
| **FM-1 Home** | Key bed, perform controls, FX and a DX7-style voice editor |
| **Patches** | Your patch library, per firmware |
| **Play & MIDI** | MIDI monitor, controllers and a raw SysEx sender |
| **Sound check** | Guided listening tests that the firmware answers MIDI |

## <img src="docs/img/octo.svg" height="24" alt=""> Safety

- Octo-Vave installs only validated firmware, only the exact tested file (checked by SHA256), and always by way of stock V16.
- Keep USB and power connected while installing.
- Windows MIDI ports are exclusive: close the Octo-Vave tab (or **Release MIDI port** in Play & MIDI) before using another installer or M-UPGRADE.
- USB rescue: hold **OCT−** while switching on.
- Flashing firmware is at your own risk.

## <img src="docs/img/octo.svg" height="24" alt=""> Contribute

- **Validate a firmware:** Install Latest in the app, follow the steps, save. The report form opens filled in. How a session runs: [VALIDATION.md](VALIDATION.md).
- **Developers:** data files, tools, automation and the installer build are in [DEVELOPING.md](DEVELOPING.md).

## <img src="docs/img/octo.svg" height="24" alt=""> Credits

Every firmware here is the work of its authors. Screen captures in `web/img/fw/` come from each project
and remain theirs (sources in [`firmware/catalog.json`](firmware/catalog.json)). Firmware files are never
stored here: Octo-Vave downloads them from each project. Discovery starts from the community's
[awesome-fm-1](https://github.com/cicloid/awesome-fm-1) list.

Octo-Vave is an independent project, not affiliated with or endorsed by M-VAVE.

## <img src="docs/img/octo.svg" height="24" alt=""> License

[MIT](LICENSE) for Octo-Vave's own code and docs. The firmware projects and their screen captures stay
under their authors' terms.

<p align="center"><img src="docs/img/octo.svg" width="48" alt=""><br><sub>Octo-Vave · by Artificial Music</sub></p>
