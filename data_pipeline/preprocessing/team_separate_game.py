# 1. 라이브러리 불러오기
import pandas as pd
from pathlib import Path


# 2. 데이터 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "processed"
output_path = BASE_DIR / "data" / "team_game"


# 3. 구단별 영문명 설정
team_map = {
    "두산": "doosan",
    "KIA": "kia",
    "SSG": "ssg",
    "삼성": "samsung",
    "LG": "lg",
    "KT": "kt",
    "NC": "nc",
    "롯데": "lotte",
    "한화": "hanwha",
    "키움": "kiwoom"
}


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 데이터 ==========")

    df = pd.read_csv(
        data_path / f"kbo_pbp_{year}_teams.csv",
        encoding="utf-8-sig",
        low_memory=False
    )

    # 5. 연도별 저장 폴더 생성
    year_path = output_path / str(year)
    year_path.mkdir(parents=True, exist_ok=True)

    # 6. 구단별 경기 데이터 추출
    for team, team_eng in team_map.items():

        team_game = df[
            (df["home_team"] == team) |
            (df["away_team"] == team)
        ]

        # 7. 경기 날짜 및 투구 순서 정렬
        team_game = team_game.sort_values(
            ["game_date", "game_pk", "at_bat_number", "pitch_number"]
        )

        # 8. 경기 수 확인
        game_count = team_game["game_pk"].nunique()

        # 9. 구단별 데이터 저장
        team_game.to_csv(
            year_path / f"kbo_{year}_{team_eng}_game.csv",
            index=False,
            encoding="utf-8-sig"
        )

        # 10. 저장 결과 출력
        print(f"{team} : {game_count}경기 / {len(team_game):,}행 저장 완료")


print("\n전체 구단 데이터 저장 완료")