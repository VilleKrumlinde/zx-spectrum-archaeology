/* Headless 48K Spectrum host: runs a snapshot, scripts the keyboard, and
   records coverage, T-state profile and memory writes.
   build: cc -O2 -o trace trace.c     (see README) */
#include "z80emu.h"
#define FRAME 69888
static u8 keys[8], joy;          /* active-low half rows, Kempston byte */
static uint64_t cnt[65536], tst[65536], wcnt[65536];
static u16 cur, wpc[65536], opbytes;
static long border_changes, rom_writes, outs; static u8 border;
static uint64_t isr_t, n_isr[4], s_isr[4], m_isr[4]; static int isr_kind; static long loops;
static FILE *tl, *pl, *wlog; static unsigned probe[32]; static int np; static u16 wlo, whi;
static uint64_t frame_start;
/* ULA contention, approximate: z.t is the start of the current instruction */
static int contend;
static void ula(u16 a) {
  if (!contend || (a & 0xC000) != 0x4000) return;
  long q = (long)(z.t - frame_start) - 14335;
  if (q >= 0 && q < 192 * 224 && q % 224 < 128) z.t += "\6\5\4\3\2\1\0\0"[q & 7];
}
static u8 rd(u16 a) { ula(a); return mem[a]; }
static void wr(u16 a, u8 v) {
  ula(a);
  wcnt[a]++; wpc[a] = cur;
  if (wlog && a >= wlo && a < whi) fprintf(wlog, "%llu %04X %04X %02X\n", (unsigned long long)(z.t - frame_start), cur, a, v);
  if (a < 0x4000) { rom_writes++; return; }
  mem[a] = v;
}
static u8 in_(u16 p) {
  if (p & 1) return (p & 0xFF) == 0x1F ? joy : 0xFF;
  u8 v = 0x1F; for (int i = 0; i < 8; i++) if (!(p >> (8 + i) & 1)) v &= keys[i];
  return v | 0xA0;
}
static void out_(u16 p, u8 v) { if (!(p & 1)) { outs++; border = v & 7; } }
static void key(const char *k, int down) {   /* e.g. "q", "sp", "en" */
  static const char *m[8] = {"^zxcv", "asdfg", "qwert", "12345", "09876", "poiuy", "\nlkjh", " .mnb"};
  for (int r = 0; r < 8; r++) { const char *s = strchr(m[r], *k); if (s && *k) { int b = s - m[r];
    if (down) keys[r] &= ~(1 << b); else keys[r] |= 1 << b; } }
}
static void save(const char *fn, void *p, size_t n) { FILE *f = fopen(fn, "wb"); fwrite(p, 1, n, f); fclose(f); }
/* args: mem.bin regs-script frames outprefix [key events "frame:+q" "frame:-q"] [shot=N] [wlog=lo-hi@f0-f1] */
int main(int c, char **v) {
  z80_init(); memset(keys, 0x1F, 8);
  FILE *f = fopen(v[1], "rb"); if (fread(mem, 1, 65536, f) != 65536) return 1; fclose(f);
  mem[0] = 0xF3;                         /* only ROM byte the game needs (IM2 trick) */
  FILE *r = fopen(v[2], "r"); char n[16]; unsigned x;
  while (fscanf(r, "%15s %x", n, &x) == 2) {
#define S(s, l) if (!strcmp(n, s)) l = x;
    S("a", z.af.b.h) S("f", z.af.b.l) S("bc", z.bc.w) S("de", z.de.w) S("hl", z.hl.w) S("pc", z.pc) S("sp", z.sp)
    S("i", z.i) S("r", z.r) S("bc_", z.bc2.w) S("de_", z.de2.w) S("hl_", z.hl2.w) S("a_", z.af2.b.h) S("f_", z.af2.b.l)
    S("ix", z.ix.w) S("iy", z.iy.w) S("iff1", z.iff1) S("iff2", z.iff2) S("im", z.im)
  }
  int frames = atoi(v[3]), shot = 0, l0 = 0, l1 = -1, prof = 0; char fn[256]; unsigned a, b;
  for (int i = 5; i < c; i++) { sscanf(v[i], "shot=%d", &shot); sscanf(v[i], "prof=%d", &prof);
    if (sscanf(v[i], "wlog=%x-%x@%d-%d", &a, &b, &l0, &l1) == 4) wlo = a, whi = b;
    if (np < 32 && sscanf(v[i], "probe=%x", &probe[np]) == 1) np++;
    sscanf(v[i], "contend=%d", &contend);
    unsigned pa, pv; if (sscanf(v[i], "poke=%x,%x", &pa, &pv) == 2) mem[pa] = pv; }
  snprintf(fn, 256, "%s.isr", v[4]); tl = fopen(fn, "w"); snprintf(fn, 256, "%s.probe", v[4]); pl = np ? fopen(fn, "w") : 0; snprintf(fn, 256, "%s.wlog", v[4]); FILE *lf = l1 >= 0 ? fopen(fn, "w") : 0;
  for (int fr = 0; fr < frames; fr++) {
    for (int i = 5; i < c; i++) { int k; char s, ch; if (sscanf(v[i], "%d:%c%c", &k, &s, &ch) == 3 && k == fr) { char q[2] = {ch, 0}; key(q, s == '+'); } }
    for (int i = 5; i < c; i++) { int k; unsigned j; if (sscanf(v[i], "%d:j%x", &k, &j) == 2 && k == fr) joy = j;
      unsigned pa, pv; if (sscanf(v[i], "%d:p%x,%x", &k, &pa, &pv) == 3 && k == fr) mem[pa] = pv; }
    frame_start = z.t; uint64_t end = (uint64_t)(fr + 1) * FRAME;
    wlog = lf && fr >= l0 && fr <= l1 ? lf : 0; if (wlog) fprintf(wlog, "# frame %d\n", fr);
    if (z.t < end) z80_int();
    while (z.t < end) { cur = z.pc; uint64_t t = z.t;
      if (cur == 0x8D72) { isr_t = t; isr_kind = 0; } if (cur == 0xA3AD) isr_kind |= 1; if (cur == 0xB62C) isr_kind |= 2; if (cur == 0x8D0C) loops++;
      for (int i = 0; i < np && fr >= prof; i++) if (cur == probe[i]) fprintf(pl, "%d %04X %llu %02X %02X %02X %04X %04X %04X\n", fr, cur, (unsigned long long)(t - frame_start), A, B, C, z.de.w, z.hl.w, z.iy.w);
      if (cur == 0x8DA0 && isr_t && fr >= prof) { uint64_t d = t - isr_t; n_isr[isr_kind]++; s_isr[isr_kind] += d; if (d > m_isr[isr_kind]) m_isr[isr_kind] = d; if (tl) fprintf(tl, "%d %d %llu\n", fr, isr_kind, (unsigned long long)d); isr_t = 0; }
      if (cur < 0x4000 && cur != 0) { fprintf(stderr, "ROM exec %04X frame %d sp %04X\n", cur, fr, z.sp); goto done; }
      z80_step(); if (fr >= prof) { cnt[cur]++; tst[cur] += z.t - t; } }
    if (shot && fr % shot == 0) { snprintf(fn, 256, "%s.%05d.scr", v[4], fr); save(fn, mem + 0x4000, 6912); }
  }
done:
  snprintf(fn, 256, "%s.mem", v[4]); save(fn, mem, 65536);
  snprintf(fn, 256, "%s.cnt", v[4]); save(fn, cnt, sizeof cnt);
  snprintf(fn, 256, "%s.tst", v[4]); save(fn, tst, sizeof tst);
  snprintf(fn, 256, "%s.wcnt", v[4]); save(fn, wcnt, sizeof wcnt);
  printf("pc %04X sp %04X outs %ld romwrites %ld halted %d\n", z.pc, z.sp, outs, rom_writes, z.halted);
  for (int i = 0; i < 4; i++) if (n_isr[i]) printf("interrupt kind %d (1=sprites 2=bubbles): n=%llu avg=%llu max=%llu T (frame=69888)\n", i, (unsigned long long)n_isr[i], (unsigned long long)(s_isr[i] / n_isr[i]), (unsigned long long)m_isr[i]);
  printf("game-logic passes: %ld in %d frames\n", loops, frames);
}
