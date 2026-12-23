"""One look for the brief and the dashboard. Rules: orange = Mirae, blue = the one line or bar a chart is about, grey = all others,
status colours only for calm, PRESSURE and ALARM (or NORMAL, WATCH, HIGH) and always with the word beside them."""

from __future__ import annotations

import html

import numpy as np
import pandas as pd

from esw.plotting import AXIS, DOWN, GRID, INK, MUTED, NEUTRAL, SERIES, UP

BLUE, ORANGE, GREEN = SERIES
BAND = "#dfeaf8"
STATUS = {
    "calm": ("#0aac23", "✓"), "NORMAL": ("#0aac23", "✓"), "PRESSURE": ("#fbb315", "▲"), "WATCH": ("#fbb315", "▲"),
    "ALARM": ("#dc3c3d", "!"), "HIGH": ("#dc3c3d", "!"), "RUNNING": ("#dc3c3d", "!"), "dear": ("#f18a59", "↑"),
    "metal": ("#666666", "•"), "futures": ("#257de0", "•"), "no change": ("#666666", "•"),
}  # fmt: skip


def chip(word: str, text: str | None = None) -> str:
    """Coloured mark plus the word itself, so that the colour never stands alone."""
    colour, mark = STATUS.get(word, (NEUTRAL, "•"))
    ink = "#191919" if colour == "#fbb315" else "#ffffff"
    return f'<span class="chip"><span class="mark" style="background:{colour};color:{ink}">{mark}</span>{html.escape(text or word)}</span>'


def _x(v, lo, hi, left, right):
    return left + (np.asarray(v, float) - lo) / (hi - lo) * (right - left)


def strip_svg(funds: pd.DataFrame, own: str, width: int = 340, call: float = 1.0) -> str:
    """Every fund of a metal as a dot on one line: how far from its usual level, in %. Mirae's fund in orange."""
    x = funds[funds["gap_bps"].notna()]
    v = x["gap_bps"].to_numpy(float) / 100
    if not len(v):
        return '<p class="note">No new NAV on this evening, so no distance from usual.</p>'
    top = max(1.5, float(np.ceil(np.abs(v).max() * 1.1 * 2) / 2))
    left, right, mid = 12, width - 12, 24
    out = [
        f'<svg viewBox="0 0 {width} 58" width="100%" role="img" aria-label="Distance of every fund from its usual level">'
    ]
    out.append(f'<line x1="{left}" y1="{mid}" x2="{right}" y2="{mid}" stroke="{AXIS}"/>')
    for t in (-top, 0, top):
        p = _x(t, -top, top, left, right)
        out.append(f'<text x="{p:.1f}" y="54" text-anchor="{"start" if t < 0 else "end" if t > 0 else "middle"}" class="ax">{f"{t:+g}%" if t else "usual"}</text>')  # fmt: skip
    z = _x(0, -top, top, left, right)
    out.append(f'<line x1="{z:.1f}" y1="{mid - 9}" x2="{z:.1f}" y2="{mid + 9}" stroke="{MUTED}"/>')
    c = _x(call, -top, top, left, right)
    out.append(
        f'<line x1="{c:.1f}" y1="{mid - 12}" x2="{c:.1f}" y2="{mid + 12}" stroke="{MUTED}" stroke-dasharray="4 3"/>'
    )
    out.append(
        f'<text x="{c:.1f}" y="{mid + 21}" text-anchor="middle" class="ax">call from {call:g}%</text>'
        if top < 6
        else ""
    )
    for f, p in zip(x["fund"], _x(v, -top, top, left, right), strict=True):
        if f != own:
            out.append(f'<circle cx="{p:.1f}" cy="{mid}" r="4" fill="{NEUTRAL}" fill-opacity=".45"><title>{f}</title></circle>')  # fmt: skip
    for f, q, p in zip(x["fund"], v, _x(v, -top, top, left, right), strict=True):
        if f == own:
            side = "end" if p > width * 0.75 else "start" if p < width * 0.25 else "middle"
            out.append(
                f'<circle cx="{p:.1f}" cy="{mid}" r="6" fill="{ORANGE}" stroke="#fff" stroke-width="2"/>'
            )
            out.append(
                f'<text x="{p:.1f}" y="10" text-anchor="{side}" class="own">{f} {round(q, 1) + 0:+.1f}%</text>'
            )
    return "".join(out) + "</svg>"


