"""Print every spoken line (data-say) of a built page, one per line.

Use it to prove a change to speech.py does not change other units' narration:
    for u in 09 10 11; do python3 build.py $u; python3 tools/says.py wk$u/index.html > /tmp/before-$u.txt; done
    ... edit speech.py ...
    for u in 09 10 11; do python3 build.py $u; python3 tools/says.py wk$u/index.html | diff /tmp/before-$u.txt - ; done
Any difference means those lines must be voiced again; only accept it if it is an improvement.
"""
import html
import pathlib
import re
import sys

s = pathlib.Path(sys.argv[1]).read_text()
for m in re.finditer(r'data-say="([^"]*)"', s):
    print(html.unescape(m.group(1)))
