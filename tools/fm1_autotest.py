#!/usr/bin/env python3
"""Test new firmware releases on a real FM-1, one at a time, and submit the results.

    python tools/fm1_autotest.py                 interactive: pick releases, test, submit

For each firmware: check that the FM-1 runs stock, download the release and check its SHA256,
flash it, run a smoke test (identity, MIDI, sound), ask you to play it, put stock back, check stock.
You decide the outcome: a smoke test can't see the screen or press keys and knobs.
Stay near the FM-1 while it runs. It stops at the first thing that isn't as expected.

The same steps one by one (the /test-firmware skill uses these):
    list [--all] [--json]        newest stable releases without a record on the current stock
    doctor                       check Chrome, MIDI and sound without flashing anything
    test <id> [--asset NAME]     download, flash, smoke test; leaves the firmware on the FM-1 to play
    finish --result clean|issues|failed --played "what you checked" [--notes "..."]
                                 put stock back, check it, keep the result
    revert                       put stock back (also finishes a cut-off write)
    smoke                        smoke test whatever is installed (during a test: replaces its result)
    status                       the open test and the results not merged yet
    drop <id>                    forget a result
    submit [--yes]               show and check the validation reports; with --yes file them, accept them
                                 and open the pull requests the repository's workflow prepares

Flashing runs web/fm1flash.js (the app's flasher) in a Chrome window with its own profile.
Needs Windows, Chrome, git, gh and: pip install numpy sounddevice
Sound is analysed in memory and never saved. Results wait in data/autotest/ until submitted.
"""
import argparse
import datetime
import hashlib
import json
import os
import queue
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import server  # noqa: E402  (release lists and checked downloads, shared with the app)
from fm1_validate import PRIVATE  # noqa: E402
from fm1_watch import ver_key  # noqa: E402

WORK = ROOT / "data" / "autotest"
STATE = WORK / "state.json"
PORT = 8766  # fixed, so Chrome remembers the MIDI permission
REPO = "amacias/octo-vave"
FLASH_JS = (ROOT / "web" / "fm1flash.js").read_text(encoding="utf-8")
_base = re.search(r'BASELINE = \{ id: "official", version: "(V\d+)", identity: "([^"]+)" \}',
                  (ROOT / "web" / "fwcards.js").read_text(encoding="utf-8"))
STOCK, STOCK_ID = _base.groups()  # the app's baseline: "V16", "FM-1_016"
FM1_PORT = re.compile(re.search(r"FM1_PORT = /(.+)/i;", FLASH_JS).group(1), re.I)
FM1_NAMED = re.compile(re.search(r"FM1_NAMED = /(.+)/i;", FLASH_JS).group(1), re.I)
CHANNELS = (1, 2, 3, 10)
LOCAL_ONLY = "[not in the top 30: can't be submitted]"


class Stop(Exception):
    """Something isn't as expected: nothing more is flashed."""


def say(text=""):
    print(text, flush=True)


def action(*lines):
    """A request to the person at the FM-1, set apart from the progress output."""
    say("\n" + "=" * 64 + "\n  ACTION FOR YOU")
    for i, line in enumerate(lines, 1):
        say(f"  {i}. {line}")
    say("=" * 64 + "\n")


