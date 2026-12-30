"""KBO 정규시즌 기록과 이적 선수 일자별 기록 검증 및 적재."""
from fractions import Fraction
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
COUNTS = ["hits_allowed", "home_runs_allowed", "walks", "hit_by_pitch", "strikeouts", "runs_allowed"]
FIELDS = ["games", "outs", "wins", "losses", "saves", "holds", "earned_runs", *COUNTS]


def outs(ip):
    value = sum(Fraction(part) for part in str(ip).split()) * 3
    if value.denominator != 1:
        raise ValueError(f"잘못된 이닝: {ip}")
    return int(value)


def prepare(totals=None, daily=None):
    if totals is None:
        totals = pd.read_csv(DATA / "pitcher/kbo_official_seasons.csv")
    if daily is None:
        daily = pd.read_csv(DATA / "validation/transfer_daily.csv", dtype={"date": str})
    totals, daily = totals.copy(), daily.copy()
    for frame in (totals, daily):
        if not set(COUNTS).issubset(frame):
            raise ValueError("공식 기록 열이 부족합니다. fetch_official.py를 먼저 실행하세요.")
        if frame[COUNTS].isna().any().any() or (frame[COUNTS] < 0).any().any():
            raise ValueError("공식 기록에 누락 또는 음수 존재")
    totals["outs"] = totals.ip.map(outs)
    daily["outs"] = daily.ip.map(outs)
    keys = ["season", "player_id"]
    local = pd.read_csv(DATA / "pitcher/kbo_2023_2026_pitcher_basic_stats.csv").rename(
        columns={"시즌":"season", "선수ID":"player_id", "팀명":"team"})
    if set(local.groupby(keys).groups) != set(totals.groupby(keys).groups):
        raise ValueError("시즌별 선수 목록 불일치")
    official = totals.set_index(keys)
    if not official.index.is_unique:
        raise ValueError("시즌 기록 중복")
    records = []
    for year, frame in local.groupby("season"):
        games = pd.read_csv(DATA / f"corrected/kbo_{year}_pitcher_outs.csv")
        for pid, group in frame.groupby("player_id"):
            total = official.loc[(year, pid)]
            if len(group) == 1:
                records.append([year, pid, group.team.iloc[0], *total[FIELDS]])
                continue

            # 같은 날 더블헤더는 경기별 아웃 수를 합산해 대조한다.
            log = daily[(daily.season == year) & (daily.player_id == pid)].copy()
            g = games[games.pitcher == pid].copy()
            g["date"] = g.game_pk.str[4:6] + "." + g.game_pk.str[6:8]
            if g.groupby("date").수비팀.nunique().max() != 1:
                raise ValueError(f"구단 식별 실패: {year} {pid}")
            pd.testing.assert_frame_equal(
                g.groupby("date").투수아웃.agg(["size", "sum"]),
                log.groupby("date").outs.agg(["size", "sum"]), check_dtype=False)
            log["team"] = log.date.map(g.drop_duplicates("date").set_index("date").수비팀)
            for team, part in log.groupby("team"):
                decisions = [int((part.result == code).sum()) for code in "승패세홀"]
                records.append([year, pid, team, len(part), part.outs.sum(),
                                *decisions, part.er.sum(), *part[COUNTS].sum()])

    split = pd.DataFrame(records, columns=keys + ["team"] + FIELDS)
    pd.testing.assert_frame_equal(split.groupby(keys)[FIELDS].sum(),
                                  official[FIELDS].sort_index(), check_dtype=False)
    return split


def save(cur, split):
    cur.execute((ROOT / "database/official_pitcher_seasons.sql").read_text(encoding="utf-8"))
    cur.execute("""SELECT ps.season, ps.player_id, t.team_name, ps.player_season_id
                   FROM player_seasons ps JOIN teams t USING (team_id)""")
    ids = {(y, pid, team): sid for y, pid, team, sid in cur.fetchall()}
    values = [(ids[y, pid, team], *stats)
              for y, pid, team, *stats in split.itertuples(index=False, name=None)]
    cur.executemany("""
        INSERT INTO official_pitcher_seasons
        (player_season_id, games, outs, wins, losses, saves, holds, earned_runs,
         hits_allowed, home_runs_allowed, walks, hit_by_pitch, strikeouts, runs_allowed)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (player_season_id) DO UPDATE SET
          games=excluded.games, outs=excluded.outs, wins=excluded.wins,
          losses=excluded.losses, saves=excluded.saves, holds=excluded.holds,
          earned_runs=excluded.earned_runs, hits_allowed=excluded.hits_allowed,
          home_runs_allowed=excluded.home_runs_allowed, walks=excluded.walks,
          hit_by_pitch=excluded.hit_by_pitch, strikeouts=excluded.strikeouts,
          runs_allowed=excluded.runs_allowed
    """, values)


if __name__ == "__main__":
    from db_connection import get_connection
    rows = prepare()
    with get_connection() as conn:
        with conn.cursor() as cur:
            save(cur, rows)
    print(f"공식 구단별 기록 {len(rows)}건 저장 완료")
