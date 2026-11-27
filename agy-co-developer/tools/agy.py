#!/usr/bin/env python3
"""agy.py: work with Gemini through the agy CLI as a co-developer, with one remembered conversation per role.

  python3 agy.py ask ROLE BRIEF [--new] [--schema FILE] [--model M] [--read DIR | --edit DIR] [--timeout SEC]
  python3 agy.py status                  every role: conversation, calls, tokens, last answer
  python3 agy.py forget ROLE             drop a role's conversation; the next ask starts fresh

ROLE    any short name: reviewer, advisor, dev, critic, reader-1 ... Each role keeps its own agy conversation,
        so later asks send only what is new and agy still remembers the project.
BRIEF   a file with the message, or - for stdin.
--new   start a fresh conversation for this role (an unbiased second opinion, or a conversation that got long).
--schema  a JSON Schema file; agy must answer with JSON that fits it (saved as NNN-answer.json).
--read DIR  agy may read files in DIR (and nothing is to be changed). Default: agy works in an empty room and
            is told to use no tools, because everything it needs is in the brief.
--edit DIR  agy may edit files in DIR. DIR must be a git checkout with no uncommitted changes, so every change
            it makes shows up in `git diff` for review. Use a separate worktree.

Records: $AGY_HOME, else ./.agy  (sessions.json, usage.jsonl, ROLE/NNN-brief.md, ROLE/NNN-answer.md|json, room/).
Exit codes: 0 answer saved and printed · 2 agy failed or answered empty · 3 usage quota hit (wait for the reset).
Python 3 standard library only.
"""
import contextlib, datetime, json, os, pathlib, re, subprocess, sys
try:
    import fcntl
except ImportError:                # Windows: no lock; run one ask at a time there
    fcntl = None

HOME = pathlib.Path(os.environ.get("AGY_HOME") or ".agy").resolve()
SESSIONS = HOME / "sessions.json"
USAGE = HOME / "usage.jsonl"
ROOM = HOME / "room"
MODEL = os.environ.get("AGY_MODEL", "gemini-4-neon-high")
ARG_LIMIT = 800_000           # macOS ARG_MAX is about 1 MB; a bigger brief goes through a file in the room
LONG = 150_000                # input tokens of one call; past this a resumed conversation is getting expensive

NO_TOOLS = ("Do not use any tools: do not read, create or edit files, do not run commands, do not search the web. "
            "Everything you need is in this message. Answer only in text.\n\n")
READ_ONLY = ("You may read files in this folder to answer. Do not create, edit or delete files, and do not run commands "
             "that change anything. Read only what you need.\n\n")
EDIT = ("You may edit files in this folder to do the task. Do not commit, push, delete files or touch anything the task "
        "does not need. End your answer with the list of files you changed and one line on each change.\n\n")


def last_json(text):
    """The JSON object that ends the answer (agy may write a few lines of prose before it)."""
    dec = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, end = dec.raw_decode(text, i)
            except json.JSONDecodeError:
                continue
            if not text[end:].strip().strip("`"):
                return obj
    return None


def load():
    return json.loads(SESSIONS.read_text()) if SESSIONS.exists() else {}


def save(s):
    SESSIONS.write_text(json.dumps(s, indent=1))


@contextlib.contextmanager
def locked():
    """Parallel asks (different roles) each update sessions.json: re-read it under a lock, so none overwrites another."""
    HOME.mkdir(parents=True, exist_ok=True)
    with open(HOME / ".lock", "w") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


def git_clean(d):
    r = subprocess.run(["git", "-C", str(d), "status", "--porcelain"], capture_output=True, text=True)
    return r.returncode == 0 and not r.stdout.strip()


