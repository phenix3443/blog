"""Runs Xcode capture scenes on a macOS runner: python3 xcode.py <scenes.json> <scene ids> <out dir>.

A scene is a list of steps from a fixed vocabulary (STEPS); nothing in a scene is run as a command.
Screenshots go to <out>/xcode/<name>.png and <out>/xcode/results.json lists each scene's files.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

SIMULATOR = "Device Hub"
BOOT_WAIT = 900  # Xcode 27 runs Simulator as the app Device Hub
WORK = os.path.expanduser("~/Captures")
NAME = re.compile(r"^[a-z0-9-]{1,60}$")
FIELD = re.compile(r"^[A-Za-z0-9 ._-]{1,60}$")
FILE = re.compile(r"^[A-Za-z0-9_-]{1,40}(/[A-Za-z0-9_-]{1,40}){0,3}\.swift$")
DEBUG = os.environ.get("CAPTURE_DEBUG")


class Failed(Exception):
    pass


def ax(*args: str, check=True) -> str:
    # AX_BIN: ax.swift compiled (osascript's JavaScript took minutes to walk Xcode's main window)
    cmd = [os.environ["AX_BIN"]]
    try:
        p = subprocess.run(cmd + list(args), capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        if check:
            raise Failed(f"ax {' '.join(args[:4])}: timed out")
        return ""
    if p.returncode and check:
        raise Failed(f"ax {' '.join(args[:4])}: {p.stderr.strip()}")
    return p.stdout.strip() if not p.returncode else ""


KEYCODES = {"a": 0, "s": 1, "g": 5, "v": 9, "n": 45, "p": 35, "r": 15, "y": 16, ".": 47}
MODS = {"command down": "cmd", "shift down": "shift", "option down": "opt", "control down": "ctrl"}


def keys(text: str = "", code: int | None = None, mods: str = "") -> None:
    """Typed text, or one key: a key code, or a letter with modifiers ("command down, shift down")."""
    flags = ",".join(MODS[m.strip()] for m in mods.split(",") if m.strip())
    if code is None and not flags:
        ax("type", text)
    else:
        ax("key", str(code if code is not None else KEYCODES[text]), flags)
    time.sleep(0.2)


def click(x: float, y: float) -> None:
    ax("click", str(round(x)), str(round(y)))


def center(f: dict) -> tuple[float, float]:
    return f["x"] + f["w"] / 2, f["y"] + f["h"] / 2


def find(role: str, text: str, proc="Xcode", depth=14) -> dict | None:
    got = ax("find", proc, role, text, str(depth), check=False)
    return json.loads(got) if got else None


def wait_for(what, timeout: float, every=2.0, label=""):
    end = time.time() + timeout
    while time.time() < end:
        got = what()
        if got:
            return got
        time.sleep(every)
    raise Failed(f"timed out waiting for {label}")


def screencapture(path: str, box: dict | None = None, check=True) -> bool:
    """screencapture now and then fails with "could not create image from display" (seen twice in one
    run on the hosted runner, cause unknown); a second try a moment later works."""
    args = ["screencapture", "-x"] + ([f"-R{box['x']},{box['y']},{box['w']},{box['h']}"] if box else []) + [path]
    for _ in range(4):
        if subprocess.run(args, capture_output=True).returncode == 0:
            return True
        time.sleep(2)
    if check:
        raise Failed(f"screencapture failed for {path}")
    return False


def device_shot() -> str:
    path = os.path.join(WORK, "device.png")
    subprocess.run(["xcrun", "simctl", "io", "booted", "screenshot", path], check=True, capture_output=True)
    return path


def device_drawn() -> bool:
    from PIL import Image
    img = Image.open(device_shot()).convert("L")
    body = img.crop((0, img.height // 12, img.width, img.height))
    lo, hi = body.getextrema()
    return hi - lo > 40


def settle(grab, timeout: float) -> None:
    """Grabs a picture until two in a row match: a blinking caret may differ, a spinner or a preview
    still drawing may not."""
    from PIL import Image, ImageChops
    end = time.time() + timeout
    last = Image.open(grab()).convert("L")
    while time.time() < end:
        time.sleep(2)
        now = Image.open(grab()).convert("L")
        if now.size == last.size:
            diff = ImageChops.difference(now, last).point(lambda v: 255 if v > 24 else 0)
            if diff.histogram()[255] < 120:
                return
        last = now


TESSDATA = os.path.join(WORK, "tessdata")


def ocr(path: str) -> list[dict]:
    """Text in the image with its box as fractions of the image size, read by tesseract with the Chinese
    and English data (macOS Vision fails on the hosted runner with CRImageReaderError)."""
    from PIL import Image
    flat = os.path.join(WORK, "ocr.png")
    Image.open(path).convert("RGB").save(flat)
    if not shutil.which("tesseract"):
        subprocess.run(["brew", "install", "--quiet", "tesseract"], check=True, capture_output=True,
                       env={**os.environ, "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_INSTALL_CLEANUP": "1"})
    os.makedirs(TESSDATA, exist_ok=True)
    for lang in ("chi_sim", "eng"):
        dest = os.path.join(TESSDATA, f"{lang}.traineddata")
        if not os.path.exists(dest):
            subprocess.run(["curl", "-fsSL", "-o", dest,
                            f"https://github.com/tesseract-ocr/tessdata_fast/raw/main/{lang}.traineddata"], check=True)
    rgb = Image.open(flat).convert("RGB")
    w, h = rgb.size
    found = []
    # the whole picture reads dark text on light; light text on a colored fill (a button) needs a pass of
    # its own, cropped to the fill
    for box, psm in [((0, 0, w, h), "11")] + [(b, "7") for b in fills(rgb)]:
        part = os.path.join(WORK, "ocr-part.png")
        rgb.crop(box).save(part)
        out = subprocess.run(["tesseract", part, "stdout", "--tessdata-dir", TESSDATA, "-l", "chi_sim+eng",
                              "--psm", psm, "-c", "tessedit_create_tsv=1"], capture_output=True, text=True,
                             check=True).stdout
        lines: dict[tuple, list[dict]] = {}
        for row in out.splitlines()[1:]:
            c = row.split("\t")
            if len(c) == 12 and c[11].strip() and float(c[10]) > 0:
                lines.setdefault((c[2], c[3], c[4]), []).append(
                    {"text": c[11].strip(), "x": box[0] + int(c[6]), "y": box[1] + int(c[7]), "w": int(c[8]), "h": int(c[9])})
        for words in lines.values():
            # each run of words, so a label read as single characters still matches
            for i in range(len(words)):
                for j in range(i, len(words)):
                    run = words[i:j + 1]
                    x0 = min(r["x"] for r in run); y0 = min(r["y"] for r in run)
                    x1 = max(r["x"] + r["w"] for r in run); y1 = max(r["y"] + r["h"] for r in run)
                    found.append({"text": "".join(r["text"] for r in run),
                                  "x": x0 / w, "y": y0 / h, "w": (x1 - x0) / w, "h": (y1 - y0) / h})
    return found


def spans(counts: list[int], gap: int) -> list[tuple[int, int]]:
    out, first, last = [], None, None
    for i, c in enumerate(counts):
        if c:
            if first is not None and i - last > gap:
                out.append((first, last + 1))
                first = None
            if first is None:
                first = i
            last = i
    if first is not None:
        out.append((first, last + 1))
    return out


def fills(rgb) -> list[tuple[int, int, int, int]]:
    """Boxes of the colored areas in the picture."""
    _, sat, val = rgb.convert("HSV").split()
    sp, vp = sat.load(), val.load()
    w, h = rgb.size
    rows = [sum(1 for x in range(0, w, 4) if sp[x, y] > 90 and vp[x, y] > 60) for y in range(h)]
    boxes = []
    for y0, y1 in spans(rows, 8):
        cols = [sum(1 for y in range(y0, y1, 2) if sp[x, y] > 90 and vp[x, y] > 60) for x in range(w)]
        boxes += [(x0, y0, x1, y1) for x0, x1 in spans(cols, 30) if (x1 - x0) * (y1 - y0) > 400]
    return boxes


def windows(proc="Xcode") -> list[dict]:
    got = ax("windows", proc, check=False)
    return json.loads(got) if got else []


def front(proc="Xcode") -> None:
    # System Events stops answering while Xcode is busy; the helper asks the window server directly
    # while Xcode is busy activating it can hang; keys still reach the app in front
    ax("activate", proc, check=False)
    time.sleep(0.5)


class Run:
    def __init__(self, out: str):
        self.out = os.path.join(out, "xcode")
        os.makedirs(self.out, exist_ok=True)
        self.files: list[str] = []
        self.project = None
        self.bundle = None
        self.shots: dict[str, tuple[str, dict]] = {}
        self.boots: dict[str, subprocess.Popen] = {}

    def debug(self, name: str) -> None:
        if DEBUG:
            d = os.path.join(DEBUG, f"{len(os.listdir(DEBUG)):02d}-{name}")
            screencapture(d + ".png", check=False)
            for proc in ("Xcode", SIMULATOR):
                tree = ax("dump", proc, "30" if proc == SIMULATOR else "12", check=False) or "no tree (failed or timed out)"
                with open(f"{d}.{proc.replace(' ', '-').lower()}.ax.txt", "w") as f:
                    f.write(tree)

    # steps -----------------------------------------------------------------
    def launch(self, s):
        # what a new project shows of the person who made it: the file header's author, and the author of
        # the commit Xcode makes (without one it stops on a dialog asking for it)
        macros = os.path.expanduser("~/Library/Developer/Xcode/UserData/IDETemplateMacros.plist")
        os.makedirs(os.path.dirname(macros), exist_ok=True)
        subprocess.run(["plutil", "-create", "xml1", macros], check=True)
        subprocess.run(["plutil", "-insert", "FULLUSERNAME", "-string", "Your Name", macros], check=True)
        for k, v in (("user.name", "Your Name"), ("user.email", "you@example.com")):
            subprocess.run(["git", "config", "--global", k, v], check=True)
        app = os.path.realpath(os.path.join(subprocess.check_output(["xcode-select", "-p"], text=True).strip(), "../.."))
        # a crash inside the simulator (MobileCal) otherwise puts a "quit unexpectedly" dialog over the shots
        subprocess.run(["defaults", "write", "com.apple.CrashReporter", "DialogType", "none"], check=True)
        subprocess.run(["open", app], check=True)
        wait_for(lambda: json.loads(ax("cgwindows", "Xcode") or "[]"), 300, every=5, label="an Xcode window")
        # the window can show minutes before Xcode answers accessibility (run 48876470361: over 120 s)
        wait_for(lambda: windows(), 300, every=5, label="Xcode answering accessibility")
        time.sleep(3)

    def onboarding(self, s):
        """Answers Xcode's first-launch dialogs until the welcome window: no component download, the
        default choice everywhere else."""
        for _ in range(8):
            ws = windows()
            if any(w["title"] == "Welcome to Xcode" for w in ws):
                return
            if find("AXStaticText", "Components", depth=5):
                ax("press", "Xcode", "AXCheckBox", "1", "7", check=False)
            ax("pressdefault", "Xcode")
            time.sleep(4)
        raise Failed("the welcome window did not appear")

    def new_project(self, s):
        front()
        keys("n", mods="command down, shift down")
        wait_for(lambda: find("AXStaticText", "Choose Template…", depth=8), 20, label="the new project picker")
        time.sleep(1)

    def template(self, s):
        platform, name = s["platform"], s["template"]
        if find("AXStaticText", "Choose Template…", depth=8):
            # the picker's rows take no clicks from System Events; "Choose Template…" is its fifth row
            for _ in range(4):
                keys(code=125)
            keys(code=36)
            wait_for(lambda: find("AXStaticText", "Choose a template for your new project:"), 20, label="the template chooser")
        tab = next((f for r in ("AXRadioButton", "AXButton", "AXCheckBox") if (f := find(r, platform))), None)
        if not tab:
            raise Failed(f"no platform tab {platform}")
        click(*center(tab))
        time.sleep(1.5)
        icon = find("AXGroup", name, depth=20)
        if not icon:
            raise Failed(f"no template {name}")
        click(*center(icon))
        time.sleep(1)

    def next(self, s):
        if not find("AXButton", "Next"):
            raise Failed("no Next button")
        ax("press", "Xcode", "AXButton", "Next")
        time.sleep(2)

    def fill(self, s):
        for label, value in s.get("fields", {}).items():
            if not find("AXTextField", f"{label}:"):
                raise Failed(f"no field {label}")
            # a click from System Events does not move the focus between the fields of this sheet
            ax("focus", "Xcode", "AXTextField", f"{label}:")
            time.sleep(0.3)
            keys("a", mods="command down")
            keys(value)
            time.sleep(0.5)
        for label, value in s.get("choices", {}).items():
            f = find("AXPopUpButton", f"{label}:")
            if not f:
                raise Failed(f"no choice {label}")
            click(*center(f))
            time.sleep(1)
            item = find("AXMenuItem", value, depth=20)
            if not item:
                keys(code=53)
                raise Failed(f"no {value} for {label}")
            click(*center(item))
            time.sleep(0.5)
        if "Product Name" in s.get("fields", {}):
            self.project = s["fields"]["Product Name"]
        if "Organization Identifier" in s.get("fields", {}) and self.project:
            self.bundle = f'{s["fields"]["Organization Identifier"]}.{self.project}'

    def save(self, s):
        os.makedirs(WORK, exist_ok=True)
        wait_for(lambda: find("AXButton", "Create"), 20, label="the save panel")
        keys("g", mods="command down, shift down")
        time.sleep(1)
        keys(WORK)
        keys(code=36)
        time.sleep(1.5)
        ax("press", "Xcode", "AXButton", "Create")
        wait_for(lambda: any(self.project and w["title"] and w["title"].startswith(self.project) for w in windows()),
                 60, label="the project window")
        time.sleep(8)

    def select(self, s):
        hits = []
        for role in ("AXStaticText", "AXTextField"):
            if f := find(role, s["item"], depth=16):
                hits.append(f)
        if not hits:
            raise Failed(f"no navigator item {s['item']}")
        click(*center(min(hits, key=lambda f: (f["x"], f["y"]))))
        time.sleep(3)

    def edit(self, s):
        """Replaces the file's text in the editor the way a reader does: select all, paste."""
        path = os.path.join(WORK, self.project, s["file"])
        if not os.path.isfile(path):
            raise Failed(f"no {s['file']} in the project")
        self.select({"item": os.path.basename(s["file"])})
        subprocess.run(["pbcopy"], input=s["content"].encode(), check=True, env={**os.environ, "LANG": "en_US.UTF-8"})
        editor = find("AXTextArea", "Source Editor", depth=20)
        if not editor:
            raise Failed(f"no source editor for {s['file']}")
        click(editor["x"] + 120, editor["y"] + 40)
        keys("a", mods="command down")
        keys("v", mods="command down")
        keys("s", mods="command down")
        time.sleep(3)

    def toggle(self, s):
        k = {"debug": ("y", "command down, shift down"), "canvas": (None, None)}[s["area"]]
        front()
        if s["area"] == "canvas":
            keys(code=36, mods="command down, option down")
        else:
            keys(k[0], mods=k[1])
        time.sleep(2)

    def destinations(self, s):
        """Opens the run destination menu."""
        # a simulator that finishes booting reorders the menu under the pointer: let the boots end first
        for p in self.boots.values():
            p.wait(BOOT_WAIT)
        if not find("AXPopUpButton", "Active Run Destination", depth=10):
            raise Failed("no run destination menu")
        ax("press", "Xcode", "AXPopUpButton", "Active Run Destination", "10")
        time.sleep(2)

    def destination(self, s):
        self.boot(s["device"]).wait(BOOT_WAIT)
        for _ in range(3):
            item = find("AXStaticText", s["device"], depth=24)
            if item:
                click(*center(item))
                time.sleep(2)
            # the run destination shows the device once the click took; a missed click leaves the menu
            # open or picks a neighbour
            chosen = ax("value", "Xcode", "AXPopUpButton", "Active Run Destination", "10", check=False)
            if chosen == s["device"] or chosen.startswith(s["device"] + " "):
                return
            keys(code=53)
            time.sleep(1)
            ax("press", "Xcode", "AXPopUpButton", "Active Run Destination", "10", check=False)
            time.sleep(2)
        keys(code=53)
        raise Failed(f"could not choose {s['device']}")

    def boot(self, device: str) -> subprocess.Popen:
        """Boots the simulator in the background; a cold boot takes up to ten minutes on the runner, and
        inside Run it left Xcode on "Launching Counter" past the wait. The first device of this name in the
        menu is the one on the newest runtime."""
        if device not in self.boots:
            got = json.loads(subprocess.run(["xcrun", "simctl", "list", "devices", "available", "-j"],
                                            capture_output=True, text=True, check=True).stdout)["devices"]

            def version(runtime):
                return [int(n) for n in re.findall(r"\d+", runtime.rsplit(".", 1)[-1])]
            udid = next((d["udid"] for rt in sorted(got, key=version, reverse=True) for d in got[rt]
                         if d["name"] == device), None)
            if not udid:
                raise Failed(f"no simulator {device}")
            self.boots[device] = subprocess.Popen(["xcrun", "simctl", "bootstatus", udid, "-b"],
                                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return self.boots[device]

    def run(self, s):
        front()
        keys("r", mods="command down")

        def launched():
            p = subprocess.run(["xcrun", "simctl", "spawn", "booted", "launchctl", "list"], capture_output=True, text=True)
            return p.returncode == 0 and f"UIKitApplication:{self.bundle}" in p.stdout
        wait_for(launched, 600, every=5, label=f"{self.bundle} running in Simulator")
        # the process is up well before its first frame: wait until the screen below the status bar shows
        # something, then until it stops changing
        try:
            wait_for(device_drawn, 180, every=3, label=f"{self.bundle} on the device screen")
        except Failed:
            pass  # an app may draw one flat color
        settle(device_shot, 30)
        # a simulator booted with simctl may have no window in Device Hub; opening the app shows it
        if not json.loads(ax("cgwindows", SIMULATOR) or "[]"):
            if subprocess.run(["open", "-a", SIMULATOR]).returncode:
                subprocess.run(["open", "-b", "com.apple.iphonesimulator"], check=True)
            wait_for(lambda: json.loads(ax("cgwindows", SIMULATOR) or "[]"), 60, label=f"a {SIMULATOR} window")
            time.sleep(3)

    def stop(self, s):
        front()
        keys(".", mods="command down")
        time.sleep(4)

    def tap(self, s):
        """Taps the text in the running app. The device window shows nothing to accessibility, so the text is
        found by reading the device's own screenshot, and the point is mapped onto the device's screen in the
        window, inside its black bezel."""
        front(SIMULATOR)
        time.sleep(1)
        for _ in range(int(s.get("times", 1))):
            spot = wait_for(lambda: self.on_device(s["label"]), 30, label=f"{s['label']} on the device")
            screen = self.device_screen()
            click(screen["x"] + spot[0] * screen["w"], screen["y"] + spot[1] * screen["h"])
            time.sleep(1.5)
        time.sleep(1)

    def on_device(self, label: str):
        for t in ocr(device_shot()):
            if t["text"].replace(" ", "") == label.replace(" ", ""):
                return (t["x"] + t["w"] / 2, t["y"] + t["h"] / 2)
        return None

    def device_screen(self) -> dict:
        from PIL import Image
        ws = [w["frame"] for w in json.loads(ax("cgwindows", SIMULATOR) or "[]")]
        if not ws:
            raise Failed("no device window")
        win = max(ws, key=lambda f: f["w"] * f["h"])
        path = os.path.join(WORK, "screen.png")
        screencapture(path, win)
        img = Image.open(path).convert("L")
        k = img.width / win["w"]
        x0, y0, x1, y1 = 0, 0, img.width, img.height
        px = img.load()
        dark = [(x, y) for y in range(y0, min(y1, img.height)) for x in range(x0, min(x1, img.width)) if px[x, y] < 24]
        if not dark:
            raise Failed("no device bezel in the window")
        # the bezel is the widest dark shape; below it sit dark toolbar icons, so the height comes from the
        # device's own aspect, and the top from a column clear of the camera cutout
        bx0, bx1 = min(x for x, _ in dark), max(x for x, _ in dark)
        col = bx0 + (bx1 - bx0) * 3 // 4
        by0 = min(y for x, y in dark if x == col)
        t = next(i for i in range(1, 40) if px[col, by0 + i] >= 24)
        w = bx1 - bx0 + 1 - 2 * t
        dw, dh = Image.open(os.path.join(WORK, "device.png")).size
        return {"x": win["x"] + (bx0 + t) / k, "y": win["y"] + (by0 + t) / k, "w": w / k, "h": w * dh / dw / k}

    def pause(self, s):
        time.sleep(min(float(s["s"]), 30))

    def shot(self, s):
        path = os.path.join(self.out, f"{s['name']}.png")
        of = s.get("of", "window")
        if of == "simulator":
            subprocess.run(["xcrun", "simctl", "io", "booted", "screenshot", path], check=True, capture_output=True)
            box = None
        else:
            if of == "screen":
                box = None
            else:
                # accessibility stops answering during a preview build; the window server still answers
                ws = [w for w in windows() if w["frame"]] or json.loads(ax("cgwindows", "Xcode") or "[]")
                if of == "apps":
                    ws += json.loads(ax("cgwindows", SIMULATOR) or "[]")
                elif of == "dialog":
                    ws = ws[:1]
                else:
                    # the main window with what opens over it (popovers, menus)
                    main = max(ws, key=lambda w: w["frame"]["w"] * w["frame"]["h"])["frame"]
                    ws = [w for w in ws if w["frame"]["x"] >= main["x"] - 40 and w["frame"]["y"] >= main["y"] - 40
                          and w["frame"]["x"] + w["frame"]["w"] <= main["x"] + main["w"] + 40
                          and w["frame"]["y"] + w["frame"]["h"] <= main["y"] + main["h"] + 40]
                if not ws:
                    raise Failed("nothing to capture")
                x0 = min(w["frame"]["x"] for w in ws); y0 = min(w["frame"]["y"] for w in ws)
                x1 = max(w["frame"]["x"] + w["frame"]["w"] for w in ws); y1 = max(w["frame"]["y"] + w["frame"]["h"] for w in ws)
                box = {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}
            if find("AXStaticText", "Cannot use previews in this file", depth=24):
                keys("p", mods="command down,option down")
                time.sleep(5)

            def grab():
                screencapture(path, box)
                return path
            settle(grab, 90)
        marks = []
        for m in s.get("marks", []):
            f = self.region(m)
            if box:
                f = {**f, "x": f["x"] - box["x"], "y": f["y"] - box["y"]}
            marks.append({**m, "frame": f})
        if marks:
            annotate(path, marks)
        self.files.append(f"xcode/{s['name']}.png")

    def region(self, m: dict) -> dict:
        if "frame" in m:
            return m["frame"]
        f = find(m["role"], m["text"], depth=int(m.get("depth", 16)))
        if not f:
            raise Failed(f"no {m['role']} {m['text']} to mark")
        pad = int(m.get("pad", 4))
        return {"x": f["x"] - pad, "y": f["y"] - pad, "w": f["w"] + 2 * pad, "h": f["h"] + 2 * pad}

    def dump(self, s):
        self.debug(s.get("name", "dump"))


STEPS = {n for n in dir(Run) if not n.startswith("_") and n not in ("debug", "region")}


def annotate(path: str, marks: list[dict]) -> None:
    from PIL import Image, ImageDraw, ImageFont
    accent = (0xEB, 0x6C, 0x36)
    img = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(img)
    font = None
    for p in ("/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(p):
            font = ImageFont.truetype(p, 26)
            break
    r = 18
    for i, m in enumerate(marks, 1):
        f = m["frame"]
        x, y, w, h = f["x"], f["y"], f["w"], f["h"]
        d.rounded_rectangle([x, y, x + w, y + h], radius=8, outline=accent, width=4)
        # the badge sits on the top-left corner, inside the picture
        cx, cy = min(max(x, r + 2), img.width - r - 2), min(max(y, r + 2), img.height - r - 2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent, outline=(255, 255, 255), width=3)
        d.text((cx, cy), str(m.get("label", i)), fill=(255, 255, 255), font=font, anchor="mm")
    img.save(path)


def check(scene: dict) -> None:
    if not isinstance(scene.get("steps"), list) or not scene["steps"]:
        raise Failed("a scene needs steps")
    for s in scene["steps"]:
        if s.get("do") not in STEPS:
            raise Failed(f"unknown step {s.get('do')!r}")
        if "name" in s and not NAME.match(s["name"]):
            raise Failed(f"bad name {s['name']!r}")
        for v in list(s.get("fields", {}).values()) + list(s.get("choices", {}).values()):
            if not isinstance(v, str) or not FIELD.match(v):
                raise Failed(f"bad field value {v!r}")
        if s["do"] == "edit" and not (FILE.match(s.get("file", "")) and isinstance(s.get("content"), str)):
            raise Failed(f"bad file {s.get('file')!r}")


def main(scenes_path: str, ids: str, out: str, script_path: str = "") -> int:
    with open(scenes_path) as f:
        listed = {s["id"]: s for s in json.load(f)["scenes"]}
    if script_path:
        with open(script_path) as f:
            # inline scenes (superagent's marketing_capture) are Xcode scenes only
            listed.update({s["id"]: s for s in json.load(f)["scenes"] if str(s.get("id", "")).startswith("xcode/")})
    results = []
    for sid in [i for i in ids.split(",") if i.startswith("xcode/")]:
        scene = listed.get(sid)
        run = Run(out)
        try:
            if scene is None:
                raise Failed("unknown scene")
            check(scene)
            for s in scene["steps"]:
                print(f"{sid}: {json.dumps({k: v for k, v in s.items() if k != 'content'}, ensure_ascii=False)}", flush=True)
                getattr(Run, s["do"])(run, s)
                if s["do"] == "launch":
                    # boot the run simulator early: a fresh one sets up its home screen for minutes after it
                    # reports booted, and a Run before that stayed on "Launching" for good. Not before Xcode
                    # is up: started together, Xcode's first window took over two minutes.
                    for later in scene["steps"]:
                        if later["do"] == "destination":
                            run.boot(later["device"])
            results.append({"id": sid, "status": "ok", "files": run.files})
        except Exception as e:  # noqa: BLE001 - every failure is reported in results.json
            run.debug("failed")
            results.append({"id": sid, "status": "failed", "files": run.files, "error": str(e)[:500]})
            print(f"{sid}: failed: {e}", flush=True)
    with open(os.path.join(out, "xcode", "results.json"), "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:5]))
