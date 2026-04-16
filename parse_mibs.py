import re
import os

mib_files = [f for f in os.listdir("rs") if f.endswith(".mi2")]
mibs = {}

for f in mib_files:
    with open(os.path.join("rs", f), "r", encoding="utf-8", errors="ignore") as file:
        lines = file.readlines()
        
        current_obj = None
        for i, line in enumerate(lines):
            line = line.strip()
            # Match OBJECT-TYPE, OBJECT IDENTIFIER
            m = re.match(r"^([a-zA-Z0-9_-]+)\s+(OBJECT-TYPE|OBJECT IDENTIFIER|NOTIFICATION-TYPE).*", line)
            if m:
                current_obj = m.group(1)
            
            # Match ::= { parent 123 }
            m2 = re.match(r"^::=\s*\{\s*([a-zA-Z0-9_-]+)\s+(\d+)\s*\}", line)
            if not m2 and current_obj:
                # sometimes on the same line or previous multiple lines
                m2 = re.search(r"::=\s*\{\s*([a-zA-Z0-9_-]+)\s+(\d+)\s*\}", line)
            
            if m2 and current_obj:
                mibs[current_obj] = (m2.group(1), m2.group(2))
                current_obj = None

def resolve(name):
    if name not in mibs:
        return name
    parent, num = mibs[name]
    if parent == "enterprises": return "1.3.6.1.4.1." + num
    if parent == "rohde-schwarz": return "1.3.6.1.4.1.2566." + num # assuming RS enterprise is 2566
    if "rs" not in name.lower() and parent not in mibs:
        return ""
    
    parent_res = resolve(parent)
    if not parent_res:
        return "?." + num
    return parent_res + "." + num

topics = ["fwdpower", "reflpower", "amp", "liquid", "temperatur", "status", "cool", "drawer", "power"]
for name in sorted(mibs.keys()):
    nl = name.lower()
    if any(t in nl for t in topics) and ("sensor" not in nl):
        print(f"{name}: {resolve(name)}")

