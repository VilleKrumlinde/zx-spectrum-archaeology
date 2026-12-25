"""Ablation: does the software beam estimate reduce flicker?
Runs the game with and without the four 'JR C,NextSprite' beam checks and
replays every sprite write against the position of the TV beam.
usage: tearing.py trace-binary mem.bin regs.txt workdir"""
import subprocess, collections, sys
TR, MEM, REGS, WORK = sys.argv[1:5]
GOD = ['45:p9269,0', '45:p926a,0', '45:p926b,0', '45:p927c,c9']   # invulnerable players
EV = []
for i in range(200, 1500, 12): EV += [f"{i}:j10", f"{i+4}:j00"]
for i in range(206, 1500, 100): EV += [f"{i}:j11", f"{i+30}:j02"]
def beam(a):
    y = (a >> 8 & 7) | (a >> 2 & 0x38) | (a >> 5 & 0xC0)
    return 14336 + y * 224 + (a & 31) * 4
def run(level, off):
    p = []
    if off:
        for a in (0xA3E6, 0xA3ED, 0xA3F5, 0xA3FC): p += [f"45:p{a:x},0", f"45:p{a+1:x},0"]
    out = f"{WORK}/tear"
    subprocess.run([TR, MEM, REGS, "1400", out, "40:+1", "50:-1", f"45:p8609,{level-1:x}", *GOD, *p, *EV,
                    "contend=1", "prof=300", "wlog=4000-5800@400-1399"], capture_output=True)
    known, cur = {}, collections.defaultdict(list)
    r = collections.Counter()
    def flush():
        if any(0xA447 <= pc <= 0xA823 for ws in cur.values() for _, _, pc in ws):
            r["sprite frames"] += 1; g = 0
            for a, ws in cur.items():
                if a in known:
                    b = beam(a); shown = known[a]; pcs = 0
                    for t, v, pc in ws:
                        if t < b: shown, pcs = v, pc
                    # beam saw an intermediate state left by the eraser (blank where a sprite was and will be)
                    if shown not in (known[a], ws[-1][1]) and 0xA447 <= pcs <= 0xA5D8: g += 1
            r["blanked bytes"] += g; r["frames hit"] += g > 0
        for a, ws in cur.items(): known[a] = ws[-1][1]
        cur.clear()
    for l in open(out + ".wlog"):
        if l[0] == "#": flush(); continue
        t, pc, a, v = l.split(); cur[int(a, 16)].append((int(t), int(v, 16), int(pc, 16)))
    flush(); return dict(r)
if __name__ == "__main__":
    for lv in (1, 2, 3, 5, 8, 12, 16, 25, 30, 50):
        print(lv, "with beam checks", run(lv, 0), "| without", run(lv, 1), flush=True)
