# 1. 라이브러리 불러오기
from pathlib import Path
import pandas as pd


# 2. 경로 설정
BASE_DIR = Path(__file__).resolve().parents[2]

data_path = BASE_DIR / "data" / "corrected"
validation_path = BASE_DIR / "data" / "validation"


# 3. 수동 보정 데이터 불러오기
manual = pd.read_csv(
    validation_path / "manual_outs.csv",
    encoding="utf-8-sig"
)


# 4. 연도별 데이터 불러오기
for year in range(2023, 2027):

    print(f"\n========== {year}년 수동 보정 ==========")

    pa = pd.read_csv(
        data_path / f"kbo_{year}_corrected_outs.csv",
        encoding="utf-8-sig",
        low_memory=False
    )

    manual_year = manual[manual["시즌"] == year].copy()


    # 5. 보정 대상 일치 여부 확인
    check = [
        "game_pk",
        "수비팀",
        "inning",
        "inning_topbot",
        "at_bat_number"
    ]

    pending = pa[pa["판정"] == "투수 확인 필요"]

    pd.testing.assert_frame_equal(
        pending[check].sort_values(check, ignore_index=True),
        manual_year[check].sort_values(check, ignore_index=True)
    )


    # 6. 투수별 집계 기준 설정
    keys = [
        "game_pk",
        "수비팀",
        "pitcher",
        "pitcher_name"
    ]


    # 7. 기존 투수 아웃카운트 추출
    original = pa[keys + ["투수아웃"]].copy()


    # 8. 수동 보정 데이터 컬럼명 통일
    extra = manual_year.rename(
        columns={"추가아웃": "투수아웃"}
    )

    extra = extra[keys + ["투수아웃"]]


    # 9. 기존 기록과 수동 보정 기록 통합
    combined = pd.concat(
        [original, extra],
        ignore_index=True
    )


    # 10. 경기별 투수 개인 아웃카운트 집계
    result = combined.groupby(
        keys,
        as_index=False
    )["투수아웃"].sum()


    # 11. 시즌 설정
    result["시즌"] = year


    # 12. 투구 이닝 변환
    result["IP"] = (
        (result["투수아웃"] // 3).astype(str)
        + "."
        + (result["투수아웃"] % 3).astype(str)
    )


    # 13. 경기별 팀 아웃과 투수 아웃 비교
    team_outs = pa.groupby(
        ["game_pk", "수비팀"]
    )["팀아웃"].sum()

    pitcher_outs = result.groupby(
        ["game_pk", "수비팀"]
    )["투수아웃"].sum()


    # 14. 보정 결과 검증
    if not team_outs.equals(pitcher_outs):
        raise ValueError(f"{year}년 아웃카운트 불일치 발생")


    # 15. 결과 출력
    print("수동 보정 건수 :", len(extra))
    print("보정 전 투수 아웃 :", original["투수아웃"].sum())
    print("보정 후 투수 아웃 :", result["투수아웃"].sum())
    print("전체 팀 아웃 :", team_outs.sum())
    print("검증 결과 : 일치")


    # 16. 최종 데이터 저장
    result.to_csv(
        data_path / f"kbo_{year}_pitcher_outs.csv",
        index=False,
        encoding="utf-8-sig"
    )


print("\n전체 시즌 수동 보정 완료")