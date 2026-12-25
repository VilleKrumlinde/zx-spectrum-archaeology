"""Tiny Z80 disassembler.  usage: z80dis.py snapshot.z80 START END (hex)"""
import sys
from z80snap import load
R = ["B", "C", "D", "E", "H", "L", "(HL)", "A"]
RP = ["BC", "DE", "HL", "SP"]
RP2 = ["BC", "DE", "HL", "AF"]
CC = ["NZ", "Z", "NC", "C", "PO", "PE", "P", "M"]
ALU = ["ADD A,", "ADC A,", "SUB ", "SBC A,", "AND ", "XOR ", "OR ", "CP "]
ROT = ["RLC", "RRC", "RL", "RR", "SLA", "SRA", "SLL", "SRL"]
X0 = ["RLCA", "RRCA", "RLA", "RRA", "DAA", "CPL", "SCF", "CCF"]

def dis(m, pc):
    """return (length, text)"""
    s = pc
    b = lambda: m[pc & 0xFFFF]
    ix = None
    op = m[pc]; pc += 1
    while op in (0xDD, 0xFD):
        ix = "IX" if op == 0xDD else "IY"
        op = m[pc & 0xFFFF]; pc += 1
    def n():
        nonlocal pc
        v = m[pc & 0xFFFF]; pc += 1
        return f"${v:02X}"
    def nn():
        nonlocal pc
        v = m[pc & 0xFFFF] | m[(pc + 1) & 0xFFFF] << 8; pc += 2
        return f"${v:04X}"
    def rel():
        nonlocal pc
        v = m[pc & 0xFFFF]; pc += 1
        return f"${(pc + (v ^ 128) - 128) & 0xFFFF:04X}"
    def idx():
        nonlocal pc
        v = m[pc & 0xFFFF]; pc += 1
        return f"({ix}{'+' if v < 128 else '-'}${v if v < 128 else 256 - v:02X})"
    mem = None
    def r(i, plain=False):
        nonlocal mem
        if i == 6:
            if ix:
                mem = mem or idx()
                return mem
            return "(HL)"
        if ix and i in (4, 5) and not plain:
            return ix + "HL"[i - 4]
        return R[i]
    hl = ix or "HL"
    rp = lambda t, i: hl if i == 2 else t[i]
    x, y, z = op >> 6, op >> 3 & 7, op & 7
    p, q = y >> 1, y & 1
    if op == 0xCB:
        if ix: mem = idx()
        op = m[pc & 0xFFFF]; pc += 1
        x, y, z = op >> 6, op >> 3 & 7, op & 7
        t = mem if ix else R[z]
        t = f"{ROT[y]} {t}" if x == 0 else f"{['', 'BIT', 'RES', 'SET'][x]} {y},{t}"
        if ix and z != 6 and x != 1: t += "," + R[z]
    elif op == 0xED:
        op = m[pc & 0xFFFF]; pc += 1
        x, y, z = op >> 6, op >> 3 & 7, op & 7
        p, q = y >> 1, y & 1
        t = f"DB $ED,${op:02X}"
        if x == 1:
            if z == 0: t = f"IN {R[y] if y != 6 else 'F'},(C)"
            elif z == 1: t = f"OUT (C),{R[y] if y != 6 else '0'}"
            elif z == 2: t = f"{'ADC' if q else 'SBC'} HL,{RP[p]}"
            elif z == 3: a = nn(); t = f"LD {RP[p]},({a})" if q else f"LD ({a}),{RP[p]}"
            elif z == 4: t = "NEG"
            elif z == 5: t = "RETI" if y == 1 else "RETN"
            elif z == 6: t = f"IM {[0, 0, 1, 2][y & 3]}"
            else: t = ["LD I,A", "LD R,A", "LD A,I", "LD A,R", "RRD", "RLD", "NOP", "NOP"][y]
        elif x == 2 and y >= 4 and z < 4:
            t = [["LDI", "CPI", "INI", "OUTI"], ["LDD", "CPD", "IND", "OUTD"],
                 ["LDIR", "CPIR", "INIR", "OTIR"], ["LDDR", "CPDR", "INDR", "OTDR"]][y - 4][z]
    elif x == 0:
        if z == 0:
            t = "NOP" if y == 0 else "EX AF,AF'" if y == 1 else \
                f"DJNZ {rel()}" if y == 2 else f"JR {rel()}" if y == 3 else f"JR {CC[y-4]},{rel()}"
        elif z == 1: t = f"ADD {hl},{rp(RP, p)}" if q else f"LD {rp(RP, p)},{nn()}"
        elif z == 2:
            t = ["LD (BC),A", "LD A,(BC)", "LD (DE),A", "LD A,(DE)"][y] if y < 4 else \
                f"LD ({nn()}),{hl}" if y == 4 else f"LD {hl},({nn()})" if y == 5 else \
                f"LD ({nn()}),A" if y == 6 else f"LD A,({nn()})"
        elif z == 3: t = f"{'DEC' if q else 'INC'} {rp(RP, p)}"
        elif z == 4: t = f"INC {r(y)}"
        elif z == 5: t = f"DEC {r(y)}"
        elif z == 6: d = r(y); t = f"LD {d},{n()}"
        else: t = X0[y]
    elif x == 1:
        if op == 0x76: t = "HALT"
        else:
            pl = 6 in (y, z)
            d = r(y, pl); t = f"LD {d},{r(z, pl)}"
    elif x == 2: t = ALU[y] + r(z)
    else:
        if z == 0: t = f"RET {CC[y]}"
        elif z == 1: t = f"POP {rp(RP2, p)}" if not q else ["RET", "EXX", f"JP ({hl})", f"LD SP,{hl}"][p]
        elif z == 2: t = f"JP {CC[y]},{nn()}"
        elif z == 3:
            t = f"JP {nn()}" if y == 0 else f"OUT ({n()}),A" if y == 2 else f"IN A,({n()})" if y == 3 else \
                f"EX (SP),{hl}" if y == 4 else ["EX DE,HL", "DI", "EI"][y - 5]
        elif z == 4: t = f"CALL {CC[y]},{nn()}"
        elif z == 5: t = f"PUSH {rp(RP2, p)}" if not q else f"CALL {nn()}"
        elif z == 6: t = ALU[y] + n()
        else: t = f"RST ${y * 8:02X}"
    return pc - s, t

def listing(m, a, end):
    while a < end:
        l, t = dis(m, a)
        yield a, bytes(m[(a + i) & 0xFFFF] for i in range(l)), t
        a += l

if __name__ == "__main__":
    _, m = load(sys.argv[1])
    m += bytes(8)
    for a, b, t in listing(m, int(sys.argv[2], 16), int(sys.argv[3], 16)):
        print(f"{a:04X}  {b.hex(' ').upper():12}  {t}")
