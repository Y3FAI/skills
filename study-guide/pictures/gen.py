# Make the pictures listed in <folder>/jobs.py with Gemini in the logged-in browser tab (browser-use BiDi driver on :9333).
# usage: python3 gen.py <folder> [file-substring ...]   (no filters = every job whose picture is still missing)
# Pictures land in <folder>/out/wkNN/. Retries when Gemini errors or sends no picture. One new chat per unit.
# Look at every picture before placing it (reference/pictures.md has the checklist, modest clothing first).
import sys, json, time, subprocess, urllib.request, base64, pathlib, re, importlib.util
S = pathlib.Path(sys.argv[1]).resolve()
_spec = importlib.util.spec_from_file_location("jobs", S / "jobs.py"); _jobs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_jobs)
STYLE, JOBS = _jobs.STYLE, _jobs.JOBS
G = str(pathlib.Path(__file__).resolve().parents[2] / "user-writer-in-browser/tools/gemini.sh")   # sibling skill
OUT = S / "out"


def ev(js, timeout=120):
    f = S / "_ev.js"; f.write_text(js)
    req = json.dumps({"cmd": "eval", "part": "gemini", "file": str(f)}).encode()
    out = urllib.request.urlopen("http://localhost:9333", req, timeout=timeout).read().decode()
    try:
        return json.loads(out)
    except Exception:
        return out


def state():
    v = ev("""(() => { const imgs=[...document.querySelectorAll('img.image')].filter(i=>i.naturalWidth>300);
      const a=[...document.querySelectorAll('message-content')]; const last=a.length?a[a.length-1].innerText:'';
      return JSON.stringify({imgs: imgs.length, answers: a.length, busy: !!document.querySelector('button[aria-label*="Stop"]'), last: last.slice(0,300)}); })()""")
    return json.loads(v) if isinstance(v, str) and v.startswith("{") else {"imgs": -1, "answers": -1, "busy": True, "last": str(v)[:200]}


def new_chat():
    try:
        ev("(() => { location.assign('https://gemini.google.com/app'); return 'ok'; })()", timeout=30)
    except Exception:
        pass
    for _ in range(30):
        time.sleep(2)
        try:
            v = ev("(() => !!document.querySelector('rich-textarea .ql-editor, div[contenteditable=\"true\"]') && document.querySelectorAll('message-content').length === 0)()", timeout=20)
            if v is True or v == "true":
                time.sleep(2); return
        except Exception:
            pass
    raise SystemExit("new chat did not open")


def save(path):
    v = ev("""(() => { const imgs=[...document.querySelectorAll('img.image')].filter(i=>i.naturalWidth>300); if(!imgs.length) return 'none';
      const i=imgs[imgs.length-1], c=document.createElement('canvas'); c.width=i.naturalWidth; c.height=i.naturalHeight;
      c.getContext('2d').drawImage(i,0,0); return c.toDataURL('image/png'); })()""", timeout=180)
    raw = S / "_raw.png"; raw.write_bytes(base64.b64decode(v.split(",", 1)[1]))
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "84", str(raw), "--out", str(path)], check=True, capture_output=True)


def front():
    # the Gemini tab must be the active tab, or typing into it silently fails
    try:
        req = json.dumps({"cmd": "shot", "part": "gemini.google.com"}).encode()
        urllib.request.urlopen("http://localhost:9333", req, timeout=40).read()
    except Exception as e:
        print("  front failed:", e, flush=True)


def make(job, tries=4):
    wk, fname, cid, scene, labels, cap, alt = job
    out = OUT / f"wk{wk}" / fname
    pf = S / "_prompt.txt"; pf.write_text(STYLE.format(scene=scene, labels=labels, idea=cap))   # {idea} = the caption: the point the picture must teach
    for t in range(1, tries + 1):
        front(); s0 = state()
        r = subprocess.run(["bash", G, "send", str(pf)], capture_output=True, text=True)
        if r.returncode:
            print(f"  send failed ({r.stderr.strip()[:120]}), new chat and retry", flush=True); new_chat(); continue
        t0 = time.time(); why = "timeout"
        while time.time() - t0 < 300:
            time.sleep(6)
            s = state()
            if s["imgs"] > s0["imgs"] and not s["busy"]:
                time.sleep(3); save(out)
                print(f"  OK wk{wk}/{fname} (try {t}, {int(time.time()-t0)} s, {out.stat().st_size//1024} KB)", flush=True)
                return True
            if s["answers"] > s0["answers"] and not s["busy"] and s["imgs"] == s0["imgs"] and time.time() - t0 > 20:
                if re.search(r"error|try again|can't|cannot|couldn't|unable", s["last"], re.I) or time.time() - t0 > 90:
                    why = "no picture: " + s["last"][:100].replace("\n", " "); break
        print(f"  try {t} failed ({why}); retrying", flush=True)
        if t >= 2:
            new_chat()
    print(f"  GAVE UP wk{wk}/{fname}", flush=True)
    return False


want = sys.argv[2:]
week = None
for job in JOBS:
    wk, fname = job[0], job[1]
    if want and not any(w in f"wk{wk}/{fname}" for w in want):
        continue
    if not want and (OUT / f"wk{wk}" / fname).exists():
        continue
    if wk != week:
        new_chat(); week = wk
    print(f"wk{wk}/{fname} …", flush=True)
    make(job)
print("DONE", flush=True)
