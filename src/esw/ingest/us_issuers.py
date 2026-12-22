"""P04 T04.3: US issuer NAV / shares adapters -> `data/staged/us_nav/<source_id>.parquet`.

| source | instruments | method | history |
|---|---|---|---|
| us_iss_spdr_gold | GLD, GLDM | issuer archive XLSX | since inception; NAV, ounces/share, shares, issuer premium (4:15pm) |
| us_iss_ishares | iShares funds | BlackRock fund-download XML | since inception; NAV and daily shares (split-adjusted) |
| us_iss_ssga | SPY, DIA, JNK | SSGA NAV-history XLSX | from 2003/2007; NAV, shares, TNA |
| us_iss_uscf | USCF funds | ALPS marketing API with the token the fund page issues (D-010) | NAV from 2009 (not split-adjusted, D-014) |
| us_iss_invesco | DBC, DBA, DBO, BKLN, QQQ | Invesco dng-api (curl client; the site rejects Python TLS) | NAV and TNA from 2016-09 |
| us_iss_teucrium | CORN, WEAT, SOYB | the combined CSV behind Teucrium's own fund pages | NAV and closing price since inception (not split-adjusted) |
| us_iss_abrdn | SIVR | the "Fund (NAV)" performance chart of the public fund page | NAV since inception, rebuilt from a rounded index (`abrdn_nav`) |
| us_iss_globalx | GREK | manual drop (MI-04) premium/discount file | from 2015-04; NAV = close - premium |

Staged columns: ticker, instrument_id, date, nav, shares_out, total_net_assets, issuer_close,
issuer_mid, issuer_prem_bps, oz_per_share, extra_json, source_id, raw_path, ingested_at.
"""

from __future__ import annotations

import io
import json
import re
import subprocess

import pandas as pd

from esw.config import Settings, get_settings
from esw.ingest import parsers as P
from esw.ingest.base import Fetcher, FetchTask, stage
from esw.ingest.http import BROWSER_HEADERS, PoliteSession

SPDR_GOLD_ARCHIVE = (
    "https://api.spdrgoldshares.com/api/v1/historical-archive?product={p}&exchange=NYSE&lang=en"
)
ISHARES_DOWNLOAD = (
    "https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v1/get-fund-document"
    "?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&portfolioId={pid}"
    "&component=fundDownload&userType=individual"
)
SSGA_NAVHIST = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{t}.xlsx"
USCF_PAGE = "https://www.uscfinvestments.com/{t}"
USCF_KEY = "https://www.uscfinvestments.com/site-template/assets/javascript/api_key.php"
USCF_NAV = "https://secure.alpsinc.com/MarketingAPI/api/v1/historicalnav/{T}/inception-today"
INVESCO_NAVS = (
    "https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/{T}/navs?idType=ticker&productType=ETF"
)

TEUCRIUM_CSV = "https://etfs.teucrium.com/assets/data/FilepointTeucrium.40TZ.TZ_Combined_Daily.csv"
TEUCRIUM_TICKERS = ("CORN", "WEAT", "SOYB")
ABRDN_HOST = "https://www.aberdeeninvestments.com"
ABRDN_PAGE = ABRDN_HOST + "/en-us/investor/funds/view-all-funds/-{isin}"
ABRDN_CHART = ABRDN_HOST + "/api/gateway/funds/performance/cumulativeChart"
# ticker -> (ISIN, SEC CIK). PPLT (US0032601066) and PALL (US0032621023) are left out: checked on
# 22 Dec 2026, their charts hold month-end values from 2017 only, so there is no daily NAV to rebuild.
ABRDN_FUNDS = {"SIVR": ("US0032641088", 1450922)}
# The chart is broken from 2022-03-25: errors of 1-5% until 2024-05, then a level shift of about 24% against the
# NAV per share in the trust's own SEC filings. Rows after this date are not staged.
ABRDN_VALID_TO = pd.Timestamp("2022-03-24")
ABRDN_ANCHOR_END = pd.Timestamp("2019-12-31")  # NAV anchors stop before the US lockbox (D-028)
SEC_NAV_CONCEPT = (
    "https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/NetAssetValuePerShare.json"
)

COLS = [
    "ticker", "instrument_id", "date", "nav", "shares_out", "total_net_assets", "issuer_close", "issuer_mid",
    "issuer_prem_bps", "oz_per_share", "extra_json", "source_id", "raw_path", "ingested_at",
]  # fmt: skip


