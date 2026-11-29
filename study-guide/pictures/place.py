# Copy the approved pictures into the guide's wkNN/img/ and add img_top=(...) / big_picture img=(...) to wkNN.py.
# usage: python3 place.py <pictures folder with jobs.py and out/> <guide folder with build.py and wkNN.py>
# Skips pictures already placed; refuses if a unit file changed while patching (another agent editing it).
import sys, json, os, shutil, pathlib, importlib.util
S = pathlib.Path(sys.argv[1]).resolve()
GUIDE = pathlib.Path(sys.argv[2]).expanduser().resolve()
_spec = importlib.util.spec_from_file_location("jobs", S / "jobs.py"); _jobs = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_jobs)
JOBS = _jobs.JOBS
q = lambda s: json.dumps(s, ensure_ascii=False)

by_week = {}
for job in JOBS:
    by_week.setdefault(str(job[0]), []).append(job)
for wk, jobs in by_week.items():
    py = GUIDE / f"wk{wk}.py"                       # unit key "06" -> wk06.py, "01_05" -> wk01_05.py
    slug = f"wk{wk}".replace("_", "-")              # the page folder the builder copies img/ from (wk01_05 -> wk01-05)
    m0 = os.stat(py).st_mtime
    lines = py.read_text().split("\n")
    added = 0
    for _, fname, cid, _, _, cap, alt in jobs:
        src = S / "out" / f"wk{wk}" / fname
        if not src.exists():
            print("missing", src); continue
        (GUIDE / slug / "img").mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, GUIDE / slug / "img" / fname)
        if any(f'"{fname}"' in l for l in lines):
            continue
        anchor = "        big_picture=dict(" if cid == "bp" else f'            id="{cid}",'
        key = "img" if cid == "bp" else "img_top"
        hits = [i for i, l in enumerate(lines) if l.rstrip() == anchor]
        assert len(hits) == 1, (wk, cid, len(hits))
        lines.insert(hits[0] + 1, f"            {key}=({q(fname)}, {q(cap)}, {q(alt)}),")
        added += 1
    assert os.stat(py).st_mtime == m0, f"{py.name} changed meanwhile"
    py.write_text("\n".join(lines))
    print(f"wk{wk}: {added} added")
