from pathlib import Path
import pandas as pd


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "corrected"
output_path = BASE_DIR / "data" / "pitcher"

output_path.mkdir(parents=True, exist_ok=True)

# 3. 투구 이닝 변환 함수
def convert_ip(outs):
    return f"{outs // 3}.{outs % 3}"


# 4. 전체 시즌 결과 저장 리스트
all_stats = []


# 5. 연도별 데이터 처리
for year in range(2023, 2027):

    print(f"\n========== {year}년 투수 성적 집계 ==========")

    # 6. 보정 완료 데이터 불러오기
    df = pd.read_csv(
        data_path / f"kbo_{year}_pitcher_outs.csv",
        encoding="utf-8-sig"
    )


    # 7. 전체 투구 데이터 불러오기
    pitches = pd.read_csv(
        BASE_DIR / "data" / "processed" / f"kbo_pbp_{year}_teams.csv",
        encoding="utf-8-sig",
        usecols=[
            "game_pk", "home_team", "away_team",
            "inning_topbot", "pitcher", "pitcher_name"
        ]
    )


    # 8. 수비팀 설정
    pitches["수비팀"] = pitches["home_team"].where(
        pitches["inning_topbot"] == "top",
        pitches["away_team"]
    )


    # 9. 실제 등판한 투수 목록 추출
    keys = ["수비팀", "pitcher", "pitcher_name", "game_pk"]

    extra = pitches[keys].drop_duplicates().copy()

    extra["투수아웃"] = 0


    # 10. 보정 데이터와 실제 등판 기록 통합
    games = pd.concat(
        [df, extra],
        ignore_index=True
    )


    # 11. 중복 제거 (기존 보정 기록 우선 유지)
    games = games.drop_duplicates(
        ["수비팀", "pitcher", "game_pk"],
        keep="first"
    )


    # 12. 구단별 투수 개인 성적 집계
    stats = games.groupby(
        ["수비팀", "pitcher", "pitcher_name"],
        as_index=False
    ).agg(
        G=("game_pk", "nunique"),
        OUT=("투수아웃", "sum")
    )


    # 13. 투구 이닝 계산
    stats["IP"] = stats["OUT"].apply(convert_ip)


    # 14. 컬럼명 변경
    stats = stats.rename(columns={
        "수비팀": "팀명",
        "pitcher": "선수ID",
        "pitcher_name": "선수명"
    })


    # 15. 시즌 추가
    stats.insert(0, "시즌", year)


    # 16. 구단별 투구 이닝 내림차순 정렬
    stats = stats.sort_values(
        ["팀명", "OUT"],
        ascending=[True, False]
    ).reset_index(drop=True)


    # 17. 아웃카운트 집계 검증
    if stats["OUT"].sum() != df["투수아웃"].sum():
        raise ValueError(f"{year}년 아웃카운트 불일치 발생")


    # 18. 연도별 투수 성적 저장
    stats.to_csv(
        output_path / f"kbo_{year}_pitcher_basic_stats.csv",
        index=False,
        encoding="utf-8-sig"
    )


    # 19. 구단별 요약
    team_stats = stats.groupby(
        "팀명",
        as_index=False
    ).agg(
        투수수=("선수ID", "nunique"),
        총등판수=("G", "sum"),
        총아웃=("OUT", "sum")
    )

    team_stats["IP"] = team_stats["총아웃"].apply(convert_ip)


    # 20. 집계 결과 출력
    print(team_stats.to_string(index=False))

    print("\n전체 투수 수 :", stats["선수ID"].nunique())
    print("전체 등판 수 :", stats["G"].sum())
    print("전체 아웃 수 :", stats["OUT"].sum())


    # 21. 이적 선수 확인
    transfer = stats[
        stats.duplicated("선수ID", keep=False)
    ]

    if not transfer.empty:
        print("\n========== 이적 선수 ==========")
        print(transfer.to_string(index=False))


    # 22. 전체 시즌 결과 추가
    all_stats.append(stats)


# 23. 전체 시즌 데이터 통합
total_stats = pd.concat(all_stats, ignore_index=True)


# 24. 통합 데이터 저장
total_stats.to_csv(
    output_path / "kbo_2023_2026_pitcher_basic_stats.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n전체 시즌 투수 기본 성적 저장 완료")