def ask(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    role, brief_arg, opts = argv[0], argv[1], argv[2:]
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,40}", role):
        sys.exit("ROLE: letters, digits, . _ - only")
    flag = lambda k: k in opts
    val = lambda k, d=None: opts[opts.index(k) + 1] if k in opts and opts.index(k) + 1 < len(opts) else d
    brief = sys.stdin.read() if brief_arg == "-" else pathlib.Path(brief_arg).read_text()
    if not brief.strip():
        sys.exit("empty brief")

    HOME.mkdir(parents=True, exist_ok=True); ROOM.mkdir(exist_ok=True)
    S = load()
    sess = S.get(role, {})
    if flag("--new"):
        sess = {}
    model = val("--model") or sess.get("model") or MODEL

    if flag("--edit"):
        cwd = pathlib.Path(val("--edit")).resolve()
        if not git_clean(cwd):
            sys.exit(f"--edit needs a git checkout with no uncommitted changes: {cwd}\n"
                     "Make a worktree first: git worktree add ../agy-work -b agy/<task>")
        prefix = EDIT
    elif flag("--read"):
        cwd, prefix = pathlib.Path(val("--read")).resolve(), READ_ONLY
    else:
        cwd, prefix = ROOM, NO_TOOLS

    folder = HOME / role
    folder.mkdir(exist_ok=True)
    n = 1 + max([int(p.name[:3]) for p in folder.glob("[0-9][0-9][0-9]-brief.md")] or [0])
    tag = f"{n:03d}"
    (folder / f"{tag}-brief.md").write_text(brief)

    if flag("--schema"):
        prefix += "Answer with only the JSON object that fits the given schema: no text before or after it.\n\n"
    message = prefix + brief
    if len(message.encode()) > ARG_LIMIT:            # too big for one command-line argument
        big = ROOM / f"{role}-{tag}-brief.md"
        big.write_text(brief)
        message = (f"Read the file {big} (read only; do not change any file), then follow it. "
                   + ("Apart from reading that file, use no tools." if prefix is NO_TOOLS else prefix))

    cmd = ["agy", "-p", message, "--model", model, "--output-format", "json", "--print-timeout", f"{val('--timeout', '1500')}s"]
    if sess.get("conversation"):
        cmd += ["--conversation", sess["conversation"]]
    if flag("--schema"):
        cmd += ["--json-schema", str(pathlib.Path(val("--schema")).resolve())]
    started = datetime.datetime.now()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    (folder / f"{tag}-raw.json").write_text(r.stdout)
    if r.stderr.strip():
        (folder / f"{tag}-err.txt").write_text(r.stderr)

    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError:
        d = {}
    text = (d.get("response") or "").strip()
    blob = " ".join([text, str(d.get("error", "")), r.stderr, r.stdout if not d else ""])
    if re.search(r"\b429\b|Resets in|quota|RESOURCE_EXHAUSTED", blob, re.I) and d.get("status") != "SUCCESS":
        reset = re.search(r"Resets in[^\n.]*", blob)
        print(f"QUOTA: {reset.group(0) if reset else 'usage limit hit'}. Nothing saved as an answer; ask again after the reset.")
        sys.exit(3)
    if d.get("status") != "SUCCESS" or not text:
        print(f"FAILED (status {d.get('status')!r}, exit {r.returncode}). See {folder / (tag + '-raw.json')} and -err.txt")
        print((str(d.get("error") or "") or r.stderr or r.stdout)[:600])
        sys.exit(2)

    obj = last_json(text) if flag("--schema") else None
    if obj is not None:
        out = folder / f"{tag}-answer.json"
        out.write_text(json.dumps(obj, ensure_ascii=False, indent=1))
        text = out.read_text()
    else:
        out = folder / f"{tag}-answer.md"
        out.write_text(text)

    u = d.get("usage") or {}
    sess.update(conversation=d.get("conversation_id") or sess.get("conversation"), model=model,
                calls=sess.get("calls", 0) + 1, tokens=sess.get("tokens", 0) + int(u.get("total_tokens") or 0),
                last_input=int(u.get("input_tokens") or 0), last=started.isoformat(timespec="seconds"), last_answer=str(out))
    with locked():
        S = load()
        S[role] = sess
        save(S)
    with USAGE.open("a") as f:
        f.write(json.dumps(dict(time=sess["last"], role=role, call=tag, model=model, conversation=sess["conversation"],
                                seconds=round(d.get("duration_seconds") or 0), usage=u, brief_bytes=len(brief.encode()))) + "\n")

    print(f"[{role} {tag} · {model} · {round(d.get('duration_seconds') or 0)} s · in {u.get('input_tokens')} "
          f"(cached {u.get('cache_read_tokens')}) · out {u.get('output_tokens')} · saved {out}]")
    if sess["last_input"] > LONG:
        print(f"[note: this conversation now replays {sess['last_input']} input tokens per call. "
              f"Consider: forget {role}, then a fresh conversation with a short state-of-play brief]")
    if flag("--edit"):
        st = subprocess.run(["git", "-C", str(cwd), "status", "--short"], capture_output=True, text=True).stdout
        print("[files changed by agy]\n" + (st or "(none)"))
    print(text)


def status():
    S = load()
    if not S:
        return print(f"no conversations yet ({HOME})")
    for role, s in sorted(S.items()):
        warn = "  ← long: consider forget + fresh brief" if s.get("last_input", 0) > LONG else ""
        print(f"{role:14} {s.get('model', '?'):22} calls {s.get('calls', 0):3}  tokens {s.get('tokens', 0):>9,}  "
              f"last {s.get('last', '?')}  conv {str(s.get('conversation'))[:8]}{warn}")
    print(f"records: {HOME}")


def forget(role):
    with locked():
        S = load()
        if S.pop(role, None) is None:
            return print(f"no conversation for {role}")
        save(S)
    print(f"{role}: forgotten; its briefs and answers stay in {HOME / role}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "ask":
        ask(sys.argv[2:])
    elif cmd == "status":
        status()
    elif cmd == "forget" and len(sys.argv) > 2:
        forget(sys.argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
