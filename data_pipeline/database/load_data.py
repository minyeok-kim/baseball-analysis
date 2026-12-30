# 1. 라이브러리 불러오기
import pandas as pd
import psycopg

from db_connection import get_connection, BASE_DIR
import official_stats


# 2. 데이터 경로 설정
DATA_PATH = BASE_DIR / "data" / "pitcher"

START_YEAR = 2023
END_YEAR = 2026


# 3. 전체 데이터 불러오기
def load_csv():

    # 투수 기본 성적
    stats = pd.read_csv(
        DATA_PATH / f"kbo_{START_YEAR}_{END_YEAR}_pitcher_basic_stats.csv",
        encoding="utf-8-sig"
    )

    # 투수 구종 분석
    pitches = pd.read_csv(
        DATA_PATH / "pitch_type"
        / f"kbo_{START_YEAR}_{END_YEAR}_pitch_type.csv",
        encoding="utf-8-sig"
    )

    # 투수 보직
    role_list = []

    for year in range(START_YEAR, END_YEAR + 1):

        files = list(
            (DATA_PATH / str(year)).glob("*_pitcher_role.csv")
        )

        if len(files) != 10:
            raise ValueError(f"{year}년 보직 파일 개수 확인 필요")

        for file in files:
            role_list.append(
                pd.read_csv(file, encoding="utf-8-sig")
            )

    roles = pd.concat(role_list, ignore_index=True)

    roles = roles.rename(columns={
        "구단": "팀명",
        "pitcher": "선수ID",
        "선수": "선수명"
    })

    return stats, roles, pitches


# 4. 구단 코드 불러오기
def get_team_map(cur):

    cur.execute("""
        SELECT team_name, team_id
        FROM teams;
    """)

    return dict(cur.fetchall())


# 5. 선수 기본 정보 등록
def insert_players(cur, stats):

    players = (
        stats.sort_values("시즌", ascending=False)
        .drop_duplicates("선수ID")
    )

    data = list(
        players[["선수ID", "선수명"]].itertuples(
            index=False, name=None
        )
    )

    cur.executemany("""
        INSERT INTO players (
            player_id,
            player_name
        )
        VALUES (%s, %s)

        ON CONFLICT (player_id)
        DO UPDATE SET
            player_name = EXCLUDED.player_name;
    """, data)

    print(f"선수 정보 처리 : {len(data)}건")


# 6. 시즌별 선수 소속 등록
def insert_player_seasons(cur, stats):

    data = list(
        stats[["시즌", "선수ID", "팀코드"]].itertuples(
            index=False, name=None
        )
    )

    cur.executemany("""
        INSERT INTO player_seasons (
            season,
            player_id,
            team_id
        )
        VALUES (%s, %s, %s)

        ON CONFLICT (season, player_id, team_id)
        DO NOTHING;
    """, data)

    print(f"시즌별 소속 처리 : {len(data)}건")


# 7. 시즌별 선수 고유 ID 불러오기
def get_player_seasons(cur):

    cur.execute("""
        SELECT
            player_season_id,
            season,
            player_id,
            team_id
        FROM player_seasons;
    """)

    return pd.DataFrame(
        cur.fetchall(),
        columns=[
            "player_season_id",
            "시즌",
            "선수ID",
            "팀코드"
        ]
    )


# 8. 시즌별 선수 ID 연결
def merge_season_id(df, seasons):

    result = df.merge(
        seasons,
        on=["시즌", "선수ID", "팀코드"],
        how="left",
        validate="many_to_one"
    )

    if result["player_season_id"].isna().any():
        raise ValueError("선수 시즌 ID 연결 실패")

    return result


# 9. 투수 보직 등록
def insert_pitcher_roles(cur, roles, stats):

    roles = roles.merge(
        stats[["player_season_id", "G"]],
        on="player_season_id",
        how="left",
        validate="one_to_one"
    )

    # 실제 등판 수를 기준으로 보정
    # 2024년 NC 이용찬 무투구 구원 등판 반영
    roles["구원"] = roles["G"] - roles["선발"]

    data = list(
        roles[[
            "player_season_id",
            "역할",
            "선발",
            "구원"
        ]].itertuples(index=False, name=None)
    )

    cur.executemany("""
        INSERT INTO pitcher_roles (
            player_season_id,
            role,
            games_started,
            games_relieved
        )
        VALUES (%s, %s, %s, %s)

        ON CONFLICT (player_season_id)
        DO UPDATE SET
            role = EXCLUDED.role,
            games_started = EXCLUDED.games_started,
            games_relieved = EXCLUDED.games_relieved;
    """, data)

    print(f"투수 보직 처리 : {len(data)}건")


