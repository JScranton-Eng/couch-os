#!/usr/bin/python3
"""CouchOS: Bluetooth settings for game controllers (run at image build time).

  FastConnectable    = true    controllers reconnect quicker when switched on
  JustWorksRepairing = always  a controller that lost its pairing (e.g. it was used with a
                               phone or an Xbox since) can pair again from its pairing
                               button without anyone confirming it on screen
  AutoEnable         = true    the adapter is on after every boot and wake
"""
import re
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else "/etc/bluetooth/main.conf"
WANT = {"General": {"FastConnectable": "true", "JustWorksRepairing": "always"},
        "Policy": {"AutoEnable": "true"}}

try:
    lines = open(PATH).read().splitlines()
except FileNotFoundError:
    lines = []
section, seen, out = None, set(), []
for line in lines:
    m = re.match(r"\s*\[(\w+)\]", line)
    if m:
        # add keys this section was missing before the next section starts
        for k, v in WANT.get(section, {}).items():
            if (section, k) not in seen:
                out.append(f"{k} = {v}")
                seen.add((section, k))
        section = m.group(1)
        out.append(line)
        continue
    m = re.match(r"\s*#?\s*(\w+)\s*=", line)
    if m and section in WANT and m.group(1) in WANT[section]:
        k = m.group(1)
        if (section, k) not in seen:
            out.append(f"{k} = {WANT[section][k]}")
            seen.add((section, k))
        continue          # drop duplicates and the commented-out default
    out.append(line)
for k, v in WANT.get(section, {}).items():
    if (section, k) not in seen:
        out.append(f"{k} = {v}")
        seen.add((section, k))
for sec, keys in WANT.items():          # sections that didn't exist at all
    missing = [(k, v) for k, v in keys.items() if (sec, k) not in seen]
    if missing:
        out += ["", f"[{sec}]"] + [f"{k} = {v}" for k, v in missing]
open(PATH, "w").write("\n".join(out) + "\n")
