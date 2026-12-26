# 1. 라이브러리 불러오기
from pathlib import Path
import pandas as pd


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "processed"
output_path = BASE_DIR / "data" / "validation"

output_path.mkdir(parents=True, exist_ok=True)


# 3. 전체 검증 결과 저장 리스트
results = []


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 데이터 검증 ==========")

    df = pd.read_csv(
        data_path / f"kbo_pbp_{year}_teams.csv",
        encoding="utf-8-sig",
        low_memory=False
    )


    # 5. 경기 및 투구 순서 정렬
    df = df.sort_values(
        ["game_pk", "at_bat_number", "pitch_number"]
    )


    # 6. 타석별 마지막 기록 추출
    pa = df.drop_duplicates(
        ["game_pk", "at_bat_number"],
        keep="last"
    ).copy()


    # 7. 시즌 및 수비팀 설정
    pa["시즌"] = year

    pa["수비팀"] = pa["home_team"].where(
        pa["inning_topbot"] == "top",
        pa["away_team"]
    )


    # 8. 이닝별 그룹화
    half = pa.groupby(
        ["game_pk", "inning", "inning_topbot"]
    )


    # 9. 다음 타석의 아웃카운트 확인
    next_outs = half["outs_when_up"].shift(-1)

    next_pa = pa.groupby("game_pk")["at_bat_number"].shift(-1)

    pa["다음타석"] = next_pa.astype("Int64")


    # 10. 오류 유형 초기화
    pa["구분"] = ""


    # 11. 이닝 중간 아웃카운트 누락 확인
    pa.loc[
        next_outs > pa["post_outs"],
        "구분"
    ] = "이닝 중간 누락 의심"


    # 12. 공수 교대 전 아웃카운트 누락 확인
    change = next_outs.isna() & next_pa.notna()

    pa.loc[
        change & (pa["post_outs"] < 3),
        "구분"
    ] = "공수 교대 전 누락 의심"


    # 13. 아웃카운트 역행 확인
    pa.loc[
        pa["post_outs"] < pa["outs_when_up"],
        "구분"
    ] = "아웃 수 역행"


    # 14. 일반적인 끝내기 경기 제외
    walkoff = (
        (pa["inning"] >= 9) &
        (pa["inning_topbot"] == "bot") &
        (pa["post_home_score"] > pa["post_away_score"])
    )


    # 15. 3아웃 이전 경기 종료 확인
    end = next_pa.isna() & (pa["post_outs"] < 3)

    pa.loc[
        end & ~walkoff,
        "구분"
    ] = "경기 종료 확인"


    # 16. 필요한 컬럼 선택
    columns = [
        "시즌",
        "game_date",
        "game_pk",
        "수비팀",
        "inning",
        "inning_topbot",
        "pitcher_name",
        "at_bat_number",
        "다음타석",
        "outs_when_up",
        "post_outs",
        "구분"
    ]


    # 17. 이상 기록 추출
    error_data = pa.loc[
        pa["구분"] != "",
        columns
    ]

    results.append(error_data)

    print(error_data["구분"].value_counts())


# 18. 전체 시즌 결과 통합
report = pd.concat(results, ignore_index=True)


# 19. 연도별 검증 결과 출력
print("\n========== 연도별 검증 결과 ==========")

print(pd.crosstab(report["시즌"], report["구분"]))


# 20. 구단별 검증 결과 출력
print("\n========== 구단별 검증 결과 ==========")

print(pd.crosstab(report["수비팀"], report["구분"]))


# 21. 검증 결과 CSV 저장
report.to_csv(
    output_path / "missing_outs_report.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n아웃카운트 검증 결과 저장 완료")