def _raw(settings: Settings, source: str, name: str):
    return settings.path("raw") / source / name


# ----------------------------------------------------------------------------- fetchers
def fetch_spdr_gold(tickers, settings, fetcher: Fetcher, refresh=False):
    s = PoliteSession(settings)
    return {
        t: fetcher.run(
            FetchTask(
                "us_iss_spdr_gold",
                f"US:{t}",
                SPDR_GOLD_ARCHIVE.format(p=t.lower()),
                _raw(settings, "us_iss_spdr_gold", f"{t}_archive.xlsx"),
            ),
            lambda u, params=None, headers=None: s.get(u),
            refresh,
            validate=lambda b: b[:2] == b"PK",
        ).status
        for t in tickers
    }


def ishares_portfolio_ids(settings: Settings) -> dict[str, str]:
    d = json.loads(
        (settings.path("raw") / "_probes" / "us_iss_ishares" / "product_screener.json").read_text(
            encoding="utf-8"
        )
    )
    return {
        v["localExchangeTicker"]: str(v["portfolioId"]) for v in d.values() if v.get("localExchangeTicker")
    }


def fetch_ishares(tickers, settings, fetcher: Fetcher, refresh=False):
    s = PoliteSession(settings)
    pids = ishares_portfolio_ids(settings)
    out = {}
    for t in tickers:
        if t not in pids:
            out[t] = "failed"
            continue
        task = FetchTask(
            "us_iss_ishares",
            f"US:{t}",
            ISHARES_DOWNLOAD.format(pid=pids[t]),
            _raw(settings, "us_iss_ishares", f"{t}_fund_download.xml"),
        )
        out[t] = fetcher.run(
            task,
            lambda u, params=None, headers=None: s.get(u, timeout=180),
            refresh,
            validate=lambda b: b"<?xml" in b[:200] or b"Workbook" in b[:2000],
        ).status
    return out


def fetch_ssga(tickers, settings, fetcher: Fetcher, refresh=False):
    s = PoliteSession(settings)
    return {
        t: fetcher.run(
            FetchTask(
                "us_iss_ssga",
                f"US:{t}",
                SSGA_NAVHIST.format(t=t.lower()),
                _raw(settings, "us_iss_ssga", f"{t}_navhist.xlsx"),
            ),
            lambda u, params=None, headers=None: s.get(u),
            refresh,
            validate=lambda b: b[:2] == b"PK",
        ).status
        for t in tickers
    }


def _uscf_token(s: PoliteSession, ticker: str) -> str:
    s.get(USCF_PAGE.format(t=ticker.lower()), max_retries=1)
    text = s.get(USCF_KEY, max_retries=1, headers={"Referer": USCF_PAGE.format(t=ticker.lower())}).text
    m = re.search(r"token\s*=\s*'([^']+)'", text)
    if not m:
        raise RuntimeError("USCF page did not issue an API token")
    return m.group(1)


def fetch_uscf(tickers, settings, fetcher: Fetcher, refresh=False):
    s = PoliteSession(settings, browser=True)
    token = None
    out = {}
    for t in tickers:
        task = FetchTask(
            "us_iss_uscf",
            f"US:{t}",
            USCF_NAV.format(T=t.upper()),
            _raw(settings, "us_iss_uscf", f"{t}_historicalnav_api.json"),
        )
        if not task.path.exists() or refresh:
            token = token or _uscf_token(s, t)
        hdr = (
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Referer": USCF_PAGE.format(t=t.lower()),
            }
            if token
            else None
        )
        out[t] = fetcher.run(
            task,
            lambda u, params=None, headers=None, h=hdr: s.get(u, headers=h),
            refresh,
            validate=lambda b: b[:2] == b"[{",
        ).status
    return out


class _CurlResp:
    def __init__(self, code: int, content: bytes):
        self.status_code, self.content = code, content


