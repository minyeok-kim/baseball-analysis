# 1. 라이브러리 불러오기
from fastapi import APIRouter, HTTPException, Query
from backend.services.pitcher_analysis import (
    analyze,
    get_pitch_locations
)
from backend.services.pitcher_profile import official_profile

from backend.schemas.pitcher import (
    PitcherResponse,
    PitchTypeResponse
)

from backend.services.pitcher_service import (
    get_pitchers,
    get_pitcher_pitches
)
# 2. 투수 API 라우터 설정
router = APIRouter(
    prefix="/api/pitchers",
    tags=["Pitchers"]
)


# 3. 투수 목록 조회 API
@router.get(
    "",
    response_model=list[PitcherResponse],
    summary="투수 목록 및 기본 성적 조회"
)
def read_pitchers(

    season: int | None = Query(
        default=None,
        description="시즌 연도"
    ),

    team_id: str | None = Query(
        default=None,
        description="구단 코드 (OB, LG, HT 등)"
    ),

    role: str | None = Query(
        default=None,
        description="투수 보직 (선발, 불펜, 마무리 후보)"
    ),

    player_name: str | None = Query(
        default=None,
        description="선수 이름 검색"
    )

):

    return get_pitchers(
        season=season,
        team_id=team_id,
        role=role,
        player_name=player_name
    )
    
@router.get("/{player_id}/seasons", response_model=list[PitcherResponse])
def seasons(player_id: int):
    return get_pitchers(player_id=player_id)


@router.get("/{player_id}/profile")
def profile(player_id: int):
    if not get_pitchers(player_id=player_id):
        raise HTTPException(404, "선수 기록 없음")
    return official_profile(player_id)


@router.get("/{player_id}/analysis")
def analysis(player_id: int, season: int = Query(ge=2023, le=2026), team_id: str = Query()):
    rows = get_pitchers(season=season, team_id=team_id, player_id=player_id)
    if not rows:
        raise HTTPException(404, "시즌 기록 없음")
    return analyze(season, player_id, rows[0]["team_name"])


# 4. 투수 개인별 구종 조회 API
@router.get(
    "/{player_id}/pitches",
    response_model=list[PitchTypeResponse],
    summary="투수 개인별 구종 분석 조회"
)
def read_pitcher_pitches(

    player_id: int,

    season: int | None = Query(
        default=None,
        description="시즌 연도"
    ),

    team_id: str | None = Query(
        default=None,
        description="구단 코드 (OB, LG, HT 등)"
    )

):

    return get_pitcher_pitches(
        player_id=player_id,
        season=season,
        team_id=team_id
    )

# 투수별 투구 위치 조회 API
@router.get(
    "/{player_id}/locations",
    summary="투수별 투구 위치 조회"
)
def read_pitch_locations(
    player_id: int,
    season: int = Query(ge=2023, le=2026),
    team_id: str = Query()
):

    rows = get_pitchers(
        season=season,
        team_id=team_id,
        player_id=player_id
    )

    if not rows:
        raise HTTPException(
            status_code=404,
            detail="해당 투수의 기록이 없습니다."
        )

    return get_pitch_locations(
        season,
        player_id,
        rows[0]["team_name"]
    )