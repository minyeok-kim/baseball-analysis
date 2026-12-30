# 1. 라이브러리 불러오기
from pathlib import Path
from dotenv import dotenv_values
import psycopg


# 2. 프로젝트 최상위 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]


# 3. 환경변수 불러오기
config = dotenv_values(
    BASE_DIR / ".env",
    interpolate=False
)


# 4. PostgreSQL 연결 함수
def get_connection():

    return psycopg.connect(
        host=config["DB_HOST"],
        port=config["DB_PORT"],
        dbname=config["DB_NAME"],
        user=config["DB_USER"],
        password=config["DB_PASSWORD"],
        connect_timeout=5
    )


# 5. 데이터베이스 연결 테스트
if __name__ == "__main__":

    try:
        with get_connection() as conn:

            print("PostgreSQL 연결 성공")

            with conn.cursor() as cur:

                cur.execute("""
                    SELECT team_id, team_name
                    FROM teams
                    ORDER BY team_id;
                """)

                teams = cur.fetchall()

                print("\n========== 구단 목록 ==========")

                for team in teams:
                    print(team[0], team[1])

    except psycopg.Error as error:
        print("데이터베이스 연결 또는 조회 실패")
        print(error)