def _curl_get(url: str) -> _CurlResp:
    """Plain curl GET (Invesco's CDN rejects Python's TLS fingerprint but accepts curl)."""
    cmd = [
        "curl",
        "-s",
        "--compressed",
        "-A",
        BROWSER_HEADERS["User-Agent"],
        "-H",
        "Referer: https://www.invesco.com/",
        "-w",
        "\n%{http_code}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, timeout=180, check=False)
    body, _, code = res.stdout.rpartition(b"\n")
    return _CurlResp(int(code or 0), body)


def fetch_invesco(tickers, settings, fetcher: Fetcher, refresh=False):
    import time

    out = {}
    for t in tickers:
        task = FetchTask(
            "us_iss_invesco",
            f"US:{t}",
            INVESCO_NAVS.format(T=t.upper()),
            _raw(settings, "us_iss_invesco", f"{t}_navs.json"),
        )

        def get(u, params=None, headers=None):
            time.sleep(1.0)
            return _curl_get(u)

        out[t] = fetcher.run(task, get, refresh, validate=lambda b: b.lstrip()[:1] == b"[").status
    return out


def fetch_teucrium(settings, fetcher: Fetcher, refresh=False) -> str:
    """One public CSV with every Teucrium fund."""
    s = PoliteSession(settings)
    task = FetchTask(
        "us_iss_teucrium",
        ";".join(f"US:{t}" for t in TEUCRIUM_TICKERS),
        TEUCRIUM_CSV,
        _raw(settings, "us_iss_teucrium", "TZ_Combined_Daily.csv"),
    )
    return fetcher.run(
        task,
        lambda u, params=None, headers=None: s.get(u),
        refresh,
        validate=lambda b: b.lstrip(b"\xef\xbb\xbf")[:8] == b"ETF Name",
    ).status


def abrdn_chart_request(page: bytes) -> dict:
    """The request body the fund page itself sends for its performance chart, from the page's own data."""
    m = re.search(rb'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise ValueError("abrdn fund page has no __NEXT_DATA__ block")
    page_data = json.loads(m.group(1))["props"]["pageProps"]["page"]
    ctx = page_data["layout"]["sitecore"]["context"]
    fund = page_data["pageData"]["fundDetailsData"]
    investors = ctx["fundsConfiguration"]["countryInvestors"]
    return {
        "countryCode": investors["countryCode"],
        "language": ctx["language"],
        "shareClass": fund["selectedShareclass"]["id"],
        "assetClassId": fund["assetClassId"],
        "fund": fund["id"],
        "correlationFundRangeId": fund["correlationFundRangeID"],
        "fundRangeName": fund["fundRangeName"],
        "fundName": fund["name"],
        "literatureAuthorizations": [investors["literatureAuthorization"]],
        "countryInvestors": {k: investors[k] for k in ("countryCode", "investorType", "jurisdiction")},
        "site": ctx["site"]["name"],
    }


def fetch_abrdn(tickers, settings, fetcher: Fetcher, refresh=False):
    """Fund page -> chart JSON (NAV index), plus the NAV per share the trust reports to the SEC."""
    web, sec = PoliteSession(settings, browser=True), PoliteSession(settings)
    out = {}
    for t in tickers:
        isin, cik = ABRDN_FUNDS[t]
        url = ABRDN_PAGE.format(isin=isin.lower())
        page = fetcher.run(
            FetchTask("us_iss_abrdn", f"US:{t}", url, _raw(settings, "us_iss_abrdn", f"{t}_fund_page.html")),
            lambda u, params=None, headers=None: web.get(u),
            refresh,
            validate=lambda b: b"__NEXT_DATA__" in b,
        )
        if page.path is None:
            out[t] = "failed"
            continue
        body = abrdn_chart_request(page.path.read_bytes())

        def post(u, params=None, headers=None, body=body, url=url):
            web._wait_for_host("www.aberdeeninvestments.com")
            return web.session.post(u, json=body, headers={"Referer": url}, timeout=web.timeout)

        out[t] = fetcher.run(
            FetchTask(
                "us_iss_abrdn", f"US:{t}", ABRDN_CHART, _raw(settings, "us_iss_abrdn", f"{t}_nav_index.json")
            ),
            post,
            refresh,
            validate=lambda b: b"Fund (NAV)" in b,
        ).status
        fetcher.run(
            FetchTask(
                "us_iss_abrdn",
                f"US:{t}",
                SEC_NAV_CONCEPT.format(cik=cik),
                _raw(settings, "us_iss_abrdn", f"{t}_sec_nav.json"),
            ),
            lambda u, params=None, headers=None: sec.get(u),
            refresh,
            validate=lambda b: b"NetAssetValuePerShare" in b,
        )
    return out


# ----------------------------------------------------------------------------- parsers to staged rows
def parse_teucrium_csv(raw: bytes, ticker: str) -> pd.DataFrame:
    """One fund of the combined CSV. NAV and price are as published on the day (not split-adjusted)."""
    df = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig")
    df = df[df["ETF Ticker"].str.strip() == ticker]
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(df["Rate Date"], format="%m/%d/%Y"),
            "nav": pd.to_numeric(df["NAV"], errors="coerce"),
            "issuer_close": pd.to_numeric(df["Market Price"], errors="coerce"),
            "issuer_prem_bps": pd.to_numeric(df["Premium/Discount Percentage"], errors="coerce") * 100,
        }
    )
    return out[out["nav"] > 0].sort_values("date").reset_index(drop=True)


