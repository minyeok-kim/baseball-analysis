# 1. 라이브러리 불러오기
import pandas as pd
from pathlib import Path


# 2. 데이터 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "raw"


# 3. 구단명 매핑 딕셔너리
team_map = {
    "OB": "두산",
    "HT": "KIA",
    "SK": "SSG",
    "SS": "삼성",
    "LG": "LG",
    "KT": "KT",
    "NC": "NC",
    "LT": "롯데",
    "HH": "한화",
    "WO": "키움"
}


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 데이터 ==========")

    df = pd.read_parquet(data_path / f"kbo_pbp_{year}.parquet")

    # 5. 데이터 기본 정보 확인
    print(df.head())
    print(df.shape)
    print(df.columns)

    df.info()

    # 6. 결측치 확인
    print(df.isnull().sum())

       # 7. 구단명 변경
    df["home_team"] = df["home_team"].replace(team_map)
    df["away_team"] = df["away_team"].replace(team_map)

    # 8. 변경된 데이터 저장
    output_path = BASE_DIR / "data" / "processed"
    output_path.mkdir(exist_ok=True)

    df.to_csv(
        output_path / f"kbo_pbp_{year}_teams.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print(f"{year}년 데이터 저장 완료")