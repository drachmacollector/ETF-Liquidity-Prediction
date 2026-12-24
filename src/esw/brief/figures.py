"""Plotly charts of the dashboard. One look with the brief (`esw.brief.look`): orange = Mirae, blue = what the chart is about,
grey = the others; a state colour always stands beside its word."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from esw.brief.look import BAND, BLUE, DOWN, GREEN, GRID, INK, MUTED, NEUTRAL, ORANGE, STATUS, UP
from esw.value import market_alarm as ma
from esw.value import price_chain as ch

FONT = '"Segoe UI", system-ui, -apple-system, Arial, sans-serif'
SHADE = {"PRESSURE": "rgba(251,179,21,.30)", "ALARM": "rgba(220,60,61,.28)"}


def _look(fig: go.Figure, height: int, y: str = "", x: str = "", legend: bool = False, **more) -> go.Figure:
    fig.update_layout(
        height=height, template="none", paper_bgcolor="#fff", plot_bgcolor="#fff", font={"family": FONT, "size": 13, "color": INK},
        margin={"l": 8, "r": 12, "t": 40 if legend else 10, "b": 8}, showlegend=legend, hoverlabel={"bgcolor": "#fff", "bordercolor": GRID, "font": {"family": FONT, "color": INK}},
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "font": {"color": INK}, "bgcolor": "rgba(0,0,0,0)"}, bargap=0.35, **more,
    )  # fmt: skip
    axis = {"gridcolor": GRID, "zeroline": False, "tickfont": {"color": MUTED}, "automargin": True, "ticks": ""}  # fmt: skip
    fig.update_xaxes(**axis, showgrid=False, linecolor="#c2c2c2", showline=True)
    fig.update_yaxes(**axis)
    for text, update in (
        (x, fig.update_xaxes),
        (y, fig.update_yaxes),
    ):  # an empty title would still take its space
        if text:
            update(title={"text": text, "font": {"color": MUTED, "size": 12}})
    return fig


def _zero(fig: go.Figure) -> None:
    fig.add_hline(y=0, line_color="#c2c2c2", line_width=1)


def premium_band(h: pd.DataFrame, fund: str, own: bool, height: int = 230) -> go.Figure:
    """Price against NAV with the fund's usual range. `h`: date, prem_bps, band_lo_bps, band_hi_bps, b_bps."""
    h, colour = h[h["prem_bps"].notna()], ORANGE if own else BLUE
    v = h[["prem_bps", "band_lo_bps", "band_hi_bps"]] / 100
    f = go.Figure()
    f.add_scatter(x=h["date"], y=v["band_hi_bps"], line={"width": 0}, hoverinfo="skip", showlegend=False)
    f.add_scatter(x=h["date"], y=v["band_lo_bps"], line={"width": 0}, fill="tonexty", fillcolor=BAND, name="Usual range", hoverinfo="skip")  # fmt: skip
    f.add_scatter(x=h["date"], y=v["prem_bps"], line={"color": colour, "width": 2}, name=fund, hovertemplate="%{x|%d %b %Y}: %{y:+.1f}%<extra></extra>")  # fmt: skip
    _zero(f)
    if len(h):
        f.add_scatter(x=h["date"].tail(1), y=v["prem_bps"].tail(1), mode="markers+text", marker={"color": colour, "size": 9, "line": {"color": "#fff", "width": 2}}, text=[f"{v['prem_bps'].iloc[-1]:+.1f}%"], textposition="middle right", hoverinfo="skip", showlegend=False, cliponaxis=False)  # fmt: skip
    f = _look(f, height, "Price against NAV, %")
    f.update_layout(margin={"l": 8, "r": 56, "t": 10, "b": 8})
    return f