def git(*args, cwd=ROOT):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8")
    if r.returncode:
        raise Stop(f"git {args[0]} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout


def load_state():
    return server.read_json(STATE, {"current": None, "results": []})


def save_state(st):
    WORK.mkdir(parents=True, exist_ok=True)
    server.write_json(STATE, st)


# ---------------------------------------------------------------- releases

def refresh():
    """Last night's release list and the merged records, both from origin/main."""
    git("fetch", "--quiet", "origin", "main")
    data = git("show", "origin/main:docs/data/firmware.json")
    if not server._published_ok(json.loads(data)):
        raise Stop("The published firmware list has a format this script doesn't read; update your checkout.")
    server.LIVE.mkdir(parents=True, exist_ok=True)
    server.PUBLISHED_LIVE.write_text(data, encoding="utf-8", newline="\n")
    st = load_state()  # results that are merged by now are done
    merged = {(v["id"], v["version"], v.get("sha256"), v.get("stock"), v.get("date")) for v in merged_records()}
    keep = [r for r in st["results"] if (r["id"], r["version"], r["sha256"], STOCK, r["date"]) not in merged]
    if len(keep) != len(st["results"]):
        st["results"] = keep
        save_state(st)


def merged_records():
    return json.loads(git("show", "origin/main:firmware/validated.json"))["validations"]


def ranks():
    """Leaderboard rank by firmware id (the homepage's top 30)."""
    return {p["id"]: p["rank"] for p in server.firmware_view()["ranked"][:server.TOP_LIST] if p.get("id")}


def submittable(fid, rank):
    """Reports are only accepted for M-VAVE's own firmware and the top 30."""
    return fid in rank or (server.catalog_entry(fid) or {}).get("kind") != "community"


def to_submit(st):
    """Results without a pull request. One outside the top 30 stays saved and out of the way: it isn't
    listed for testing again, and it can be submitted if the firmware makes the leaderboard."""
    rank = ranks()
    return [r for r in st["results"] if not r.get("pr") and submittable(r["id"], rank)]


def candidates(everything=False):
    """The newest stable release of each catalogued firmware that has no record on this stock, by
    leaderboard rank (the homepage's), then the unranked ones. Leaves out versions already tested on
    an older stock, unless `everything`."""
    done = load_state()["results"]
    records = merged_records()
    view = server.firmware_view()
    sources = view["releases"].get("sources", {})
    rank = ranks()
    out = []
    for fw in server.catalog()["firmware"]:
        if fw["id"] == "official":
            continue
        rel = next((r for r in sources.get(fw["id"], {}).get("releases", []) if not r.get("prerelease")), None)
        files = [a["name"] for a in (rel or {}).get("assets", []) if a["name"].lower().endswith(".fwsc")]
        if not files:
            continue  # nothing this can flash (FM-1 Open ships as a Workbench page)
        same = [v for v in records if v["id"] == fw["id"] and ver_key(v["version"]) == ver_key(rel["version"])]
        if any((v.get("stock") or "V15") == STOCK for v in same) or (same and not everything):
            continue
        if any(r["id"] == fw["id"] and ver_key(r["version"]) == ver_key(rel["version"]) for r in done):
            continue
        out.append({"rank": rank.get(fw["id"]), "id": fw["id"], "name": fw["name"], "version": rel["version"], "date": rel.get("date"),
                    "files": files, "notes": rel.get("url"), "why": f"tested on {same[0].get('stock') or 'V15'} only" if same else "not tested",
                    "submittable": submittable(fw["id"], rank)})
    return sorted(out, key=lambda c: (c["rank"] or 999, c["id"]))


def find_candidate(fid):
    """Also accepts a release that already has a record, for a retest."""
    fw = server.catalog_entry(fid)
    if not fw or fid == "official":
        raise Stop(f"{fid!r} isn't a community firmware in the catalogue; see: list")
    rels = server.firmware_view()["releases"].get("sources", {}).get(fid, {}).get("releases", [])
    rel = next((r for r in rels if not r.get("prerelease")), None)
    files = [a["name"] for a in (rel or {}).get("assets", []) if a["name"].lower().endswith(".fwsc")]
    if not files:
        raise Stop(f"{fid} has no stable release with a .fwsc file.")
    return {"id": fid, "name": fw["name"], "version": rel["version"], "files": files, "notes": rel.get("url")}


def download(c, asset=None):
    if asset is None and len(c["files"]) > 1:
        raise Stop(f"{c['name']} {c['version']} has several files; pick one with --asset: {', '.join(c['files'])}")
    asset = asset or c["files"][0]
    if asset not in c["files"]:
        raise Stop(f"{asset} isn't in {c['name']} {c['version']}: {', '.join(c['files'])}")
    try:
        meta = server.download_asset(c["id"], c["version"], asset)
    except (OSError, ValueError) as e:
        raise Stop(f"Couldn't download {asset}: {e}")
    say(f"  {asset}: {meta['size']:,} bytes, sha256 {meta['sha256'][:12]}… "
        + ("matches the published checksum" if meta["verified"] else "(the project publishes no checksum)"))
    return meta


def stock_file():
    """The stock file pinned by its validation record, from the library: the way back."""
    pin = next((v for v in merged_records() if v["id"] == "official" and v["version"] == STOCK
                and v.get("result") == "clean"), None)
    if not pin:
        raise Stop(f"No clean record pins stock {STOCK}.")
    for m in server.local_library().get("official", []):
        p = server.HOME / m["path"]
        if m["sha256"] == pin["sha256"] and server.sha256_file(p) == pin["sha256"]:
            return p, pin["sha256"]
    raise Stop(f"The validated stock {STOCK} file ({pin['file']}, sha256 {pin['sha256'][:12]}…) isn't in "
               f"firmware/library. Download Stock in the app run from this folder, then try again.")


# ---------------------------------------------------------------- flashing (Chrome + web/fm1flash.js)

def chrome_path():
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        p = Path(os.environ.get(base, "")) / "Google/Chrome/Application/chrome.exe"
        if p.is_file():
            return str(p)
    raise Stop("Chrome isn't installed (it does the flashing over Web MIDI).")


def browser_job(job, path=None):
    """Run one job in tools/autotest.html and return its result."""
    token = secrets.token_urlsafe(16)
    events, taken = queue.Queue(), threading.Event()
    files = {"/": (ROOT / "tools" / "autotest.html", "text/html"),
             "/fm1flash.js": (ROOT / "web" / "fm1flash.js", "text/javascript"),
             "/fwcards.js": (ROOT / "web" / "fwcards.js", "text/javascript")}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, body=b"", kind="application/json", status=200):
            self.send_response(status)
            self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text") else ""))
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def allowed(self, url):
            return (self.headers.get("Host") == f"127.0.0.1:{PORT}"
                    and secrets.compare_digest(parse_qs(url.query).get("t", [""])[0], token))

        def do_GET(self):
            url = urlparse(self.path)
            if url.path in files and self.headers.get("Host") == f"127.0.0.1:{PORT}":
                f, kind = files[url.path]
                return self.reply(f.read_bytes(), kind)
            if not self.allowed(url):
                return self.reply(status=403)
            if url.path == "/job" and not taken.is_set():
                taken.set()
                return self.reply(json.dumps(job).encode())
            if url.path == "/file" and path:
                return self.reply(path.read_bytes(), "application/octet-stream")
            self.reply(status=409)

        def do_POST(self):
            if not self.allowed(urlparse(self.path)):
                return self.reply(status=403)
            events.put(json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0))))
            self.reply(b"{}")

    class Server(ThreadingHTTPServer):
        allow_reuse_address = False  # a second run at the same time must fail here
        daemon_threads = True

    try:
        srv = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        raise Stop(f"Port {PORT} is taken: another autotest is running.")
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    # Its own profile and flags: Chrome slows timers in covered windows, which would stall the write.
    chrome = subprocess.Popen(
        [chrome_path(), f"--user-data-dir={WORK / 'chrome'}", "--no-first-run", "--no-default-browser-check",
         "--disable-background-timer-throttling", "--disable-backgrounding-occluded-windows",
         "--disable-renderer-backgrounding", "--window-size=560,380", f"--app=http://127.0.0.1:{PORT}/?t={token}"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    steps = {"find": "looking for the FM-1", "check": "the FM-1 is checking the package", "loader": "restarting into update mode",
             "resume": "finishing a cut-off write", "restart": "restarting"}
    limit, last, asked = 90, time.monotonic(), False
    try:
        while True:
            try:
                ev = events.get(timeout=1)
            except queue.Empty:
                idle = time.monotonic() - last
                if limit == 300 and idle > 4 and not asked:
                    asked = True
                    action("In the small Chrome window, click Allow for MIDI devices (asked once).")
                if idle > limit:
                    return {"ok": False, "code": "timeout", "message": "The flashing window stopped answering."}
                continue
            last = time.monotonic()
            if "done" in ev:
                return ev["done"]
            step = ev.get("step")
            limit = 300 if step == "permission" else 240  # the flasher itself gives up after 180 s
            if step == "write":
                say(f"    writing {ev['pct']}%")
            elif step in steps:
                say(f"    {steps[step]}")
    finally:
        try:
            chrome.wait(6)  # it closes itself, which also saves the MIDI permission
        except subprocess.TimeoutExpired:
            chrome.terminate()
        srv.shutdown()
        srv.server_close()


def flash(path, sha, title, require=None, stock=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise Stop(f"{path.name} changed since it was downloaded. Nothing was sent.")
    say(f"  {title}: keep the FM-1 plugged in (2-3 minutes)")
    return browser_job({"mode": "install", "title": title, "sha256": sha, "require": require, "stock": stock}, path)


def odd_usb_devices():
    """Present keyboards, mice, disks and network adapters: things a synth shouldn't become."""
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-PnpDevice -PresentOnly -Class Keyboard,Mouse,DiskDrive,Net -ErrorAction SilentlyContinue | "
                        "ForEach-Object { $_.Class + '|' + $_.InstanceId }"], capture_output=True, text=True)
    return set(r.stdout.split("\n")) - {""}


# ---------------------------------------------------------------- smoke test

def from7(data):
    out, acc, bits = bytearray(), 0, 0
    for b in data:
        acc |= (b & 0x7F) << bits
        bits += 7
        if bits >= 8:
            out.append(acc & 0xFF)
            acc >>= 8
            bits -= 8
    return bytes(out)


def smoke_here():
    """Identity, MIDI and sound of whatever the FM-1 runs. In its own process (see smoke)."""
    import numpy as np
    import sounddevice as sd
    import fm1_test as midi

    outs, ins = midi.list_out(), midi.list_in()
    both = sorted((n for n in set(outs) & set(ins) if FM1_PORT.search(n)), key=lambda n: not FM1_NAMED.search(n))
    if not both:
        return {"error": "no FM-1 MIDI port. Ports seen: " + (", ".join(sorted(set(outs) | set(ins))) or "none")}
    name = both[0]
    r = {"port": name, "identity": None, "alive": False, "clock": False, "sends": 0, "audio": None, "channels": {}}
    midi.winmm.timeBeginPeriod(1)
    inp = out = None
    try:
        inp = midi.MidiIn(ins.index(name), name)
        out = midi.MidiOut(outs.index(name), name)

        def identity():
            for _ in range(3):
                out.send([0xF0, 0x00, 0x32, 0x45, 0x00, 0x00, 0x00, 0x40, 0x7F, 0xF7])
                end = time.monotonic() + 1
                while time.monotonic() < end:
                    for ev in inp.poll(0.05):
                        if ev[0] == "sysex":
                            u = from7(ev[2][1:-1])
                            if len(u) == 34 and u[:3] == b"\x00\x59\x11":
                                return u[6:33].split(b"\0")[0].decode("ascii", "replace")
            return None

        r["identity"] = identity()
        end = time.monotonic() + 2
        while time.monotonic() < end:
            for ev in inp.poll(0.05):
                if ev[0] == "short":
                    r["clock"] |= ev[2] == 0xF8
                    r["sends"] += ev[2] < 0xF0

        # the FM-1's own USB audio first; the computer's microphone hears its speaker otherwise
        apis = [a["name"] for a in sd.query_hostapis()]
        devs = [(i, d) for i, d in enumerate(sd.query_devices()) if d["max_input_channels"]]
        usb = sorted((("WASAPI" not in apis[d["hostapi"]], i, d) for i, d in devs
                      if re.search(r"fm-?1|felucca", d["name"], re.I) and "WDM-KS" not in apis[d["hostapi"]]), key=lambda x: x[:2])
        mic = [(i, d) for i, d in devs if i == sd.default.device[0] and not re.search(r"fm-?1|felucca", d["name"], re.I)]
        mic = mic or [(i, d) for i, d in devs if re.search(r"microphone array", d["name"], re.I)]
        for kind, i, d in [("usb", i, d) for _, i, d in usb[:1]] + [("mic", i, d) for i, d in mic[:1]]:
            rate = int(d["default_samplerate"])

            def record(secs, during=lambda: None):
                buf = sd.rec(int(secs * rate), samplerate=rate, channels=d["max_input_channels"], device=i, dtype="float32")
                during()
                sd.wait()
                x = buf[:, int((buf ** 2).sum(axis=0).argmax())]  # the loudest: LOOM-8 sends ten, one per track
                return x - x.mean()

            try:
                out.all_off()
                time.sleep(0.5)
                level = lambda x: float(np.sqrt((x ** 2).mean()))
                floor = max(level(record(1.0)[rate // 4:]), 1e-5)
                got = {}
                for ch in CHANNELS:
                    note = 69 if ch != 10 else 36  # A4 = 440 Hz; the usual kick drum on 10

                    def play():
                        time.sleep(0.3)
                        out.send([0x90 | ch - 1, note, 100])
                        time.sleep(0.7)
                        out.send([0x80 | ch - 1, note, 0])
                    x = record(1.3, play)
                    # the loudest 0.2 s, so a short drum hit counts too
                    n = rate // 5
                    peak = max(level(x[k:k + n]) for k in range(rate // 10, len(x) - n, n // 2))
                    hit = {"sounded": peak > max(4 * floor, 3e-4), "ratio": round(peak / floor, 1)}
                    if hit["sounded"] and ch != 10:
                        w = x[int(0.5 * rate):int(0.95 * rate)]
                        ac = np.fft.irfft(np.abs(np.fft.rfft(w * np.hanning(len(w)), 2 * len(w))) ** 2)
                        lo, hi = rate // 2000, rate // 50
                        f0 = rate / (lo + int(np.argmax(ac[lo:hi])))
                        cents = 1200 * np.log2(f0 / 440)
                        hit["in_tune"] = bool(abs((cents + 600) % 1200 - 600) < 60)  # any octave of A
                    got[ch] = hit
                    out.all_off()
                    time.sleep(0.5)
            except sd.PortAudioError as e:
                r.setdefault("audio_errors", []).append(f"{kind}: {e}")
                continue
            if kind == "mic" and sum(h.get("in_tune", False) for h in got.values()) < 2:
                continue  # room noise passes for a note now and then: too little to put in a record
            if any(h["sounded"] for h in got.values()) or not r["channels"]:
                r["audio"], r["channels"] = kind, got
            if any(h["sounded"] for h in got.values()):
                break
        r["alive"] = identity() is not None
    except midi.PortBusy:
        return {"error": "busy"}
    finally:
        if out:
            out.close()
        if inp:
            inp.close()
        midi.winmm.timeEndPeriod(1)
    return r


def smoke():
    """The smoke test, once more after a pause when nothing sounded: right after an install the
    firmware can answer over MIDI before it plays (Polly 0.6.5)."""
    r = smoke_once()
    if r.get("error") != "busy" and not heard(r):
        say("    nothing heard yet: trying again in 10 seconds")
        time.sleep(10)
        r = smoke_once()
    return r


def smoke_once():
    """smoke_here in a fresh process: Windows' MIDI and audio device lists go stale after a restart."""
    try:
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "smoke", "--json"],
                           capture_output=True, encoding="utf-8", timeout=90)
    except subprocess.TimeoutExpired:
        return {"error": "the smoke test hung (MIDI or audio driver)"}
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        last = (p.stderr.strip().splitlines() or ["no output"])[-1]
        return {"error": f"the smoke test crashed: {last}"}


def heard(r):
    return [int(c) for c, h in r.get("channels", {}).items() if h["sounded"]]


def describe(r):
    """What the smoke test heard, in words that go into the public record."""
    if r.get("error"):
        return "smoke test didn't run"
    on, off = heard(r), [int(c) for c, h in r["channels"].items() if not h["sounded"]]
    lst = lambda c: "ch " + ", ".join(map(str, c))
    if not r["channels"]:
        return "sound not checked by the computer"
    where = {"usb": "on the FM-1's USB audio", "mic": "from the FM-1's speaker (microphone)"}[r["audio"]]
    if not on:
        return f"notes sent over MIDI on {lst(off)} weren't heard by the computer"
    tuned = [c for c in on if r["channels"][str(c)].get("in_tune")]
    return (f"notes on {lst(on)} sounded {where}" + (f", {lst(tuned)} at the right pitch" if tuned else "")
            + (f"; {lst(off)} silent" if off else ""))


def show_smoke(r):
    if r.get("error"):
        say(f"    smoke test: {r['error']}")
        return
    say(f"    MIDI port '{r['port']}', reports {r['identity'] or 'nothing'}" + ("" if r["alive"] else ", STOPPED ANSWERING after the notes"))
    say(f"    {describe(r)}" + ("; sends MIDI clock" if r["clock"] else ""))
    for e in r.get("audio_errors", []):
        say(f"    audio {e}")


def check_stock(when):
    say(f"  checking stock {STOCK} {when} (plays a few notes)")
    r = smoke()
    show_smoke(r)
    if r.get("error") == "busy":
        raise Stop("Another program holds the FM-1's MIDI port. Close the Octo-Vave tab (or press Release MIDI port in it) "
                   "and any other MIDI program, then try again.")
    if r.get("error"):
        raise Stop(f"Stock check {when}: {r['error']}")
    if r["identity"] != STOCK_ID:
        raise Stop(f"The FM-1 reports {r['identity'] or 'nothing'}, not stock {STOCK} ({STOCK_ID}). Run: python tools/fm1_autotest.py revert")
    if not r["alive"]:
        raise Stop("The FM-1 stopped answering during the stock check. Switch it off and on, then try again.")
    if not heard(r):
        raise Stop("Stock makes no sound the computer can hear. Turn the FM-1's volume up, check that it plays, then try again.")
    return r


# ---------------------------------------------------------------- one firmware

def test(fid, asset=None):
    """Download, flash and smoke test; the firmware stays on the FM-1 for the hands-on check."""
    st = load_state()
    if st["current"]:
        raise Stop(f"{st['current']['name']} is still being tested: finish or revert it first.")
    c = find_candidate(fid)
    say(f"\n{c['name']} {c['version']}  {c['notes'] or ''}")
    stock_file()  # never leave stock without the way back on disk
    meta = download(c, asset)
    check_stock("before the install")
    before = odd_usb_devices()
    cur = {"id": c["id"], "name": c["name"], "version": c["version"], "file": meta["name"], "sha256": meta["sha256"],
           "date": datetime.date.today().isoformat(), "steps": {"install": False, "run": False, "revert": False}}
    st["current"] = cur
    save_state(st)
    r = flash(server.HOME / meta["path"], meta["sha256"], f"Installing {c['name']} {c['version']}", require=STOCK_ID)
    cur["flash"] = r
    if not r["ok"]:
        if r["code"] in ("sha256", "package", "baseline", "refused", "notfound", "NotAllowedError"):  # nothing was written
            st["current"] = None
        save_state(st)
        raise Stop(f"Install stopped: {r['message']}" + ("" if st["current"] is None else
                   "\nTo put stock back (or finish a cut-off write): python tools/fm1_autotest.py revert"))
    cur["steps"]["install"] = bool(r["identity"])
    say(f"  installed: the FM-1 reports {r['identity'] or 'nothing'} (the package says {r['expected']})")
    if r["identity"] and not r["matches"]:
        say("  NOTE: that isn't the identity the package names.")
    time.sleep(3)
    cur["smoke"] = smoke()
    show_smoke(cur["smoke"])
    new = odd_usb_devices() - before
    if new:
        cur["odd_usb"] = sorted({n.split("|")[0] for n in new})
        say(f"  WARNING: a new {' and '.join(cur['odd_usb'])} device appeared during the install. If you didn't plug one in, "
            "unplug the FM-1: a synth has no reason to be one.")
    if not heard(cur["smoke"]):
        say("  Silence isn't a failure by itself: some firmware ignores notes from a computer. Judge it by playing.")
    save_state(st)
    return cur


def put_stock_back():
    path, sha = stock_file()
    r = flash(path, sha, f"Installing stock {STOCK}", stock=True)
    if not r["ok"]:
        raise Stop(f"Stock isn't back yet: {r['message']}\nTry again: python tools/fm1_autotest.py revert\n"
                   "If it still doesn't answer: hold OCT- while switching the FM-1 on, then try again.")
    say("  the FM-1 already runs it" if r.get("already") else f"  the FM-1 reports {r['identity'] or 'nothing'}")
    time.sleep(3)
    return check_stock("after the revert")


def clean_text(name, text):
    hit = PRIVATE.search(text or "")
    if hit:
        raise Stop(f"{name} contains {hit.group(0)!r}, which looks like a local path, device ID or email. Records are public: leave it out.")
    return " ".join((text or "").split())  # one line: a "### " line would start a new answer in the report


def finish(result, played, notes=""):
    st = load_state()
    cur = st["current"]
    if not cur:
        raise Stop("No firmware is being tested.")
    played, notes = clean_text("--played", played), clean_text("--notes", notes)
    if result != "failed" and not (played and cur["steps"]["install"]):
        raise Stop(f"{result} needs a completed install and --played saying what you checked by hand.")
    if result != "clean" and not notes:
        raise Stop(f"{result} needs --notes saying what went wrong.")
    cur.update(result=result, played=played, notes=notes)
    cur["steps"]["run"] = result != "failed"
    save_state(st)
    say(f"  putting stock {STOCK} back")
    cur["stock_after"] = put_stock_back()
    cur["steps"]["revert"] = True
    st["results"] = [r for r in st["results"] if (r["id"], r["version"]) != (cur["id"], cur["version"])] + [cur]
    st["current"] = None
    save_state(st)
    say(f"  {cur['name']} {cur['version']}: {result}, stock {STOCK} is back and sounds")
    if not submittable(cur["id"], ranks()):
        say("  Saved on this computer only: it isn't in the top 30, so it won't be offered for submitting.")


def revert():
    """Put stock back. A test whose outcome was already given is completed."""
    st = load_state()
    cur = st["current"]
    if cur and cur.get("result"):
        return finish(cur["result"], cur["played"], cur["notes"])
    put_stock_back()
    if cur:
        st["current"] = None
        save_state(st)
        say(f"  {cur['name']} {cur['version']} was dropped without a record")


# ---------------------------------------------------------------- validation reports and pull requests

def checks_text(r):
    f, s = r.get("flash", {}), r.get("smoke", {})
    if not r["steps"]["install"]:
        text = f"tools/fm1_autotest.py: install over stock {STOCK} didn't complete"
    else:
        said = f"FM-1 reports {f['identity']}" + ("" if f["identity"] == f["expected"] else f"; the package header says {f['expected']}")
        text = f"tools/fm1_autotest.py: installed over stock {STOCK} ({said}); {describe(s)}"
    text += f"; reverted to stock {STOCK} ({STOCK_ID}), stock notes sound again."
    return text + (f" By hand on the device: {r['played']}" if r["played"] else "")


def gh(*args, stdin=None):
    if not shutil.which("gh"):
        raise Stop("GitHub's gh isn't installed. The results are kept.")
    p = subprocess.run(["gh", *args, "--repo", REPO], input=stdin, capture_output=True, encoding="utf-8")
    if p.returncode:
        raise Stop(f"gh {args[0]} {args[1]} failed: {(p.stderr or p.stdout).strip()}\nWhat was done so far is kept; run submit again to go on.")
    return p.stdout


def report_body(r):
    """The validation report form (.github/ISSUE_TEMPLATE/validation-report.yml) filled in, as GitHub writes it."""
    form = (ROOT / ".github" / "ISSUE_TEMPLATE" / "validation-report.yml").read_text(encoding="utf-8")
    result = re.search(rf'- "({r["result"]} [^"]*)"', form).group(1)
    labels = re.findall(r"- label: (.+)", form)  # the three steps, then Privacy
    boxes = [f"- [{'x' if r['steps'][k] else ' '}] {text}" for k, text in zip(("install", "run", "revert"), labels)]
    record = {k: r[k] for k in ("id", "version", "file", "sha256", "date", "result", "steps")} | {"method": "manual", "stock": STOCK}
    answers = (("Firmware", r["id"]), ("Version", r["version"]), ("File you flashed", r["file"]), ("SHA256 of that file", r["sha256"]),
               ("Result", result), ("Steps completed", "\n".join(boxes)), ("What you checked", checks_text(r)),
               ("Notes", r["notes"] or "_No response_"), ("Stock firmware before installing", STOCK),
               ("Privacy", f"- [x] {labels[3]}"), ("Record from Octo-Vave", "```json\n" + json.dumps(record, indent=1) + "\n```"))
    return "\n\n".join(f"### {label}\n\n{text}" for label, text in answers) + "\n"


def preflight(r):
    """What the repository's workflow will do with the report, done here first: read it, download the
    release file again and compare checksums. Returns the problem, or None."""
    body = WORK / f"report-{r['id']}.md"
    body.write_text(report_body(r), encoding="utf-8", newline="\n")
    p = subprocess.run([sys.executable, str(ROOT / "tools" / "fm1_issue.py"), "--body-file", str(body), "--dry-run"],
                       capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return None if p.returncode == 0 else ((p.stderr or p.stdout).strip().splitlines() or ["the report check failed"])[-1]


def bot_comments(n):
    data = json.loads(gh("issue", "view", str(n), "--json", "comments"))["comments"]
    return [c["body"] for c in data if c["author"]["login"] in ("github-actions", "github-actions[bot]")]


def submit(yes=False, footer=""):
    """Send the results in the way every validation goes: a validation report, the accepted label, the
    workflow's branch, a pull request. Each step is saved, so a run that was cut off goes on from there."""
    st = load_state()
    todo = to_submit(st)
    if not todo:
        raise Stop("No results waiting to be submitted.")
    ready = []
    for r in todo:
        say(f"\n{r['name']} {r['version']}: {r['result']}\n  file:   {r['file']}, sha256 {r['sha256']}\n  checks: {checks_text(r)}\n  notes:  {r['notes'] or '-'}")
        problem = preflight(r)
        say(f"  CAN'T BE SUBMITTED: {problem}" if problem else "  report: passes the repository's own check")
        if not problem:
            ready.append(r)
    if not yes or not ready:
        return len(ready)
    waiting = []
    for r in ready:
        if not r.get("issue"):
            url = gh("issue", "create", "--title", f"Validation: {r['id']} {r['version']}", "--label", "validation",
                     "--body-file", "-", stdin=report_body(r)).strip()
            r["issue"] = int(url.rsplit("/", 1)[1])
            save_state(st)
            say(f"\n  {r['name']}: report {url}")
        old = bot_comments(r["issue"])
        if not (old and "Open the pull request" in old[-1]):
            if old:  # refused earlier: the label has to go on again to start the workflow
                gh("issue", "edit", str(r["issue"]), "--body-file", "-", stdin=report_body(r))
                gh("issue", "edit", str(r["issue"]), "--remove-label", "accepted")
            gh("issue", "edit", str(r["issue"]), "--add-label", "accepted")
            waiting.append((r, len(old)))
        else:
            waiting.append((r, len(old) - 1))
    say("\n  accepted; waiting for GitHub to check the files and prepare the records (about a minute)")
    failed, end = [], time.monotonic() + 600
    while waiting and time.monotonic() < end:
        for r, seen in list(waiting):
            new = bot_comments(r["issue"])[seen:]
            if not new:
                continue
            waiting.remove((r, seen))
            link = re.search(r"\((https://github\.com/[^)\s]+/compare/main\.\.\.[^)\s]+)\)", new[-1])
            if not link:
                failed.append(f"{r['name']} (#{r['issue']}): {new[-1].strip()}")
                continue
            q = parse_qs(urlparse(link.group(1)).query)  # the title and text the workflow wrote
            r["pr"] = gh("pr", "create", "--base", "main", "--head", f"validation/issue-{r['issue']}", "--title", q["title"][0],
                         "--body", q["body"][0] + (f"\n\n{footer}" if footer else "")).strip()
            save_state(st)
            say(f"  {r['name']}: pull request {r['pr']}")
        if waiting:
            time.sleep(5)
    failed += [f"{r['name']} (#{r['issue']}): no answer from the workflow yet" for r, _ in waiting]
    if failed:
        raise Stop("Not everything went through; run submit again after fixing it:\n" + "\n".join(failed))
    say("\nReview and merge them on GitHub; nothing changes on main until then.")
    return len(ready)


# ---------------------------------------------------------------- interactive

def ask(prompt, allowed=None):
    while True:
        a = input(prompt).strip()
        if allowed is None and a or allowed and a.lower() in allowed:
            return a if allowed is None else a.lower()


def pick(rows, text):
    """The releases named in `text` by rank number or id, in that order, and the words that match none."""
    chosen, unknown = [], []
    for word in re.split(r"[\s,]+", text.strip().lower()):
        c = next((c for c in rows if word.lstrip("#") in (str(c["rank"]), c["id"])), None) if word else None
        if c and c not in chosen:
            chosen.append(c)
        elif word and not c:
            unknown.append(word)
    return chosen, unknown


def finish_interactive(cur):
    s = cur.get("smoke", {})
    action(f"Play {cur['name']} {cur['version']} on the FM-1: keys, knobs, presets, screen.",
           "Come back here and type the outcome."
           + ("" if heard(s) else " (The computer heard nothing, so listen for sound first.)"))
    res = {"c": "clean", "i": "issues", "f": "failed"}[ask("Outcome: [c]lean, [i]ssues or [f]ailed? ", ("c", "i", "f"))]
    played = ask("What did you check by hand? ") if res != "failed" else input("What did you check by hand? (Enter: nothing) ").strip()
    notes = ask("What went wrong? ") if res != "clean" else input("Notes (Enter: none): ").strip()
    finish(res, played, notes)


def interactive():
    st = load_state()
    if st["current"]:
        cur = st["current"]
        say(f"{cur['name']} {cur['version']} is still open from the last run.")
        if cur.get("result") or not cur["steps"]["install"]:
            if ask("Put stock back now? [y/n] ", ("y", "n")) == "n":
                return
            revert()
        else:
            finish_interactive(cur)
    refresh()
    rows = candidates()
    if rows:
        say(f"\nNew releases without a test on stock {STOCK}, by leaderboard rank:")
        for c in rows:
            say(f"  {c['rank'] or '-':>2}  {c['name']} {c['version']}  ({c['date']})"
                + ("" if c["rank"] else f"  type {c['id']}") + ("" if c["submittable"] else f"  {LOCAL_ONLY}"))
        while True:
            chosen, unknown = pick(rows, input("\nWhich ones? Rank numbers separated by spaces (Enter: none): "))
            if not unknown:
                break
            say(f"  not in the list: {', '.join(unknown)}")
        for c in chosen:
            c["asset"] = c["files"][0]
            if len(c["files"]) > 1:
                for i, f in enumerate(c["files"], 1):
                    say(f"  {i}  {f}")
                c["asset"] = c["files"][int(ask(f"Which {c['name']} file? ", [str(i + 1) for i in range(len(c["files"]))])) - 1]
        if chosen:
            say("\nThis flashes untested firmware, one at a time, each from stock and back to stock:")
            for c in chosen:
                say(f"  {c['name']} {c['version']}  {c['asset']}")
            say("Your own presets and patterns may be lost: save the ones you want to keep first.")
            action("Plug the FM-1 in by USB, switch it on and turn its volume up.",
                   "Close the Octo-Vave tab and other MIDI programs.", "Stay near the FM-1 until this is done.")
            if input("Type FLASH to start: ").strip() == "FLASH":
                for c in chosen:
                    finish_interactive(test(c["id"], c["asset"]))
    else:
        say(f"Every catalogued firmware's newest stable release is tested on stock {STOCK}.")
    if to_submit(load_state()) and submit():
        if ask("\nFile these reports publicly, accept them and open the pull requests? [y/n] ", ("y", "n")) == "y":
            submit(yes=True)
        else:
            say("Kept. Later: python tools/fm1_autotest.py submit --yes")


def doctor():
    path, _ = stock_file()
    say(f"stock {STOCK} file: {path.name} is in the library and matches its record")
    say("Chrome window (reads the FM-1's identity, flashes nothing):")
    r = browser_job({"mode": "identify", "title": "FM-1 autotest: check"})
    if not r["ok"]:
        raise Stop(r["message"])
    say(f"  the FM-1 reports {r['identity']}")
    say("Smoke test (plays a few notes):")
    check_stock("now")
    say("\nReady: stock is on the FM-1, and Chrome, MIDI and sound all work.")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("list")
    a.add_argument("--all", action="store_true", help="also versions tested only on an older stock")
    a.add_argument("--json", action="store_true")
    a = sub.add_parser("test")
    a.add_argument("id")
    a.add_argument("--asset", help="the .fwsc file, when a release has several")
    a = sub.add_parser("finish")
    a.add_argument("--result", required=True, choices=("clean", "issues", "failed"))
    a.add_argument("--played", default="", help="what was checked by hand")
    a.add_argument("--notes", default="")
    a = sub.add_parser("smoke")
    a.add_argument("--json", action="store_true")
    a = sub.add_parser("drop")
    a.add_argument("id")
    a = sub.add_parser("submit")
    a.add_argument("--yes", action="store_true", help="file the reports, accept them and open the pull requests")
    a.add_argument("--footer", default="", help="last line(s) of the pull request")
    for name in ("doctor", "revert", "status"):
        sub.add_parser(name)
    o = p.parse_args()
    if sys.platform != "win32":
        sys.exit("This needs Windows (the smoke test uses its MIDI interface).")
    try:
        if o.cmd is None:
            interactive()
        elif o.cmd == "list":
            refresh()
            rows = candidates(o.all)
            say(json.dumps(rows, indent=1) if o.json else "\n".join(
                f"{c['rank'] or '-':>2}  {c['id']:<14} {c['version']:<18} {c['date']}  {c['why']:<18} {', '.join(c['files'])}" + ("" if c["submittable"] else f"  {LOCAL_ONLY}") for c in rows) or "nothing to test")
        elif o.cmd == "test":
            refresh()
            test(o.id, o.asset)
        elif o.cmd == "finish":
            finish(o.result, o.played, o.notes)
        elif o.cmd == "smoke":
            if o.json:
                say(json.dumps(smoke_here()))
            else:
                r, st = smoke(), load_state()
                show_smoke(r)
                if st["current"] and st["current"]["steps"]["install"] and not r.get("error"):
                    st["current"]["smoke"] = r  # a repeat during a test replaces its result
                    save_state(st)
        elif o.cmd == "drop":
            st = load_state()
            gone = [r for r in st["results"] if r["id"] == o.id]
            st["results"] = [r for r in st["results"] if r["id"] != o.id]
            save_state(st)
            say("\n".join(f"removed {r['name']} {r['version']} ({r['result']})" for r in gone) or f"no saved result for {o.id}")
        elif o.cmd == "status":
            say(json.dumps(load_state(), indent=1))
        elif o.cmd == "submit":
            if submit(o.yes, o.footer) and not o.yes:
                say("\nNothing was sent. To send it: submit --yes")
        else:
            {"doctor": doctor, "revert": revert}[o.cmd]()
    except Stop as e:
        say(f"\nSTOPPED: {e}")
        return 1
    except (KeyboardInterrupt, EOFError):
        say("\nStopped by you. If a firmware was being written: python tools/fm1_autotest.py revert")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
