# 1. 라이브러리 불러오기
from data_pipeline.database.db_connection import get_connection
from psycopg.rows import dict_row


# 2. 투수 목록 조회 함수
def get_pitchers(
    season: int | None = None,
    team_id: str | None = None,
    role: str | None = None,
    player_name: str | None = None
):

    # 3. 기본 조회 SQL
    query = """
        WITH lines AS (
            SELECT s.season, s.player_id, s.team_id, t.team_name,
                   SUM(o.games) AS games, SUM(o.outs) AS outs,
                   SUM(o.wins) AS wins, SUM(o.losses) AS losses,
                   SUM(o.saves) AS saves, SUM(o.holds) AS holds,
                   SUM(o.earned_runs) AS earned_runs,
                   SUM(o.strikeouts) AS strikeouts, SUM(o.walks) AS walks,
                   SUM(o.hits_allowed) AS hits_allowed,
                   SUM(o.home_runs_allowed) AS home_runs_allowed,
                   SUM(o.hit_by_pitch) AS hit_by_pitch,
                   SUM(o.runs_allowed) AS runs_allowed,
                   ROUND(27.0 * SUM(o.earned_runs) / NULLIF(SUM(o.outs), 0), 2) AS era
            FROM official_pitcher_seasons o
            JOIN player_seasons s USING (player_season_id)
            JOIN teams t USING (team_id)
            GROUP BY s.season, s.player_id, GROUPING SETS ((s.team_id, t.team_name), ())
        ), summaries AS (
            SELECT season, player_id,
                   jsonb_agg((to_jsonb(l) - 'season' - 'player_id') ||
                             jsonb_build_object('team_name', COALESCE(team_name, '시즌 합계'))
                             ORDER BY team_id NULLS FIRST) AS season_stats
            FROM lines l GROUP BY season, player_id
        )
        SELECT
            COALESCE(summary.season_stats, '[]'::jsonb) AS season_stats,
            ps.season,
            t.team_id,
            t.team_name,
            p.player_id,
            p.player_name,
            pr.role,
            st.games,
            pr.games_started,
            pr.games_relieved,
            st.outs

        FROM player_seasons ps

        JOIN players p
            ON ps.player_id = p.player_id

        JOIN teams t
            ON ps.team_id = t.team_id

        JOIN pitcher_roles pr
            ON ps.player_season_id = pr.player_season_id

        JOIN pitcher_stats st
            ON ps.player_season_id = st.player_season_id

        LEFT JOIN summaries summary
            ON summary.season = ps.season AND summary.player_id = ps.player_id

        WHERE 1 = 1
    """


    # 4. 검색 조건 저장 리스트
    params = []


    # 5. 시즌 필터
    if season is not None:
        query += " AND ps.season = %s"
        params.append(season)


    # 6. 구단 필터
    if team_id:
        query += " AND t.team_id = %s"
        params.append(team_id.upper())


    # 7. 보직 필터
    if role:
        query += " AND pr.role = %s"
        params.append(role)


    # 8. 선수 이름 검색
    if player_name:
        query += " AND p.player_name ILIKE %s"
        params.append(f"%{player_name}%")


    # 9. 정렬 기준
    query += """
        ORDER BY
            ps.season DESC,
            t.team_id,
            st.outs DESC,
            p.player_id;
    """


    # 10. 데이터베이스 조회
    with get_connection() as conn:

        with conn.cursor(row_factory=dict_row) as cur:

            cur.execute(query, params)

            pitchers = cur.fetchall()


    # 11. 아웃카운트를 투구 이닝으로 변환
    for pitcher in pitchers:

        outs = pitcher["outs"]

        pitcher["ip"] = f"{outs // 3}.{outs % 3}"


    return pitchers

# 12. 투수 개인별 구종 조회 함수
def get_pitcher_pitches(
    player_id: int,
    season: int | None = None,
    team_id: str | None = None
):

    # 13. 기본 조회 SQL
    query = """
        SELECT
            ps.season,
            t.team_id,
            t.team_name,
            p.player_id,
            p.player_name,
            pt.pitch_name,
            pt.pitch_count,
            pt.usage_rate,
            pt.avg_speed,
            pt.max_speed,
            pt.min_speed

        FROM pitcher_pitch_types pt

        JOIN player_seasons ps
            ON pt.player_season_id = ps.player_season_id

        JOIN players p
            ON ps.player_id = p.player_id

        JOIN teams t
            ON ps.team_id = t.team_id

        WHERE p.player_id = %s
    """


    # 14. 선수 ID 설정
    params = [player_id]


    # 15. 시즌 필터
    if season is not None:
        query += " AND ps.season = %s"
        params.append(season)


    # 16. 구단 필터
    if team_id:
        query += " AND t.team_id = %s"
        params.append(team_id.upper())


    # 17. 정렬 기준
    query += """
        ORDER BY
            ps.season DESC,
            t.team_id,
            pt.pitch_count DESC,
            pt.pitch_name;
    """


    # 18. 데이터베이스 조회
    with get_connection() as conn:

        with conn.cursor(row_factory=dict_row) as cur:

            cur.execute(query, params)

            pitches = cur.fetchall()

    return pitches
