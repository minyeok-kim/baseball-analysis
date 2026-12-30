# 1. 라이브러리 불러오기
from fastapi import APIRouter

from backend.schemas.team import TeamResponse
from backend.services.team_service import get_all_teams


# 2. 구단 API 라우터 설정
router = APIRouter(
    prefix="/api/teams",
    tags=["Teams"]
)


# 3. 전체 구단 조회 API
@router.get(
    "",
    response_model=list[TeamResponse],
    summary="전체 구단 정보 조회"
)
def read_teams():

    return get_all_teams()