def parse_sec_nav(raw: bytes) -> pd.DataFrame:
    """SEC XBRL NAV per share by period end; the first filing wins, so values keep their original basis."""
    d = pd.DataFrame(json.loads(raw)["units"]["USD/shares"])
    d["date"], d["filed"] = pd.to_datetime(d["end"]), pd.to_datetime(d["filed"])
    d = d.sort_values(["date", "filed"]).drop_duplicates("date")
    return d[["date", "val", "filed", "accn"]].rename(columns={"val": "sec_nav"}).reset_index(drop=True)


def parse_abrdn_nav_index(raw: bytes) -> pd.DataFrame:
    """The page's "Fund (NAV)" chart: NAV index, 100 at listing, published to one decimal."""
    cats = {c["name"]: c["values"] for c in json.loads(raw)["content"]["categories"]}
    df = pd.DataFrame(cats["Fund"])
    return (
        pd.DataFrame({"date": pd.to_datetime(df["date"]), "nav_index": pd.to_numeric(df["value"])})
        .drop_duplicates("date", keep="last")
        .sort_values("date")
        .reset_index(drop=True)
    )


def abrdn_nav_scale(index: pd.DataFrame, sec: pd.DataFrame) -> tuple[float, pd.DataFrame]:
    """USD of NAV per index point, and every anchor with its error in bps.

    The trust pays no distributions and has never split, so NAV / index is one constant. It is the median
    ratio of the NAV per share in SEC filings to the index at the same period ends, using periods up to
    `ABRDN_ANCHOR_END` only. The chart skips some days, so an anchor needs a value on the period's last
    business day.
    """
    a = sec.assign(date=sec["date"].map(pd.offsets.BDay().rollback)).merge(index, on="date")
    a["ratio"] = a["sec_nav"] / a["nav_index"]
    scale = float(a.loc[a["date"] <= ABRDN_ANCHOR_END, "ratio"].median())
    a["err_bps"] = (a["ratio"] / scale - 1) * 1e4
    return scale, a


def abrdn_nav(settings: Settings, ticker: str) -> pd.DataFrame:
    """NAV per share = issuer NAV index x scale, up to `ABRDN_VALID_TO`.

    A reconstruction, not a published NAV: the index is rounded to 0.05 points either way (2 to 6 bps).
    """
    folder = settings.path("raw") / "us_iss_abrdn"
    index = parse_abrdn_nav_index((folder / f"{ticker}_nav_index.json").read_bytes())
    sec = parse_sec_nav((folder / f"{ticker}_sec_nav.json").read_bytes())
    scale, _ = abrdn_nav_scale(index, sec)
    index = index[index["date"] <= ABRDN_VALID_TO].copy()
    index["nav"] = index["nav_index"] * scale
    index["extra_json"] = [json.dumps({"nav_index": v}) for v in index["nav_index"]]
    return index.drop(columns="nav_index")


def parse_uscf_api(raw: bytes, ticker: str) -> pd.DataFrame:
    d = json.loads(raw)[0][ticker.upper()]
    df = pd.DataFrame(d)
    return pd.DataFrame(
        {"date": pd.to_datetime(df["date"].str[:10]), "nav": pd.to_numeric(df["value"], errors="coerce")}
    )


def parse_invesco_navs(raw: bytes) -> pd.DataFrame:
    df = pd.DataFrame(json.loads(raw))
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(df["effectiveDate"]),
            "nav": pd.to_numeric(df["netAssetValue"], errors="coerce"),
            "total_net_assets": pd.to_numeric(df["totalNetAssets"], errors="coerce"),
            "issuer_close": pd.to_numeric(df["closingPrice"], errors="coerce"),
            "issuer_mid": pd.to_numeric(df["bidAskMidpoint"], errors="coerce"),
            "issuer_prem_bps": pd.to_numeric(df["bidAskMidpointPremiumDiscountPercentage"], errors="coerce")
            * 100,
        }
    )
    out["shares_out"] = (out["total_net_assets"] / out["nav"]).round()
    return out


