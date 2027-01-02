"""선수별 투구 분석. 시즌별 원본을 메모리에 보관하고 선수 단위로 집계한다."""
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[2] / "data"
HITS = ["single", "double", "triple", "home_run"]
AB = HITS + ["strikeout", "field_out", "field_error", "fielders_choice", "double_play", "triple_play"]
FIELDS = ["n", "strike", "ab", "hit", "hr", "k", "bb", "hbp"]


@lru_cache(maxsize=2)
def season_data(year):
    cols = """game_pk game_date home_team away_team pitcher inning_topbot inning
        at_bat_number pitch_number home_score away_score balls strikes stand type
        events on_1b on_2b on_3b plate_x plate_z sz_top sz_bot
        _naver_pitch_name release_speed_kmh""".split()
    d = pd.read_csv(DATA / f"processed/kbo_pbp_{year}_teams.csv", usecols=cols)
    d.sort_values(["game_pk", "at_bat_number", "pitch_number"], inplace=True)
    home = d.inning_topbot.eq("top")
    d["team"] = d.home_team.where(home, d.away_team)
    d["lead"] = (d.home_score - d.away_score).where(home, d.away_score - d.home_score)
    d["starter"] = ~d.duplicated(["game_pk", "team"])
    d["risp"] = d.on_2b.notna() | d.on_3b.notna()
    d["runner"] = d.risp | d.on_1b.notna()
    d["n"] = d.pitch_number.gt(0)
    d["strike"] = d.n & d.type.isin(["S", "X"])
    d["last"] = ~d.duplicated(["game_pk", "at_bat_number"], keep="last")
    d["next_count"] = (d.balls.astype(str) + "-" + d.strikes.astype(str)).shift(-1).mask(d["last"])
    d["event"] = d.events.where(d["last"])
    d["ab"] = d.event.isin(AB)
    d["hit"] = d.event.isin(HITS)
    for key, event in zip(["hr", "k", "bb", "hbp"], ["home_run", "strikeout", "walk", "hit_by_pitch"]):
        d[key] = d.event.eq(event).fillna(False)

    # 등판 로그에는 투구가 없는 구원 등판과 아웃 귀속 보정도 반영한다.
    games = d.drop_duplicates("game_pk").set_index("game_pk")[["game_date", "home_team", "away_team"]]
    outs = pd.read_csv(DATA / f"corrected/kbo_{year}_pitcher_outs.csv")
    teams = {(r.game_pk, r.pitcher): r.수비팀 for r in outs.itertuples()}
    outs = outs.set_index(["game_pk", "pitcher"])["투수아웃"].to_dict()
    fixes = pd.read_csv(DATA / "validation/pitcher_discrepancies_2023_2025.csv")
    for row in fixes.to_dict("records"):
        if row["game_pk"].startswith(str(year)):
            key = row["game_pk"], row["player_id"]
            teams[key] = row["팀명"]
            outs[key] = outs.get(key, 0) + row["아웃보정량"]
    league = d.groupby("pitcher")[["strike", "n"]].sum()
    rates = league.strike / league.n.replace(0, float("nan"))
    keep = FIELDS + """
        game_pk team inning lead starter risp runner
        stand balls strikes event next_count
        plate_x plate_z sz_top sz_bot
        _naver_pitch_name release_speed_kmh
    """.split()
    extra = {}
    for game, pid in teams.keys() - set(zip(d.game_pk, d.pitcher)):
        extra.setdefault((pid, teams[game, pid]), []).append(game)
    return d.set_index("pitcher")[keep].sort_index(), games, outs, league, rates, extra