def strip(funds: pd.DataFrame, own: str, height: int = 128) -> go.Figure:
    """Every fund of one metal as a dot: distance from its own usual level."""
    x = funds[funds["gap_bps"].notna()].assign(v=lambda z: z["gap_bps"] / 100)
    top = max(1.5, float(np.ceil(x["v"].abs().max() * 1.1 * 2) / 2)) if len(x) else 1.5
    f = go.Figure()
    for on, colour, size in ((x["fund"].ne(own), NEUTRAL, 11), (x["fund"].eq(own), ORANGE, 15)):
        y = x[on]
        mode = "markers+text" if on.sum() == 1 and colour == ORANGE else "markers"
        f.add_scatter(x=y["v"], y=np.zeros(len(y)), mode=mode, marker={"color": colour, "size": size, "opacity": 1 if colour == ORANGE else 0.5, "line": {"color": "#fff", "width": 1}},
                      text=[f"{a} {b:+.1f}%" for a, b in zip(y["fund"], y["v"], strict=True)], textposition="top center", hovertemplate="%{text}<extra></extra>")  # fmt: skip
    f.add_vline(x=0, line_color=MUTED, line_width=1)
    f.add_vline(x=1, line_color=MUTED, line_width=1.5, line_dash="dash", annotation_text="call from 1%", annotation_position="bottom right", annotation_font_color=MUTED, annotation_font_size=11)  # fmt: skip
    f = _look(f, height, x="Dearer (+) or less dear (-) than usual, %")
    f.update_xaxes(range=[-top, top])
    f.update_yaxes(visible=False, range=[-1, 1.2])
    return f


def bars(names, values, own=(), unit: str = "Rs", height: int | None = None, x: str = "", signed: bool = False) -> go.Figure:  # fmt: skip
    """Horizontal bars, largest on top, Mirae in orange, the value at the end of each bar."""
    d = pd.DataFrame({"n": list(names), "v": np.asarray(values, float)}).sort_values("v")
    text = [(f"{v:+,.0f}" if signed else f"{v:,.0f}") for v in d["v"]]
    f = go.Figure(go.Bar(x=d["v"], y=d["n"], orientation="h", marker={"color": [ORANGE if n in own else BLUE if not own else NEUTRAL for n in d["n"]], "cornerradius": 3}, text=text, textposition="outside", cliponaxis=False, hovertemplate="%{y}: " + unit + " %{x:,.0f}<extra></extra>"))  # fmt: skip
    f = _look(f, height or 60 + 26 * len(d), x=x)
    f.update_yaxes(showgrid=False, tickfont={"color": INK})
    f.update_xaxes(showline=False, showticklabels=False, range=[0, 1.25 * max(d["v"].max(), 1)])
    if signed:
        f.add_vline(x=0, line_color="#c2c2c2", line_width=1)
        span = d["v"].max() - min(d["v"].min(), 0)
        left = 0.3 if d["v"].min() < 0 else 0.02  # room for the number between bar and name
        f.update_xaxes(range=[min(d["v"].min(), 0) - left * span, max(d["v"].max(), 0) + 0.22 * span])
    return f


def heat(h: pd.DataFrame, order: list[str], height: int | None = None) -> go.Figure:
    """Funds by evenings: red dear, blue less dear than usual. Colours end at 3%, the number is in the label."""
    w = (h.pivot(index="fund", columns="date", values="gap_bps") / 100).reindex(order[::-1])
    f = go.Figure(go.Heatmap(z=w.to_numpy(), x=[f"{d:%d %b}" for d in w.columns], y=w.index, zmid=0, zmin=-3, zmax=3, xgap=2, ygap=2,
                             colorscale=[[0, "#1b64be"], [0.5, "#efefef"], [1, "#dc3c3d"]], colorbar={"title": {"text": "% from usual"}, "thickness": 10, "len": 0.9, "outlinewidth": 0},
                             hovertemplate="%{y}, %{x}: %{z:+.1f}%<extra></extra>"))  # fmt: skip
    f = _look(f, height or 70 + 21 * len(w))
    f.update_yaxes(showgrid=False, tickfont={"color": INK, "size": 11})
    f.update_xaxes(showline=False, nticks=12)
    return f


def waterfall(c: dict, height: int = 400) -> go.Figure:
    """From the world price to the ETF price, in points of the ETF's return. The printed numbers add up to the printed total."""
    from esw.brief.evening import rounded

    names = [ch.NAMES[k].replace("\n", "<br>") for k in ch.NAMES]
    v, (shown, total) = [c["points"][k] for k in ch.NAMES], rounded(c)
    word = lambda x: "0.0" if x == 0 else f"{x:+.1f}"  # noqa: E731
    f = go.Figure(go.Waterfall(
        x=[*names, "<b>ETF price</b>"], y=[*v, sum(v)], measure=["relative"] * 6 + ["total"], text=[word(shown[k]) for k in ch.NAMES] + [f"<b>{word(total)}%</b>"], textposition="outside",
        increasing={"marker": {"color": UP}}, decreasing={"marker": {"color": DOWN}}, totals={"marker": {"color": NEUTRAL}}, connector={"line": {"color": "#c2c2c2", "width": 1}},
        width=0.55, cliponaxis=False, hovertemplate="%{x}: %{text}<extra></extra>",
    ))  # fmt: skip
    _zero(f)
    run = np.cumsum([0, *v])
    pad = 0.12 * max(run.max() - run.min(), 1)
    f = _look(f, height, "Points of the ETF's return")
    f.update_yaxes(range=[run.min() - pad, run.max() + pad])
    return f


