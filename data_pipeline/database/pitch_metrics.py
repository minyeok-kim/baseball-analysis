# 1. 라이브러리 불러오기
from pathlib import Path
import numpy as np
import pandas as pd
from psycopg.types.json import Jsonb
from db_connection import get_connection


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]
DATA = BASE_DIR / "data" / "processed"


# 3. 연도별 구종 분석 함수
def analyze(year):

    columns = [
        "game_pk", "at_bat_number", "pitch_number",
        "pitcher", "home_team", "away_team",
        "inning_topbot", "_naver_pitch_name",
        "type", "pitch_result", "strikes", "events",
        "release_pos_y", "vy0", "ay", "ax", "az"
    ]

    df = pd.read_csv(
        DATA / f"kbo_pbp_{year}_teams.csv",
        usecols=columns
    )

    # 실제 투구만 추출
    df = df[df["pitch_number"] > 0].copy()

    # 수비팀 설정
    df["team"] = df["home_team"].where(
        df["inning_topbot"] == "top",
        df["away_team"]
    )

    # 구종 결측치 처리
    df["pitch"] = df["_naver_pitch_name"].fillna("미분류")


    # 4. 타석별 마지막 투구 추출
    pa = ["game_pk", "at_bat_number"]

    last = df["pitch_number"].eq(
        df.groupby(pa)["pitch_number"].transform("max")
    )

    event = df["events"].where(last)


    # 5. 안타 및 타수 분류
    hits = [
        "single", "double", "triple", "home_run"
    ]

    outs = [
        "strikeout", "field_out", "field_error",
        "fielders_choice", "double_play", "triple_play"
    ]

    df["ab"] = event.isin(hits + outs)
    df["hit"] = event.isin(hits)
    df["hr"] = event.eq("home_run").fillna(False)


    # 6. 스윙 및 스트라이크 분류
    df["swing"] = df["pitch_result"].isin(["S", "F", "H"])
    df["miss"] = df["pitch_result"].eq("S")

    df["strike"] = df["type"].isin(["S", "X"])

    # 2스트라이크 이후 투구
    df["two"] = df["strikes"].eq(2)


    # 7. 무브먼트 계산
    # 측정 시작 위치를 50피트로 통일
    speed_sq = (
        df["vy0"] ** 2
        - 2 * df["ay"] * (df["release_pos_y"] - 50)
    )

    distance = 50 - 17 / 12

    end_sq = speed_sq - 2 * df["ay"] * distance

    # 홈플레이트까지 비행시간
    t = 2 * distance / (
        np.sqrt(speed_sq.clip(lower=0))
        + np.sqrt(end_sq.clip(lower=0))
    )

    # 유효한 궤적 데이터만 사용
    valid = (
        (df["vy0"] < 0)
        & (speed_sq > 0)
        & (end_sq > 0)
        & df["ax"].notna()
        & df["az"].notna()
    )

    # 피트를 센티미터로 변환
    scale = 0.5 * t.where(valid) ** 2 * 30.48

    # 수평 무브먼트
    df["horizontal"] = df["ax"] * scale

    # 수직 무브먼트 (중력 보정)
    df["vertical"] = (df["az"] + 32.174) * scale


    # 8. 투수별 구종 집계
    keys = ["team", "pitcher", "pitch"]

    group = df.groupby(keys)

    stats = group[
        ["ab", "hit", "hr", "swing", "miss", "strike", "two"]
    ].sum()

    stats["n"] = group.size()

    stats["tracked"] = group["horizontal"].count()


    # 9. 구종별 세부 지표 계산

    # 헛스윙률
    stats["whiff"] = (
        stats["miss"]
        / stats["swing"].replace(0, np.nan) * 100
    )

    # 스트라이크율
    stats["strike_pct"] = (
        stats["strike"] / stats["n"] * 100
    )

    # 피안타율
    stats["avg"] = (
        stats["hit"] / stats["ab"].replace(0, np.nan)
    )

    # 결정구 사용률
    total = stats["two"].groupby(
        level=[0, 1]
    ).transform("sum")

    stats["finish"] = (
        stats["two"] / total.replace(0, np.nan) * 100
    )

    # 평균 무브먼트
    stats[["horizontal", "vertical"]] = group[
        ["horizontal", "vertical"]
    ].mean()


    print(
        f"{year}년 집계 완료 | "
        f"투구 수 {stats['n'].sum():,} | "
        f"피홈런 {stats['hr'].sum():,}"
    )

    return stats.reset_index()


# 10. PostgreSQL 저장
def main():

    records = []

    for year in range(2023, 2027):

        for row in analyze(year).to_dict("records"):

            key = (
                year,
                row.pop("team"),
                row.pop("pitcher"),
                row.pop("pitch")
            )

            stats = {
                k: None if pd.isna(v) else v
                for k, v in row.items()
            }

            records.append((key, stats))


    with get_connection() as conn:

        with conn.cursor() as cur:

            # 기존 구종 데이터 조회
            cur.execute("""
                SELECT
                    ps.season,
                    t.team_name,
                    ps.player_id,
                    pt.pitch_name,
                    pt.id,
                    pt.pitch_count

                FROM pitcher_pitch_types pt

                JOIN player_seasons ps
                    USING (player_season_id)

                JOIN teams t
                    USING (team_id)

                WHERE ps.season BETWEEN 2023 AND 2026
            """)

            db = {
                tuple(r[:4]): r[4:]
                for r in cur.fetchall()
            }


            # 기존 데이터와 비교 검증
            if set(db) != {key for key, _ in records}:
                raise ValueError("기존 DB와 구종 목록 불일치")

            values = []

            for key, stats in records:

                pk, count = db[key]

                if count != stats["n"]:
                    raise ValueError(f"투구 수 불일치 {key}")

                values.append((Jsonb(stats), pk))


            # 세부 지표 저장 컬럼 추가
            cur.execute("""
                ALTER TABLE pitcher_pitch_types
                ADD COLUMN IF NOT EXISTS metrics JSONB
            """)


            # 데이터 업데이트
            cur.executemany("""
                UPDATE pitcher_pitch_types
                SET metrics = %s
                WHERE id = %s
            """, values)

    print(f"\n총 {len(values):,}건 저장 완료")


# 11. 실행
if __name__ == "__main__":
    main()