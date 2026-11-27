"""UART kaydi analizi. Dosyayi ASLA degistirmez, yalnizca okur.

Kesim: BASLADI satiri ya da T'nin geriye gitmesi karti yeniden baslatmis sayilir.
Sureklilik kurali (son T - ilk T ile (gecerli T satiri - 1) x 1000 ms farki) her kesimde
ayri uygulanir, en buyuk fark gosterilir. Tek kesimli kayitta kural aynen eski haliyle calisir.

Kullanim:  python uart_log.py uart_kayit.txt
"""
import collections
import sys
from dataclasses import dataclass, field

import protocol as p
from measurement import _read_text

CONT_LIMIT_MS = 2000


@dataclass
class Segment:
    n: int = 0
    first_t: int = None
    last_t: int = None
    jumps: int = 0
    prev_say: int = None

    @property
    def diff(self):
        if self.n < 2:
            return None
        return abs((self.last_t - self.first_t) - (self.n - 1) * 1000)


@dataclass
class Summary:
    total: int = 0        # bos olmayan satir
    valid: int = 0
    bad: int = 0
    blank: int = 0
    kinds: collections.Counter = field(default_factory=collections.Counter)
    bad_lines: list = field(default_factory=list)   # (satir no, neden, icerik)
    segments: list = field(default_factory=list)
    n_say: int = 0
    first_t: int = None
    last_t: int = None
    error: str = None

    @property
    def say_jumps(self):
        return sum(g.jumps for g in self.segments)

    @property
    def cont_diff(self):
        d = [g.diff for g in self.segments if g.diff is not None]
        return max(d) if d else None          # None = olculmedi

    @property
    def cont_whole(self):
        """Kural tum dosyaya tek parca uygulanirsa (yeniden baslatma varsa anlamsiz)."""
        if self.n_say < 2:
            return None
        return abs((self.last_t - self.first_t) - (self.n_say - 1) * 1000)

    @property
    def cont_warn(self):
        return self.cont_diff is not None and self.cont_diff > CONT_LIMIT_MS

    @property
    def pings(self):
        return self.kinds["PING"]

    @property
    def pongs(self):
        return self.kinds["PONG"] + self.kinds["PONG_T"]


def split_lines(text):
    parts = text.split("\r" if ("\n" not in text and "\r" in text) else "\n")
    if parts and parts[-1] == "":
        parts.pop()
    return parts


def analyze_lines(lines):
    s = Summary()
    seg = None
    for no, line in enumerate(lines, 1):
        r = p.parse_line(line)
        if r.kind == "BLANK":
            s.blank += 1
            continue
        s.total += 1
        if not r.ok:
            s.bad += 1
            s.bad_lines.append((no, r.reason, line.strip()[:120]))
            continue
        s.valid += 1
        s.kinds[r.kind] += 1
        if r.kind == "BASLADI":
            seg = None                       # kart yeniden basladi: yeni kesim
        elif r.kind == "SAY":
            t, say = r.data["ms"], r.data["say"]
            if seg is not None and t < seg.last_t:
                seg = None                   # T geriye gitti: yeniden baslatma
            if seg is None:
                seg = Segment()
                s.segments.append(seg)
            seg.n += 1
            seg.first_t = t if seg.first_t is None else seg.first_t
            seg.last_t = t
            if seg.prev_say is not None and say != seg.prev_say + 1:
                seg.jumps += 1
            seg.prev_say = say
            s.n_say += 1
            s.first_t = t if s.first_t is None else s.first_t
            s.last_t = t
    return s


def analyze_file(path):
    text, err = _read_text(path)
    if err:
        s = Summary()
        s.error = err
        return s
    return analyze_lines(split_lines(text))


def fmt_cont(s):
    return "olculmedi" if s.cont_diff is None else f"{s.cont_diff} ms"


def report(s, name=""):
    if s.error:
        return f"{name}: {s.error}"
    out = [f"Dosya: {name}",
           f"Toplam satir (bos haric): {s.total} | Gecerli: {s.valid} | Bozuk: {s.bad} | Bos: {s.blank}"]
    if s.cont_diff is None:
        out.append("Sureklilik: olculmedi (bir kesimde en az 2 gecerli T=<ms>;SAY=<n> satiri gerekir)")
    else:
        for i, g in enumerate(s.segments, 1):
            d = "olculmedi" if g.diff is None else f"{g.diff} ms"
            rng = f"T {g.first_t}..{g.last_t} ms"
            out.append(f"  kesim {i}: {g.n} T satiri, {rng}, fark {d}, SAY atlamasi {g.jumps}")
        verdict = "satir kaciyor olabilir" if s.cont_warn else "sureklilik tamam"
        out.append(f"Sureklilik (kesim bazli, en buyuk fark): {s.cont_diff} ms -> {verdict}")
        if len(s.segments) > 1:
            out.append(f"Kart {len(s.segments) - 1} kez yeniden baslamis (BASLADI / T sifirlandi). "
                       f"Kural tum dosyaya tek parca uygulanirsa {s.cont_whole} ms cikar; "
                       f"bu yeniden baslatma yuzundendir, satir kaybi degildir.")
    out.append(f"PING: {s.pings} | PONG: {s.pongs} | BASLADI: {s.kinds['BASLADI']} | SAY atlamasi: {s.say_jumps}")
    for no, why, txt in s.bad_lines:
        out.append(f"  bozuk satir {no}: {why} -> {txt!r}")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(report(analyze_file(sys.argv[1]), sys.argv[1]))
