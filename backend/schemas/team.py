# 1. 라이브러리 불러오기
from pydantic import BaseModel


# 2. 구단 정보 응답 데이터 구조
class TeamResponse(BaseModel):

    team_id: str
    team_name: str
    team_color: str | None
    stadium: str | None