def band_svg(h: pd.DataFrame, width: int = 340, height: int = 64) -> str:
    """Price against NAV over the last evenings, with the fund's usual range behind it. `h`: date, prem_bps, band_lo_bps, band_hi_bps."""
    h = h[h["prem_bps"].notna()].reset_index(drop=True)
    if len(h) < 5:
        return ""
    v = h[["prem_bps", "band_lo_bps", "band_hi_bps"]].to_numpy(float) / 100
    lo, hi = np.nanmin(v) - 0.1, np.nanmax(v) + 0.1
    left, right, up, down = 4, width - 42, 8, height - 16
    px = _x(np.arange(len(h)), 0, len(h) - 1, left, right)
    y = lambda z: down - (np.asarray(z, float) - lo) / (hi - lo) * (down - up)  # noqa: E731
    ok = np.isfinite(v[:, 1:]).all(axis=1)
    pts = lambda xs, ys: " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(xs, ys, strict=True))  # noqa: E731
    out = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="Price against NAV, last {len(h)} evenings">'
    ]
    if ok.sum() > 2:
        out.append(
            f'<polygon points="{pts(px[ok], y(v[ok, 2]))} {pts(px[ok][::-1], y(v[ok, 1])[::-1])}" fill="{BAND}"/>'
        )
    out.append(f'<line x1="{left}" y1="{y(0):.1f}" x2="{right}" y2="{y(0):.1f}" stroke="{AXIS}"/>')
    out.append(
        f'<polyline points="{pts(px, y(v[:, 0]))}" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-linejoin="round"/>'
    )
    out.append(
        f'<circle cx="{px[-1]:.1f}" cy="{y(v[-1, 0]):.1f}" r="4" fill="{ORANGE}" stroke="#fff" stroke-width="2"/>'
    )
    out.append(
        f'<text x="{right + 7}" y="{y(v[-1, 0]) + 3:.1f}" class="own">{round(v[-1, 0], 1) + 0:+.1f}%</text>'
    )
    out.append(f'<text x="{left}" y="{height - 3}" class="ax">{h["date"].iloc[0]:%d %b}</text><text x="{right}" y="{height - 3}" text-anchor="end" class="ax">{h["date"].iloc[-1]:%d %b}</text>')  # fmt: skip
    return "".join(out) + "</svg>"


def meter_svg(value: float, limit: float, width: int = 120) -> str:
    """A share between 0 and 100% against its limit."""
    if not np.isfinite(value):
        return '<span class="note">not known</span>'
    v, colour = float(np.clip(value, 0, 1)), STATUS["ALARM" if value >= limit else "calm"][0]
    fill = colour if value >= limit else BLUE
    return (f'<svg viewBox="0 0 {width} 12" width="{width}" role="img" aria-label="{100 * v:.0f}%, limit {100 * limit:.0f}%"><rect x="0" y="3" width="{width}" height="6" rx="3" fill="{BAND}"/>'
            f'<rect x="0" y="3" width="{max(3, v * width):.1f}" height="6" rx="3" fill="{fill}"/><line x1="{limit * width:.1f}" y1="0" x2="{limit * width:.1f}" y2="12" stroke="{MUTED}" stroke-dasharray="3 2"/></svg>')  # fmt: skip


__all__ = ["AXIS", "BAND", "BLUE", "DOWN", "GREEN", "GRID", "INK", "MUTED", "NEUTRAL", "ORANGE", "STATUS", "UP", "band_svg", "chip", "meter_svg", "strip_svg"]  # fmt: skip
