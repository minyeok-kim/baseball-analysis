# 1. 라이브러리 불러오기
from pathlib import Path
import pandas as pd


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "processed"
output_path = BASE_DIR / "data" / "pitcher" / "pitch_type"

output_path.mkdir(parents=True, exist_ok=True)


# 3. 전체 시즌 결과 저장 리스트
all_stats = []


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 구종 분석 ==========")

    df = pd.read_csv(
        data_path / f"kbo_pbp_{year}_teams.csv",
        encoding="utf-8-sig",
        usecols=[
            "game_pk",
            "home_team",
            "away_team",
            "inning_topbot",
            "pitcher",
            "pitcher_name",
            "pitch_number",
            "_naver_pitch_name",
            "release_speed_kmh"
        ]
    )


    # 5. 실제 투구가 없는 기록 제외
    df = df[df["pitch_number"] > 0].copy()


    # 6. 수비팀 설정
    df["팀명"] = df["home_team"].where(
        df["inning_topbot"] == "top",
        df["away_team"]
    )


    # 7. 구종 결측치 처리
    df["구종"] = df["_naver_pitch_name"].fillna("미분류")


    # 8. 구속 0을 결측치로 변환
    df["구속"] = df["release_speed_kmh"].replace(
        0, float("nan")
    )


    # 9. 투수별 구종 데이터 집계
    keys = ["팀명", "pitcher"]

    stats = df.groupby(
        keys + ["구종"],
        as_index=False
    ).agg(
        선수명=("pitcher_name", "first"),
        투구수=("구종", "size"),
        평균구속=("구속", "mean"),
        최고구속=("구속", "max"),
        최저구속=("구속", "min")
    )


    # 10. 투수별 전체 투구 수 계산
    total_pitches = stats.groupby(
        keys
    )["투구수"].transform("sum")


    # 11. 구종별 구사율 계산
    stats["구사율"] = (
        stats["투구수"] / total_pitches
    ) * 100


    # 12. 전체 투구 수 검증
    if stats["투구수"].sum() != len(df):
        raise ValueError(f"{year}년 투구 수 불일치")


    # 13. 선수별 구사율 합계 검증
    usage_check = stats.groupby(keys)["구사율"].sum()

    if not ((usage_check - 100).abs() < 0.000001).all():
        raise ValueError(f"{year}년 구사율 불일치")


    # 14. 소수점 처리
    stats = stats.round({
        "구사율": 2,
        "평균구속": 1
    })


    # 15. 컬럼명 변경
    stats = stats.rename(columns={
        "pitcher": "선수ID"
    })


    # 16. 시즌 추가
    stats.insert(0, "시즌", year)


    # 17. 컬럼 순서 정리
    stats = stats[[
        "시즌",
        "팀명",
        "선수ID",
        "선수명",
        "구종",
        "투구수",
        "구사율",
        "평균구속",
        "최고구속",
        "최저구속"
    ]]


    # 18. 선수별 투구 수 내림차순 정렬
    stats = stats.sort_values(
        ["팀명", "선수ID", "투구수"],
        ascending=[True, True, False]
    ).reset_index(drop=True)


    # 19. 연도별 결과 저장
    stats.to_csv(
        output_path / f"kbo_{year}_pitch_type.csv",
        index=False,
        encoding="utf-8-sig"
    )


    # 20. 집계 결과 출력
    print("전체 구단 수 :", stats["팀명"].nunique())
    print("전체 투수 수 :", stats["선수ID"].nunique())
    print("전체 투구 수 :", stats["투구수"].sum())
    print("미분류 투구 수 :", (df["구종"] == "미분류").sum())
    print("구속 결측치 :", df["구속"].isna().sum())
    print("구사율 검증 : 정상")


    # 21. 전체 시즌 결과 추가
    all_stats.append(stats)


# 22. 전체 시즌 데이터 통합
total_stats = pd.concat(all_stats, ignore_index=True)


# 23. 통합 데이터 저장
total_stats.to_csv(
    output_path / "kbo_2023_2026_pitch_type.csv",
    index=False,
    encoding="utf-8-sig"
)


print("\n전체 시즌 구종 분석 완료")