# 10. 투수 기본 성적 등록
def insert_pitcher_stats(cur, stats):

    data = list(
        stats[[
            "player_season_id",
            "G",
            "OUT"
        ]].itertuples(index=False, name=None)
    )

    cur.executemany("""
        INSERT INTO pitcher_stats (
            player_season_id,
            games,
            outs
        )
        VALUES (%s, %s, %s)

        ON CONFLICT (player_season_id)
        DO UPDATE SET
            games = EXCLUDED.games,
            outs = EXCLUDED.outs;
    """, data)

    print(f"투수 기본 성적 처리 : {len(data)}건")


# 11. 투수 구종별 성적 등록
def insert_pitcher_pitch_types(cur, pitches):

    columns = [
        "player_season_id",
        "구종",
        "투구수",
        "구사율",
        "평균구속",
        "최고구속",
        "최저구속"
    ]

    # pandas의 NaN을 PostgreSQL의 NULL로 변환
    pitch_data = pitches[columns].astype(object)

    pitch_data = pitch_data.where(
        pd.notna(pitch_data),
        None
    )

    data = list(
        pitch_data.itertuples(index=False, name=None)
    )

    cur.executemany("""
        INSERT INTO pitcher_pitch_types (
            player_season_id,
            pitch_name,
            pitch_count,
            usage_rate,
            avg_speed,
            max_speed,
            min_speed
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)

        ON CONFLICT (player_season_id, pitch_name)
        DO UPDATE SET
            pitch_count = EXCLUDED.pitch_count,
            usage_rate = EXCLUDED.usage_rate,
            avg_speed = EXCLUDED.avg_speed,
            max_speed = EXCLUDED.max_speed,
            min_speed = EXCLUDED.min_speed;
    """, data)

    print(f"투수 구종 분석 처리 : {len(data)}건")


# 12. 테이블별 데이터 개수 확인
def check_data(cur):

    cur.execute("""
        SELECT 'teams', COUNT(*) FROM teams

        UNION ALL

        SELECT 'players', COUNT(*) FROM players

        UNION ALL

        SELECT 'player_seasons', COUNT(*) FROM player_seasons

        UNION ALL

        SELECT 'pitcher_roles', COUNT(*) FROM pitcher_roles

        UNION ALL

        SELECT 'pitcher_stats', COUNT(*) FROM pitcher_stats

        UNION ALL

        SELECT 'pitcher_pitch_types', COUNT(*)
        FROM pitcher_pitch_types;
    """)

    print("\n========== 테이블별 등록 결과 ==========")

    for table, count in cur.fetchall():
        print(f"{table} : {count}건")


# 13. 전체 데이터 적재 실행
def main():

    print("========== 데이터 적재 시작 ==========\n")

    stats, roles, pitches = load_csv()

    with get_connection() as conn:

        with conn.cursor() as cur:

            # 구단 코드 불러오기
            team_map = get_team_map(cur)

            # 구단 코드 연결
            for df in [stats, roles, pitches]:

                df["팀코드"] = df["팀명"].map(team_map)

                if df["팀코드"].isna().any():
                    raise ValueError("구단 코드 매핑 실패")

            # 중복 데이터 검증
            keys = ["시즌", "선수ID", "팀코드"]

            if stats.duplicated(keys).any():
                raise ValueError("기본 성적 중복 발생")

            if roles.duplicated(keys).any():
                raise ValueError("투수 보직 중복 발생")

            if pitches.duplicated(keys + ["구종"]).any():
                raise ValueError("구종 데이터 중복 발생")

            # 선수 및 시즌 정보 등록
            insert_players(cur, stats)
            insert_player_seasons(cur, stats)

            # 시즌별 고유 ID 불러오기
            seasons = get_player_seasons(cur)

            # 시즌별 고유 ID 연결
            stats = merge_season_id(stats, seasons)
            roles = merge_season_id(roles, seasons)
            pitches = merge_season_id(pitches, seasons)

            # 선수별 데이터 연결 검증
            if set(stats["player_season_id"]) != set(
                roles["player_season_id"]
            ):
                raise ValueError("선수별 보직 데이터 불일치")

            # 투수 분석 데이터 등록
            insert_pitcher_roles(cur, roles, stats)
            insert_pitcher_stats(cur, stats)
            insert_pitcher_pitch_types(cur, pitches)

            if (DATA_PATH / "kbo_official_seasons.csv").exists():
                official_stats.save(cur, official_stats.prepare())
            else:
                cur.execute((BASE_DIR / "database/official_pitcher_seasons.sql").read_text(encoding="utf-8"))
                print("공식 성적 파일이 없어 적재 생략. fetch_official.py를 실행하세요.")

            # 등록 결과 확인
            check_data(cur)

    print("\n전체 데이터 적재 완료")


# 14. 프로그램 실행
if __name__ == "__main__":

    try:
        main()

    except (psycopg.Error, ValueError, OSError) as error:

        print("\n데이터 적재 실패")
        print(error)
        raise