def _std(df: pd.DataFrame, t: str, source_id: str, raw_path: str, now) -> pd.DataFrame:
    df = df.copy()
    df["ticker"], df["instrument_id"], df["source_id"], df["raw_path"], df["ingested_at"] = (
        t,
        f"US:{t}",
        source_id,
        raw_path,
        now,
    )
    if "issuer_prem_pct" in df.columns:
        df["issuer_prem_bps"] = df["issuer_prem_pct"] * 100
    out = df.reindex(columns=COLS)
    out = out.dropna(subset=["nav"])
    dup = out.duplicated(subset=["date"], keep="last")
    return out[~dup]


def stage_nav(settings: Settings | None = None, sources: list[str] | None = None) -> dict[str, int]:
    """Stage every issuer source, or only `sources`."""
    settings = settings or get_settings()
    raw, root = settings.path("raw"), settings.root
    now = pd.Timestamp.now(tz="UTC").floor("s")
    spec = {
        "us_iss_spdr_gold": ("*_archive.xlsx", lambda b, t: P.parse_spdr_gold_archive(b)),
        "us_iss_ishares": ("*_fund_download.xml", lambda b, t: P.parse_ishares_fund_download(b)),
        "us_iss_ssga": ("*_navhist.xlsx", lambda b, t: P.parse_ssga_navhist(b)),
        "us_iss_uscf": ("*_historicalnav_api.json", parse_uscf_api),
        "us_iss_invesco": ("*_navs.json", lambda b, t: parse_invesco_navs(b)),
    }
    counts = {}

    def wanted(source_id: str) -> bool:
        return sources is None or source_id in sources

    teucrium = raw / "us_iss_teucrium" / "TZ_Combined_Daily.csv"
    if wanted("us_iss_teucrium") and teucrium.exists():
        b, rel = teucrium.read_bytes(), teucrium.relative_to(root).as_posix()
        all_ = pd.concat(
            [_std(parse_teucrium_csv(b, t), t, "us_iss_teucrium", rel, now) for t in TEUCRIUM_TICKERS],
            ignore_index=True,
        )
        stage(all_, "us_nav", "us_iss_teucrium", settings)
        counts["us_iss_teucrium"] = len(all_)
    charts = sorted((raw / "us_iss_abrdn").glob("*_nav_index.json"))
    if wanted("us_iss_abrdn") and charts:
        frames = []
        for p in charts:
            t = p.name.split("_")[0]
            frames.append(
                _std(abrdn_nav(settings, t), t, "us_iss_abrdn", p.relative_to(root).as_posix(), now)
            )
        all_ = pd.concat(frames, ignore_index=True)
        stage(all_, "us_nav", "us_iss_abrdn", settings)
        counts["us_iss_abrdn"] = len(all_)
    for source_id, (pattern, parser) in spec.items():
        if not wanted(source_id):
            continue
        frames = []
        for p in sorted((raw / source_id).glob(pattern)):
            t = p.name.split("_")[0]
            df = parser(p.read_bytes(), t)
            frames.append(_std(df, t, source_id, p.relative_to(root).as_posix(), now))
        if frames:
            counts[source_id] = len(all_ := pd.concat(frames, ignore_index=True))
            stage(all_, "us_nav", source_id, settings)
    # manual drops (MI-04)
    manual = []
    for p in sorted((settings.path("manual_drop") / "us_iss_globalx").glob("*premium-discount*.csv")):
        t = p.name.split("-")[0].upper()
        manual.append(
            _std(
                P.parse_globalx_premium_discount(p.read_bytes()).rename(columns={"close": "issuer_close"}),
                t,
                "us_iss_globalx",
                p.relative_to(root).as_posix(),
                now,
            )
        )
    for p in sorted((settings.path("manual_drop") / "us_iss_uscf").glob("*-historicalnav-*.csv")):
        t = p.name.split("-")[0].upper()
        manual.append(
            _std(
                P.parse_uscf_navhist(p.read_bytes()),
                t,
                "us_iss_uscf_manual",
                p.relative_to(root).as_posix(),
                now,
            )
        )
    if manual:
        m = pd.concat(manual, ignore_index=True)
        for sid, g in m.groupby("source_id"):
            if not wanted(sid):
                continue
            stage(g, "us_nav", sid, settings)
            counts[sid] = len(g)
    return counts
