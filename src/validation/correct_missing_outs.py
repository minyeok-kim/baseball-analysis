# 1. 라이브러리 불러오기
from pathlib import Path
import pandas as pd


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "processed"
validation_path = BASE_DIR / "data" / "validation"
output_path = BASE_DIR / "data" / "corrected"

output_path.mkdir(parents=True, exist_ok=True)


# 3. 기존 검증 결과 불러오기
report = pd.read_csv(
    validation_path / "missing_outs_report.csv",
    encoding="utf-8-sig"
)

results = []


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 아웃카운트 보정 ==========")

    df = pd.read_csv(
        data_path / f"kbo_pbp_{year}_teams.csv",
        encoding="utf-8-sig",
        low_memory=False
    )


    # 5. 경기 및 투구 순서 정렬
    df = df.sort_values(
        ["game_pk", "at_bat_number", "pitch_number"]
    )


    # 6. 수비팀 설정
    df["수비팀"] = df["home_team"].where(
        df["inning_topbot"] == "top",
        df["away_team"]
    )


    # 7. 같은 경기에서 해당 팀의 다음 수비 투수 확인
    defense = df.groupby(["game_pk", "수비팀"])

    df["다음수비투수"] = defense["pitcher"].shift(-1)
    df["다음수비투수명"] = defense["pitcher_name"].shift(-1)


    # 8. 타석별 마지막 기록 추출
    pa = df.drop_duplicates(
        ["game_pk", "at_bat_number"],
        keep="last"
    ).copy()

    pa["시즌"] = year


    # 9. 기존 검증 결과 연결
    pa = pa.merge(
        report[["game_pk", "at_bat_number", "구분", "다음타석"]],
        on=["game_pk", "at_bat_number"],
        how="left",
        validate="1:1"
    )


    # 10. 기존 아웃카운트 계산
    pa["원본아웃"] = pa["post_outs"] - pa["outs_when_up"]

    pa["팀보정량"] = 0
    pa["판정"] = "변경 없음"


    # 11. 공수 교대 전 누락 확인
    missing = (
        (pa["구분"] == "공수 교대 전 누락 의심") &
        (pa["post_outs"] == 2) &
        (pa["다음타석"] == pa["at_bat_number"] + 2)
    )


    # 12. 동일 투수 여부 확인 (선수 ID 기준)
    same_pitcher = (
        (pa["pitcher"] == pa["다음수비투수"]) &
        pa["pitcher"].notna()
    )


    # 13. 공수 교대 전 누락 보정
    pa.loc[missing, "팀보정량"] = 1

    pa.loc[
        missing & same_pitcher,
        "판정"
    ] = "동일 투수 추정"

    pending = missing & ~same_pitcher

    pa.loc[
        pending,
        "판정"
    ] = "투수 확인 필요"


    # 14. 아웃카운트 역행 보정
    reverse = (
        (pa["구분"] == "아웃 수 역행") &
        (pa["events"] == "field_out") &
        (pa["outs_when_up"] == 2) &
        (pa["post_outs"] == 0)
    )

    pa.loc[reverse, "팀보정량"] = 3
    pa.loc[reverse, "판정"] = "아웃 수 역행 수정"


    # 15. 2025년 5월 18일 SSG vs 한화
    # 문현빈 홈 도루 실패로 경기 종료
    final_out = (
        (pa["game_pk"] == "20250518SKHH02025") &
        (pa["at_bat_number"] == 86)
    )

    pa.loc[final_out, "팀보정량"] = 1
    pa.loc[final_out, "판정"] = "홈 도루 실패"


    # 16. 최종 아웃카운트 계산
    pa["팀아웃"] = pa["원본아웃"] + pa["팀보정량"]

    # 투수 확인이 필요한 경우 개인 기록 반영 보류
    pa["투수아웃"] = pa["팀아웃"] - pending.astype(int)


    # 17. 보정 결과 출력
    print("보정 전 아웃 :", pa["원본아웃"].sum())
    print("보정 후 팀 아웃 :", pa["팀아웃"].sum())
    print("보정 후 투수 아웃 :", pa["투수아웃"].sum())
    print("투수 확인 필요 :", pending.sum())


    # 18. 연도별 보정 데이터 저장
    pa.to_csv(
        output_path / f"kbo_{year}_corrected_outs.csv",
        index=False,
        encoding="utf-8-sig"
    )


    # 19. 보정 내역 추출
    columns = [
        "시즌",
        "game_date",
        "game_pk",
        "수비팀",
        "inning",
        "inning_topbot",
        "at_bat_number",
        "pitcher",
        "pitcher_name",
        "다음수비투수명",
        "원본아웃",
        "팀아웃",
        "투수아웃",
        "판정"
    ]

    results.append(
        pa.loc[pa["구분"].notna(), columns]
    )


# 20. 전체 보정 내역 통합
log = pd.concat(results, ignore_index=True)


# 21. 전체 보정 내역 저장
log.to_csv(
    validation_path / "outs_correction_report.csv",
    index=False,
    encoding="utf-8-sig"
)


# 22. 투수 교체 확인 필요 목록 저장
review = log[log["판정"] == "투수 확인 필요"]

review.to_csv(
    validation_path / "pitcher_review.csv",
    index=False,
    encoding="utf-8-sig"
)


# 23. 최종 결과 출력
print("\n========== 전체 보정 결과 ==========")

print(log["판정"].value_counts())

print("\n아웃카운트 보정 완료")