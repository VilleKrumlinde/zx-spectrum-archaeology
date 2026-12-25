/* Compact Z80 core with T-state counting (uncontended). Flags 3/5 are only
   approximated; nothing in the game reads them. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t u8; typedef uint16_t u16;
typedef union { struct { u8 l, h; } b; u16 w; } rp;
typedef struct {
  rp af, bc, de, hl, af2, bc2, de2, hl2, ix, iy; u16 sp, pc;
  u8 i, r, iff1, iff2, im, halted; uint64_t t;
} Z80;
static Z80 z;
static u8 mem[65536];
/* supplied by the host program */
static u8 rd(u16 a); static void wr(u16 a, u8 v); static u8 in_(u16 p); static void out_(u16 p, u8 v);

#define A z.af.b.h
#define F z.af.b.l
#define B z.bc.b.h
#define C z.bc.b.l
#define D z.de.b.h
#define E z.de.b.l
#define H z.hl.b.h
#define L z.hl.b.l
enum { CF = 1, NF = 2, PF = 4, HF = 16, ZF = 64, SF = 128 };
static u8 szp[256];
static void z80_init(void) {
  for (int i = 0; i < 256; i++) { int p = 0; for (int b = 0; b < 8; b++) p ^= i >> b & 1;
    szp[i] = (i & 0xA8) | (i ? 0 : ZF) | (p ? 0 : PF); }
}
#define SZ(v) (szp[v] & ~PF)
static u8 fetch(void) { return rd(z.pc++); }
static u16 fetch16(void) { u16 l = fetch(); return l | fetch() << 8; }
static u16 rd16(u16 a) { u16 l = rd(a); return l | rd(a + 1) << 8; }
static void wr16(u16 a, u16 v) { wr(a, v); wr(a + 1, v >> 8); }
static void push(u16 v) { z.sp -= 2; wr16(z.sp, v); }
static u16 pop(void) { u16 v = rd16(z.sp); z.sp += 2; return v; }
static void alu(int op, u8 v) {
  int c = F & CF, r;
  switch (op) {
    case 0: c = 0; case 1: r = A + v + c;
      F = SZ((u8)r) | (r >> 8 & CF) | ((A ^ v ^ r) & HF) | ((~(A ^ v) & (A ^ r) & 0x80) >> 5); A = r; break;
    case 2: case 7: c = 0; case 3: r = A - v - c;
      F = SZ((u8)r) | (r >> 8 & CF) | ((A ^ v ^ r) & HF) | (((A ^ v) & (A ^ r) & 0x80) >> 5) | NF;
      if (op != 7) A = r; break;
    case 4: A &= v; F = szp[A] | HF; break;
    case 5: A ^= v; F = szp[A]; break;
    case 6: A |= v; F = szp[A]; break;
  }
}
static u8 inc8(u8 v) { v++; F = (F & CF) | SZ(v) | ((v & 15) ? 0 : HF) | (v == 0x80 ? PF : 0); return v; }
static u8 dec8(u8 v) { v--; F = (F & CF) | SZ(v) | ((v & 15) == 15 ? HF : 0) | (v == 0x7F ? PF : 0) | NF; return v; }
static u8 rot(int op, u8 v) {
  int c = 0;
  switch (op) {
    case 0: c = v >> 7; v = v << 1 | c; break;
    case 1: c = v & 1; v = v >> 1 | c << 7; break;
    case 2: c = v >> 7; v = v << 1 | (F & CF); break;
    case 3: c = v & 1; v = v >> 1 | (F & CF) << 7; break;
    case 4: c = v >> 7; v <<= 1; break;
    case 5: c = v & 1; v = v >> 1 | (v & 0x80); break;
    case 6: c = v >> 7; v = v << 1 | 1; break;
    case 7: c = v & 1; v >>= 1; break;
  }
  F = szp[v] | c; return v;
}
static u16 add16(u16 a, u16 b) {
  uint32_t r = a + b; F = (F & (SF | ZF | PF)) | (r >> 16 & CF) | ((a ^ b ^ r) >> 8 & HF); return r;
}
static int cond(int c) {
  static const u8 m[4] = {ZF, CF, PF, SF}; return !!(F & m[c >> 1]) == (c & 1);
}
static void ed(void) {
  u8 op = fetch(); int y = op >> 3 & 7, k = op & 7, p = y >> 1; z.r++;
  u16 *rr[4] = {&z.bc.w, &z.de.w, &z.hl.w, &z.sp};
  u8 dummy = 0, *r8[8] = {&B, &C, &D, &E, &H, &L, &dummy, &A};
  if (op >= 0x40 && op < 0x80) switch (k) {
    case 0: *r8[y] = in_(z.bc.w); F = (F & CF) | szp[*r8[y]]; z.t += 12; break;
    case 1: out_(z.bc.w, y == 6 ? 0 : *r8[y]); z.t += 12; break;
    case 2: { int c = F & CF, a = z.hl.w, b = *rr[p], r = (y & 1) ? a + b + c : a - b - c;
      F = (r >> 8 & 0xA8) | ((u16)r ? 0 : ZF) | (r >> 16 & CF) | ((a ^ b ^ r) >> 8 & HF) |
          (((y & 1) ? ~(a ^ b) & (a ^ r) : (a ^ b) & (a ^ r)) >> 13 & PF) | ((y & 1) ? 0 : NF);
      z.hl.w = r; z.t += 15; break; }
    case 3: { u16 a = fetch16(); if (y & 1) *rr[p] = rd16(a); else wr16(a, *rr[p]); z.t += 20; break; }
    case 4: { u8 v = A; A = 0; alu(2, v); z.t += 8; break; }
    case 5: z.pc = pop(); z.iff1 = z.iff2; z.t += 14; break;
    case 6: z.im = "\0\0\1\2"[y & 3]; z.t += 8; break;
    case 7:
      if (y == 0) z.i = A; else if (y == 1) z.r = A;
      else if (y == 2 || y == 3) { A = y == 2 ? z.i : z.r; F = (F & CF) | SZ(A) | (z.iff2 ? PF : 0); }
      else if (y == 4) { u8 v = rd(z.hl.w); wr(z.hl.w, A << 4 | v >> 4); A = (A & 0xF0) | (v & 15); F = (F & CF) | szp[A]; z.t += 9; }
      else if (y == 5) { u8 v = rd(z.hl.w); wr(z.hl.w, v << 4 | (A & 15)); A = (A & 0xF0) | v >> 4; F = (F & CF) | szp[A]; z.t += 9; }
      z.t += 9; break;
  } else if (op >= 0xA0 && op < 0xC0 && k < 4) {
    int d = (y & 1) ? -1 : 1, rep = y >= 6, again = 0;
    z.t += 16;
    if (k == 0) { wr(z.de.w, rd(z.hl.w)); z.hl.w += d; z.de.w += d; z.bc.w--;
      F = (F & (SF | ZF | CF)) | (z.bc.w ? PF : 0); again = z.bc.w != 0; }
    else if (k == 1) { u8 v = rd(z.hl.w), r = A - v; z.hl.w += d; z.bc.w--;
      F = (F & CF) | SZ(r) | ((A ^ v ^ r) & HF) | (z.bc.w ? PF : 0) | NF; again = z.bc.w && r; }
    else if (k == 2) { wr(z.hl.w, in_(z.bc.w)); z.hl.w += d; B--; F = SZ(B) | NF; again = B; }
    else { u8 v = rd(z.hl.w); B--; out_(z.bc.w, v); z.hl.w += d; F = SZ(B) | NF; again = B; }
    if (rep && again) { z.pc -= 2; z.t += 5; }
  } else { fprintf(stderr, "bad ED %02X at %04X\n", op, z.pc - 2); exit(3); }
}
static void z80_step(void) {
  if (z.halted) { z.t += 4; return; }
  rp *ix = &z.hl; int pre = 0; u8 op = fetch(); z.r = (z.r & 0x80) | ((z.r + 1) & 0x7F);
  while (op == 0xDD || op == 0xFD) { ix = op == 0xDD ? &z.ix : &z.iy; pre = 1; z.t += 4; op = fetch(); }
  int x = op >> 6, y = op >> 3 & 7, k = op & 7, p = y >> 1, q = y & 1;
  u8 *r8[8] = {&B, &C, &D, &E, &ix->b.h, &ix->b.l, 0, &A};
  u8 *n8[8] = {&B, &C, &D, &E, &H, &L, 0, &A};
  u16 *rr[4] = {&z.bc.w, &z.de.w, &ix->w, &z.sp}, ea = z.hl.w;
#define EA() do { if (pre) { ea = ix->w + (int8_t)fetch(); z.t += 8; } } while (0)
  if (op == 0xCB) {
    if (pre) ea = ix->w + (int8_t)fetch();
    op = fetch(); x = op >> 6; y = op >> 3 & 7; k = op & 7;
    int m = pre || k == 6; u8 v = m ? rd(ea) : *n8[k];
    z.t += m ? (x == 1 ? 12 : 15) : 8; if (pre) z.t += 4;
    if (x == 1) { u8 b = v & 1 << y; F = (F & CF) | HF | SZ(b) | (b ? 0 : PF); return; }
    v = x == 0 ? rot(y, v) : x == 2 ? v & ~(1 << y) : v | 1 << y;
    if (m) wr(ea, v); if (k != 6) *n8[k] = v;
    return;
  }
  if (op == 0xED) { ed(); return; }
  if (x == 0) switch (k) {
    case 0:
      if (y == 0) z.t += 4;
      else if (y == 1) { rp t = z.af; z.af = z.af2; z.af2 = t; z.t += 4; }
      else { int8_t d = fetch(); int go = y == 2 ? --B != 0 : y == 3 ? 1 : cond(y - 4);
        z.t += (y == 2 ? 8 : 7); if (go) { z.pc += d; z.t += 5; } }
      break;
    case 1: if (q) { ix->w = add16(ix->w, *rr[p]); z.t += 11; } else { *rr[p] = fetch16(); z.t += 10; } break;
    case 2: {
      if (y < 4) { u16 a = (y < 2) ? z.bc.w : z.de.w; if (q) A = rd(a); else wr(a, A); z.t += 7; }
      else { u16 a = fetch16();
        if (y == 4) wr16(a, ix->w), z.t += 16; else if (y == 5) ix->w = rd16(a), z.t += 16;
        else if (y == 6) wr(a, A), z.t += 13; else A = rd(a), z.t += 13; } break; }
    case 3: *rr[p] += q ? -1 : 1; z.t += 6; break;
    case 4: case 5: if (y == 6) { EA(); u8 v = rd(ea); wr(ea, k == 4 ? inc8(v) : dec8(v)); z.t += 11; }
      else { *r8[y] = k == 4 ? inc8(*r8[y]) : dec8(*r8[y]); z.t += 4; } break;
    case 6: if (y == 6) { EA(); if (pre) z.t -= 3; wr(ea, fetch()); z.t += 10; } else { *r8[y] = fetch(); z.t += 7; } break;
    case 7: { z.t += 4; u8 f = F & (SF | ZF | PF);
      if (y < 4) { A = rot(y, A); F = f | (F & CF); }
      else if (y == 4) { u8 a = A, c = F & CF, d = 0; if ((F & HF) || (a & 15) > 9) d = 6;
        if (c || a > 0x99) { d |= 0x60; c = CF; } A = (F & NF) ? a - d : a + d;
        F = szp[A] | c | (F & NF) | ((a ^ A) & HF); }
      else if (y == 5) { A = ~A; F |= HF | NF; }
      else if (y == 6) F = f | CF; else F = f | ((F & CF) ? HF : CF); }
  } else if (x == 1) {
    if (op == 0x76) { z.halted = 1; z.t += 4; }
    else if (k == 6) { EA(); *n8[y] = rd(ea); z.t += 7; }
    else if (y == 6) { EA(); wr(ea, *n8[k]); z.t += 7; }
    else { *r8[y] = *r8[k]; z.t += 4; }
  } else if (x == 2) {
    if (k == 6) { EA(); alu(y, rd(ea)); z.t += 7; } else { alu(y, *r8[k]); z.t += 4; }
  } else switch (k) {
    case 0: z.t += 5; if (cond(y)) { z.pc = pop(); z.t += 6; } break;
    case 1:
      if (!q) { u16 v = pop(); if (p == 3) z.af.w = v; else *rr[p] = v; z.t += 10; }
      else if (p == 0) { z.pc = pop(); z.t += 10; }
      else if (p == 1) { rp t; t = z.bc; z.bc = z.bc2; z.bc2 = t; t = z.de; z.de = z.de2; z.de2 = t;
        t = z.hl; z.hl = z.hl2; z.hl2 = t; z.t += 4; }
      else if (p == 2) { z.pc = ix->w; z.t += 4; } else { z.sp = ix->w; z.t += 6; }
      break;
    case 2: { u16 a = fetch16(); if (cond(y)) z.pc = a; z.t += 10; break; }
    case 3:
      if (y == 0) { z.pc = fetch16(); z.t += 10; }
      else if (y == 2) { out_(A << 8 | fetch(), A); z.t += 11; }
      else if (y == 3) { u8 n = fetch(); A = in_(A << 8 | n); z.t += 11; }
      else if (y == 4) { u16 v = rd16(z.sp); wr16(z.sp, ix->w); ix->w = v; z.t += 19; }
      else if (y == 5) { u16 t = z.de.w; z.de.w = z.hl.w; z.hl.w = t; z.t += 4; }
      else { z.iff1 = z.iff2 = y == 7; z.t += 4; }
      break;
    case 4: { u16 a = fetch16(); z.t += 10; if (cond(y)) { push(z.pc); z.pc = a; z.t += 7; } break; }
    case 5: if (!q) { push(p == 3 ? z.af.w : *rr[p]); z.t += 11; }
      else { u16 a = fetch16(); push(z.pc); z.pc = a; z.t += 17; } break;
    case 6: alu(y, fetch()); z.t += 7; break;
    case 7: push(z.pc); z.pc = y * 8; z.t += 11; break;
  }
}
static void z80_int(void) {
  if (!z.iff1) return;
  z.iff1 = z.iff2 = 0; if (z.halted) z.halted = 0;
  push(z.pc);
  if (z.im == 2) { z.pc = rd16(z.i << 8 | 0xFF); z.t += 19; } else { z.pc = 0x38; z.t += 13; }
}