def money_steps(names: list[str], values: list[float], total: float, start: float = 100.0, height: int = 380) -> go.Figure:  # fmt: skip
    """$100 at the start, one step after the other, and what is left at the end."""
    word = lambda x: "0.0" if x == 0 else f"{x:+.1f}"  # noqa: E731
    f = go.Figure(go.Waterfall(
        x=["Start", *names, "<b>End</b>"], y=[start, *values, 0], measure=["absolute", *["relative"] * len(names), "total"], text=[f"{start:.0f}", *[word(v) for v in values], f"<b>{start + total:.1f}</b>"], textposition="outside",
        increasing={"marker": {"color": UP}}, decreasing={"marker": {"color": DOWN}}, totals={"marker": {"color": NEUTRAL}}, connector={"line": {"color": "#c2c2c2", "width": 1}},
        width=0.55, cliponaxis=False, hovertemplate="%{x}: %{text}<extra></extra>",
    ))  # fmt: skip
    run = np.cumsum([start, *values])
    f = _look(f, height, "Dollars")
    f.update_yaxes(range=[0, 1.12 * max(run.max(), start)])
    return f


def index_lines(d: pd.DataFrame, a, b, fund: str, metal: str, height: int = 330) -> go.Figure:
    """World price in dollars, world price in rupees with duty, and the ETF, all 100 on the first day."""
    x = d[d["date"].between(a, b)]
    f = go.Figure()
    for col, name, colour in (("g_usd", f"{metal.capitalize()} in the world, dollars", BLUE), ("parity_inr", "With rupee and import duty", GREEN), ("close", fund, ORANGE)):  # fmt: skip
        v = 100 * x[col] / x[col].iloc[0]
        f.add_scatter(x=x["date"], y=v, name=name, line={"color": colour, "width": 2}, hovertemplate="%{y:.1f}<extra>" + name + "</extra>")  # fmt: skip
        if col != "parity_inr":  # its end lies close to the ETF's and would be printed over it
            f.add_annotation(x=x["date"].iloc[-1], y=v.iloc[-1], text=f"{v.iloc[-1]:.0f}", showarrow=False, xanchor="left", xshift=6, font={"color": INK})  # fmt: skip
    f.add_hline(y=100, line_color="#c2c2c2", line_width=1)
    f = _look(
        f, height, f"First day = 100 ({x['date'].iloc[0]:%d %b %Y})", legend=True, hovermode="x unified"
    )
    f.update_layout(margin={"l": 8, "r": 40, "t": 40, "b": 8})
    if len(x) <= 12:  # daily prices: no hours on the axis
        f.update_xaxes(tickvals=x["date"], tickformat="%d %b")
    return f


def _runs(d: pd.DataFrame, stage: str) -> list[tuple]:
    on = d["stage"].eq(stage).to_numpy()
    out, k = [], 0
    while k < len(on):
        if on[k]:
            e = k
            while e + 1 < len(on) and on[e + 1]:
                e += 1
            end = d["date"].iloc[e + 1] if e + 1 < len(on) else d["date"].iloc[e] + pd.Timedelta(days=1)
            out.append((d["date"].iloc[k], min(end, d["date"].iloc[e] + pd.Timedelta(days=4))))
            k = e
        k += 1
    return out


def alarm(stages: pd.DataFrame, metal: str, start, end, height: int = 270) -> go.Figure:
    """Gap of the middle fund, with the evenings on which the alarm was on."""
    d = stages[stages["metal"].eq(metal) & stages["date"].between(start, end)].reset_index(drop=True)
    f = go.Figure()
    for s, c in SHADE.items():
        for a, b in _runs(d, s):
            f.add_vrect(x0=a, x1=b, fillcolor=c, line_width=0, layer="below")
        f.add_scatter(x=d["date"].head(1), y=[None], mode="markers", marker={"symbol": "square", "size": 12, "color": c}, name=f"{s} was on")  # fmt: skip
    f.add_scatter(x=d["date"], y=d["gap"] / 100, line={"color": BLUE, "width": 2}, name=f"Gap of the middle {metal} ETF", customdata=d["stage"], hovertemplate="%{x|%d %b %Y}: %{y:.1f}% off usual, %{customdata}<extra></extra>")  # fmt: skip
    f.add_hline(y=ma.BREAK_BPS / 100, line_color=MUTED, line_width=1.5, line_dash="dash", annotation_text="break: 2%", annotation_position="top left", annotation_font_color=MUTED)  # fmt: skip
    f = _look(f, height, "Distance from usual, %", legend=True)
    f.update_layout(margin_t=56)  # the legend stands above the coloured evenings, not on them
    f.update_yaxes(rangemode="tozero")
    return f


