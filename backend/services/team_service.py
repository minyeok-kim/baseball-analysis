# 1. 라이브러리 불러오기
from data_pipeline.database.db_connection import get_connection
from psycopg.rows import dict_row


# 2. 전체 구단 정보 조회
def get_all_teams():

    with get_connection() as conn:

        with conn.cursor(row_factory=dict_row) as cur:

            cur.execute("""
                SELECT
                    team_id,
                    team_name,
                    team_color,
                    stadium
                FROM teams
                ORDER BY team_id;
            """)

            teams = cur.fetchall()

    return teams