def analyze(year, pid, team):
    data, games, outs, league, rates, extra = season_data(year)
    p = data.loc[data.index == pid]
    p = p[p.team == team].copy()
    first = p.drop_duplicates("game_pk").set_index("game_pk")
    ids = set(first.index)
    ids.update(extra.get((pid, team), []))
    log = []
    totals = p.groupby("game_pk")[FIELDS].sum()
    for game in sorted(ids):
        date, home, away = games.loc[game]
        role = "불펜"
        inning = None
        if game in first.index:
            start = first.loc[game]
            inning = int(start.inning)
            if start.starter:
                role = "선발"
            elif inning >= 9 and 1 <= start.lead <= 3:
                role = "마무리 상황"
        stats = totals.loc[game].astype(int).to_dict() if game in totals.index else dict.fromkeys(FIELDS, 0)
        log.append(dict(game=game, date=date, opponent=away if team == home else home,
                        venue="홈" if team == home else "원정", role=role, inning=inning,
                        outs=int(outs.get((game, pid), 0)), **stats))

    def line(label, part):
        return dict(label=label, **{k: int(part[k].sum()) for k in FIELDS})

    appearances = pd.DataFrame(log, columns=["venue", "role", "outs", *FIELDS])
    splits = []
    for key, labels in [("venue", ["홈", "원정"]), ("role", ["선발", "불펜", "마무리 상황"])]:
        for label in labels:
            subset = appearances[appearances[key] == label]
            splits.append(dict(**line(label, subset), games=len(subset), outs=int(subset.outs.sum())))
    situations = [line("전체", p)]
    for label, mask in [("좌타자", p.stand == "L"), ("우타자", p.stand == "R"),
                        ("타석 방향 미상", ~p.stand.isin(["L", "R"])),
                        ("주자 없음", ~p.runner), ("주자 있음", p.runner), ("득점권", p.risp),
                        ("초구 카운트", (p.balls == 0) & (p.strikes == 0)), ("2스트라이크", p.strikes == 2)]:
        situations.append(line(label, p[mask]))
    counts = []
    for (b, s), group in p[p.n].groupby(["balls", "strikes"]):
        outcomes = group.event.fillna(group.next_count).fillna("other").value_counts().to_dict()
        counts.append(dict(**line(f"{b}-{s}", group), outcomes=outcomes))

    n = situations[0]["n"]
    rate = situations[0]["strike"] / n if n else None
    peers = rates.drop(index=pid, errors="ignore").dropna()
    return dict(log=log, splits=splits, situations=situations, counts=counts,
                league_rate=float(league.strike.sum() / league.n.sum()),
                rank=1 + int((peers > rate).sum()) if n else None, population=len(peers) + 1)

# 투수별 투구 위치 조회
def get_pitch_locations(year, pid, team):

    data = season_data(year)[0]

    # 해당 투수 및 구단 데이터 추출
    df = data.loc[data.index == pid]

    df = df[
        (df["team"] == team) &
        (df["n"])
    ].copy()

    total = len(df)

    # 좌표 결측치 제거
    df = df.dropna(
        subset=["plate_x", "plate_z", "sz_top", "sz_bot"]
    )

    # 스트라이크존 높이 오류 제거
    df = df[df["sz_top"] > df["sz_bot"]].copy()

    # 타자별 스트라이크존 높이 표준화
    df["z"] = (
        (df["plate_z"] - df["sz_bot"])
        / (df["sz_top"] - df["sz_bot"])
    )

    # 구종 및 타석 방향 결측치 처리
    df["pitch_name"] = df["_naver_pitch_name"].fillna("미분류")

    df["stand"] = df["stand"].where(
        df["stand"].isin(["L", "R"]),
        "U"
    )

    # 구속 결측치 처리
    df["speed"] = df["release_speed_kmh"].replace(0, None)

    result = df[
        ["plate_x", "z", "pitch_name", "stand", "speed"]
    ].rename(columns={"plate_x": "x"})

    # JSON 변환을 위한 결측치 처리
    result = result.astype(object).where(result.notna(), None)

    return {
        "total": total,
        "valid": len(result),
        "locations": result.to_dict("records")
    }