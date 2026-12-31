# 1. 라이브러리 불러오기
from data_pipeline.database.db_connection import get_connection
from psycopg.rows import dict_row


# 2. 투수 목록 조회 함수
def get_pitchers(
    season: int | None = None,
    team_id: str | None = None,
    role: str | None = None,
    player_name: str | None = None,
    player_id: int | None = None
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
                   CASE WHEN COUNT(a.player_season_id) = COUNT(*) THEN SUM(a.at_bats) END AS ab,
                   SUM(a.doubles) AS doubles, SUM(a.triples) AS triples, SUM(a.sac_flies) AS sf,
                   ROUND(27.0 * SUM(o.earned_runs) / NULLIF(SUM(o.outs), 0), 2) AS era
            FROM official_pitcher_seasons o
            LEFT JOIN pitcher_opponent_stats a USING (player_season_id)
            JOIN player_seasons s USING (player_season_id)
            JOIN teams t USING (team_id)
            GROUP BY s.season, s.player_id, GROUPING SETS ((s.team_id, t.team_name), ())
        ), components AS (
            SELECT lines.*,
                   13 * home_runs_allowed + 3 * (walks + hit_by_pitch) - 2 * strikeouts AS fip_num,
                   1.0 * (hits_allowed + walks + hit_by_pitch)
                       / NULLIF(ab + walks + hit_by_pitch + sf, 0) AS obp,
                   1.0 * (hits_allowed + doubles + 2 * triples + 3 * home_runs_allowed)
                       / NULLIF(ab, 0) AS slg
            FROM lines
        ), league AS (
            -- 구단 필터와 무관하게 리그 전체의 시즌 합계만 한 번씩 반영한다.
            SELECT season, (27.0 * SUM(earned_runs) - 3.0 * SUM(fip_num))
                              / NULLIF(SUM(outs), 0) AS fip_constant
            FROM components WHERE team_id IS NULL GROUP BY season
        ), rates AS (
            SELECT c.*,
                   ROUND(3.0 * (hits_allowed + walks) / NULLIF(outs, 0), 2) AS whip,
                   ROUND(27.0 * strikeouts / NULLIF(outs, 0), 2) AS k_per_9,
                   ROUND(27.0 * walks / NULLIF(outs, 0), 2) AS bb_per_9,
                   ROUND(27.0 * home_runs_allowed / NULLIF(outs, 0), 2) AS hr_per_9,
                   ROUND(1.0 * strikeouts / NULLIF(walks, 0), 2) AS k_bb,
                   ROUND(3.0 * fip_num / NULLIF(outs, 0) + fip_constant, 2) AS fip,
                   ROUND(1.0 * hits_allowed / NULLIF(ab, 0), 3) AS avg_against,
                   ROUND(obp, 3) AS obp_against, ROUND(slg, 3) AS slg_against,
                   ROUND(obp + slg, 3) AS ops_against,
                   ROUND(1.0 * (hits_allowed - home_runs_allowed)
                       / NULLIF(ab - strikeouts - home_runs_allowed + sf, 0), 3) AS babip
            FROM components c JOIN league USING (season)
        ), summaries AS (
            SELECT season, player_id,
                   jsonb_agg((to_jsonb(l) - ARRAY['season','player_id','ab','doubles','triples',
                                                  'sf','fip_num','obp','slg']) ||
                             jsonb_build_object('team_name', COALESCE(team_name, '시즌 합계'))
                             ORDER BY team_id NULLS FIRST) AS season_stats
            FROM rates l GROUP BY season, player_id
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


    if player_id is not None:
        query += " AND ps.player_id = %s"
        params.append(player_id)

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
            pt.min_speed,
            pt.metrics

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
