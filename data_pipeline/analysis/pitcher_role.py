# 1. 라이브러리 불러오기
from pathlib import Path
import pandas as pd


# 2. 데이터 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "team_game"
output_path = BASE_DIR / "data" / "pitcher"


# 3. 구단별 영문명 설정
teams = {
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


# 4. 투수 보직 분류 함수
def classify_pitchers(df, team):

    # 홈, 원정 구분
    home = df["home_team"] == team
    away = df["away_team"] == team

    # 해당 구단의 투수 데이터 추출
    pitching = df[
        (home & (df["inning_topbot"] == "top")) |
        (away & (df["inning_topbot"] == "bot"))
    ]

    # 경기 및 투구 순서 정렬
    pitching = pitching.sort_values(
        ["game_pk", "at_bat_number", "pitch_number"]
    )

    # 경기별 투수 등판 기록 추출
    games = pitching.drop_duplicates(
        ["game_pk", "pitcher"]
    ).copy()

    # 등판 당시 소속팀 기준 점수 차 계산
    margin = games["home_score"] - games["away_score"]

    games["lead"] = margin.where(
        games["home_team"] == team,
        -margin
    )

    # 선발투수 구분
    games["start"] = ~games.duplicated("game_pk")

    # 구원투수 구분
    games["relief"] = ~games["start"]

    # 마지막 구원투수 구분
    games["finish"] = (
        games["relief"] &
        ~games.duplicated("game_pk", keep="last")
    )

    # 마무리 상황 등판 구분
    games["close"] = (
        games["relief"] &
        (games["inning"] >= 9) &
        games["lead"].between(1, 3)
    )

    # 선수별 등판 기록 집계
    stats = games.groupby("pitcher", as_index=False).agg(
        선수=("pitcher_name", "first"),
        등판=("game_pk", "size"),
        선발=("start", "sum"),
        구원=("relief", "sum"),
        마지막구원=("finish", "sum"),
        마무리상황등판=("close", "sum")
    )

    # 투수 역할 분류
    stats["역할"] = "불펜"

    stats.loc[
        stats["선발"] > stats["구원"],
        "역할"
    ] = "선발"

    stats.loc[
        (stats["구원"] > stats["선발"]) &
        (stats["마무리상황등판"] >= 5),
        "역할"
    ] = "마무리 후보"

    # 데이터 정렬 및 반환
    return stats.sort_values(
        ["선발", "마무리상황등판", "등판"],
        ascending=False
    )


# 5. 연도별 데이터 처리
for year in range(2023, 2027):

    print(f"\n========== {year}년 투수 분류 ==========")

    folder = output_path / str(year)
    folder.mkdir(parents=True, exist_ok=True)

    # 6. 구단별 데이터 처리
    for team, team_eng in teams.items():

        file_path = (
            data_path / str(year) /
            f"kbo_{year}_{team_eng}_game.csv"
        )

        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig",
            dtype={"pitcher": "string"},
            low_memory=False
        )

        # 7. 투수 보직 분류 함수 실행
        stats = classify_pitchers(df, team)

        # 8. 시즌 및 구단 컬럼 추가
        stats.insert(0, "구단", team)
        stats.insert(0, "시즌", year)

        # 9. 선발 등판 횟수 검증
        if stats["선발"].sum() != 144:
            raise ValueError(f"{year}년 {team} 선발 등판 수 확인 필요")

        # 10. 결과 저장
        stats.to_csv(
            folder / f"kbo_{year}_{team_eng}_pitcher_role.csv",
            index=False,
            encoding="utf-8-sig"
        )

        # 11. 분류 결과 출력
        print(f"{team} : {stats['역할'].value_counts().to_dict()}")


print("\n전체 구단 투수 역할 분류 완료")