def gold_signal(g: pd.DataFrame, enter: float, start, end, height: int = 290) -> go.Figure:
    """Ten-day average: how much cheaper (+) or dearer (-) the MCX gold future was than metal, T-bill interest included."""
    d = g[g["date"].between(start, end)]
    f = go.Figure()
    f.add_scatter(x=d["date"], y=d["gap_bps"] / 100, line={"color": BLUE, "width": 2}, customdata=d["signal"], hovertemplate="%{x|%d %b %Y}: %{y:+.2f}%, %{customdata}<extra></extra>")  # fmt: skip
    _zero(f)
    f.add_hline(y=enter / 100, line_color=MUTED, line_width=1.5, line_dash="dash", annotation_text=f"futures from {enter / 100:.2f}%", annotation_position="top right", annotation_font_color=MUTED)  # fmt: skip
    f.add_annotation(xref="paper", yref="paper", x=0.01, y=0.02, text="below 0: hold metal", showarrow=False, font={"color": MUTED, "size": 12}, xanchor="left", yanchor="bottom")  # fmt: skip
    return _look(f, height, "Future cheaper (+) or dearer (-), %")


def off_fair(b: pd.DataFrame, underlying: str, end, days: int = 250, height: int = 230) -> go.Figure:
    """Distance of the nearest future from metal plus T-bill interest, with its usual range."""
    d = b[b["underlying"].eq(underlying) & b["date"].le(end) & b["mispr_bps"].notna()].sort_values("date").tail(days)  # fmt: skip
    f = go.Figure()
    f.add_scatter(x=d["date"], y=d["mispr_hi"] / 100, line={"width": 0}, hoverinfo="skip")
    f.add_scatter(x=d["date"], y=d["mispr_lo"] / 100, line={"width": 0}, fill="tonexty", fillcolor=BAND, hoverinfo="skip")  # fmt: skip
    f.add_scatter(x=d["date"], y=d["mispr_bps"] / 100, line={"color": BLUE, "width": 2}, hovertemplate="%{x|%d %b %Y}: %{y:+.1f}%<extra></extra>")  # fmt: skip
    _zero(f)
    return _look(f, height, "Off fair value, %")


def columns(names, values, y: str, height: int = 280, highlight=()) -> go.Figure:
    v = np.asarray(values, float)
    f = go.Figure(go.Bar(x=list(names), y=v, marker={"color": [BLUE if not highlight or n in highlight else NEUTRAL for n in names], "cornerradius": 3}, hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))  # fmt: skip
    return _look(f, height, y)


def path(p: pd.DataFrame, cases: int, height: int = 300) -> go.Figure:
    """Average distance from usual, five days before to ten days after a call."""
    f = go.Figure()
    f.add_scatter(x=p.index, y=p["all"] / 100, mode="lines+markers", line={"color": BLUE, "width": 2}, marker={"size": 8, "line": {"color": "#fff", "width": 2}}, hovertemplate="day %{x}: %{y:.1f}%<extra></extra>")  # fmt: skip
    for k in (0, 1, 3, 5):
        f.add_annotation(x=k, y=p.loc[k, "all"] / 100, text=f"{p.loc[k, 'all'] / 100:.1f}%", showarrow=False, yshift=14, xshift=14, font={"color": INK})  # fmt: skip
    f.add_vline(x=0, line_color=MUTED, line_width=1, line_dash="dash", annotation_text="evening of the call", annotation_position="bottom left", annotation_font_color=MUTED)  # fmt: skip
    _zero(f)
    f = _look(f, height, "Dearer than usual, %", f"Trading days before and after the call ({cases} calls)")
    f.update_xaxes(dtick=1)
    return f


