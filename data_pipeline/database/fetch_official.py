"""KBO 공식 정규시즌 투수 기록과 이적 선수 일자별 기록을 내려받는다."""
import html
import http.cookiejar
import re
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, urlopen

import pandas as pd
if __package__:
    from .official_stats import COUNTS, DATA, prepare
else:
    from official_stats import COUNTS, DATA, prepare

BASE = "https://www.koreabaseball.com/Record/"


def table_rows(page):
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", page, re.S | re.I):
        cells = re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", tr, re.S | re.I)
        yield [html.unescape(re.sub("<[^>]*>", "", cell)).strip() for cell in cells]


def career(pid):
    for path in ("Player/PitcherDetail/Total", "Retire/Pitcher"):
        time.sleep(0.35)
        try:
            with urlopen(f"{BASE}{path}.aspx?playerId={pid}", timeout=15) as response:
                rows = list(table_rows(response.read().decode()))
        except OSError:
            continue
        if not any(r[:3] == ["연도", "팀명", "ERA"] and r[6:10] == ["W","L","SV","HLD"]
                   and r[13:20] == ["H","HR","BB","HBP","SO","R","ER"] for r in rows):
            continue
        records = [[pid, int(r[0]), r[2], r[3], *r[6:10], r[12], r[19], *r[13:19]]
                   for r in rows if len(r) == 20 and r[0].isdigit()]
        if records:
            return records
    raise ValueError(f"KBO 통산 기록 확인 필요: {pid}")


def daily(pid, year):
    # 일자별 기록 페이지의 시즌 선택 폼에서 정규시즌(0)을 선택한다.
    link = f"{BASE}Player/PitcherDetail/Daily.aspx?playerId={pid}"
    op = build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
    page = op.open(link, timeout=15).read().decode()
    form = {k: html.unescape(v) for k, v in re.findall(
        r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"', page)}
    key = re.search(r'name="([^"]+ddlYear)"', page)[1]
    form.update({key: str(year), key[:-4] + "Series": "0", "__EVENTTARGET": key})
    page = op.open(link, urlencode(form).encode(), timeout=15).read().decode()
    return [[pid, year, r[0], r[3], r[6], r[13], *r[7:13]] for r in table_rows(page)
            if len(r) == 15 and re.fullmatch(r"\d\d\.\d\d", r[0])]


def main():
    players = pd.read_csv(DATA / "pitcher/kbo_2023_2026_pitcher_basic_stats.csv")
    groups = players.groupby(["시즌", "선수ID"]).size()
    with ThreadPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(career, players.선수ID.unique())
                for r in batch if (r[1], r[0]) in groups.index]
    season = pd.DataFrame(rows, columns="player_id season era games wins losses saves holds ip earned_runs".split() + COUNTS)
    logs = []
    for year, pid in groups[groups > 1].index:
        logs.extend(daily(pid, year))
        time.sleep(0.35)
    games = pd.DataFrame(logs, columns="player_id season date result ip er".split() + COUNTS)
    for df in (season, games):
        for col in df.columns.difference(["era", "ip", "date", "result"]):
            df[col] = pd.to_numeric(df[col], errors="raise")
    prepare(season, games)
    season.to_csv(DATA / "pitcher/kbo_official_seasons.csv", index=False, encoding="utf-8-sig")
    games.to_csv(DATA / "validation/transfer_daily.csv", index=False, encoding="utf-8-sig")
    print(f"공식 기록 {len(season)}건, 이적 선수 등판 {len(games)}건")


if __name__ == "__main__":
    main()
