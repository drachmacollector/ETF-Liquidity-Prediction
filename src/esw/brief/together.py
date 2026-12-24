"""Last step of the daily runs (P27): `python -m esw.brief.together`. The split of US oil and gas ETFs up to yesterday, and one scorecard over all
five live logs. Reads the logs, never writes them. One part can fail without the other."""

from __future__ import annotations

from esw.config import get_settings


def run() -> dict:
    s, problems = get_settings(), []
    try:
        from esw.oilgas import now

        now.write(s)
    except Exception as e:  # noqa: BLE001 - the page then shows the split of the run before
        problems.append(f"split of the US funds: {type(e).__name__}: {e}")
    from esw.brief import desk, logs

    d = desk.load(s)
    p = s.path("reports") / "forward" / "all_logs.md"
    old = p.read_text(encoding="utf-8") if p.exists() else ""
    logs.write(d, s)
    body = lambda t: t.split("\n", 3)[-1]  # noqa: E731 - without the line that holds the hour
    changed = body(old) != body(p.read_text(encoding="utf-8"))
    if not changed:
        p.write_text(old, encoding="utf-8", newline="\n")  # no commit for a new hour alone
    return {"day": d["meta"]["last_evening"], "changed": changed, "problems": problems}


if __name__ == "__main__":
    print(run())