def points(rows: list[dict], height: int | None = None, risk: bool = False) -> go.Figure:
    """The points card of one forecast: what speaks for it (+) and against it (-). `risk`: more points = more risk, so red."""
    d, up, down = rows[::-1], DOWN if risk else UP, UP if risk else DOWN
    v = [r["points"] for r in d]
    f = go.Figure(go.Bar(x=v, y=[str(i) for i in range(len(d))], orientation="h", marker={"color": [up if x > 0 else down for x in v], "cornerradius": 3}, text=[f"{x:+.0f}" if abs(x) >= 0.5 else "0" for x in v], textposition="outside", cliponaxis=False, customdata=[r["text"] for r in d], hovertemplate="%{customdata}<extra></extra>"))  # fmt: skip
    f = _look(f, height or 40 + 34 * len(d))
    f.update_yaxes(visible=False)
    f.update_xaxes(showticklabels=False, showline=False)
    f.add_vline(x=0, line_color="#c2c2c2", line_width=1)
    top = max([abs(x) for x in v] + [1]) * 1.25
    f.update_xaxes(range=[-top, top])
    return f


def chances(row, watch: dict, high: dict, height: int = 200) -> go.Figure:
    """Chance of a lasting breakdown within 1, 3 and 5 days against the levels WATCH and HIGH of each horizon."""
    f, names = go.Figure(), {1: "1 day", 3: "3 days", 5: "5 days"}
    top = max(1.35 * high[5], 1.1 * max(row[f"p_{h}"] for h in names))
    share = lambda p: "under 1%" if p < 0.01 else f"{100 * p:.0f}%"  # noqa: E731
    label = {h: f"<b>{n}: {share(row[f'p_{h}'])}</b><br>{row[f'level_{h}']}" for h, n in names.items()}
    for y, h in enumerate(names):
        lev = row[f"level_{h}"]
        f.add_bar(x=[100 * top], y=[label[h]], orientation="h", width=0.42, marker={"color": BAND, "cornerradius": 3}, hoverinfo="skip")  # fmt: skip
        f.add_bar(x=[max(100 * row[f"p_{h}"], 0.4 * 100 * top / 100)], y=[label[h]], orientation="h", width=0.42, marker={"color": BLUE if lev == "NORMAL" else STATUS[lev][0], "cornerradius": 3}, hoverinfo="skip")  # fmt: skip
        for lim, word in ((watch[h], "WATCH"), (high[h], "HIGH")):
            f.add_shape(type="line", x0=100 * lim, x1=100 * lim, y0=y - 0.34, y1=y + 0.34, line={"color": INK, "width": 1.5, "dash": "dot" if word == "WATCH" else "solid"})  # fmt: skip
    f = _look(f, height, barmode="overlay")
    f.update_xaxes(range=[0, 100 * top], ticksuffix="%")
    f.update_yaxes(autorange="reversed", showgrid=False, tickfont={"color": INK, "size": 14})
    return f


def chance_history(h: pd.DataFrame, watch: float, high: float, height: int = 240) -> go.Figure:
    """Chance of a lasting breakdown within 5 days, evening by evening, with the limits of WATCH and HIGH."""
    f = go.Figure()
    f.add_scatter(x=h["date"], y=100 * h["p_5"], line={"color": BLUE, "width": 2}, customdata=h["level_5"], hovertemplate="%{x|%d %b %Y}: %{y:.0f}%, %{customdata}<extra></extra>")  # fmt: skip
    for v, word in ((watch, "WATCH"), (high, "HIGH")):
        f.add_hline(y=100 * v, line_color=MUTED, line_width=1.5, line_dash="dash", annotation_text=word, annotation_position="top left", annotation_font_color=MUTED)  # fmt: skip
    f = _look(f, height, "Chance within 5 days, %")
    f.update_yaxes(range=[0, max(1.4 * 100 * high, 1.1 * 100 * h["p_5"].max())])
    return f


def lines(d: pd.DataFrame, value: str, by: str, y: str, height: int = 300, colours=(BLUE, ORANGE, GREEN)) -> go.Figure:  # fmt: skip
    """Up to three named lines."""
    f = go.Figure()
    for (n, x), c in zip(d.groupby(by), colours, strict=False):
        f.add_scatter(x=x["date"], y=x[value], name=n, line={"color": c, "width": 2}, hovertemplate="%{y:+.1f}%<extra>" + str(n) + "</extra>")  # fmt: skip
    _zero(f)
    return _look(f, height, y, legend=True, hovermode="x unified")
