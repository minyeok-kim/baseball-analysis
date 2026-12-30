# 1. 라이브러리 불러오기
from pydantic import BaseModel


# 2. 투수 정보 응답 데이터 구조
class PitcherResponse(BaseModel):

    season: int
    team_id: str
    team_name: str
    player_id: int
    player_name: str
    role: str
    games: int
    games_started: int
    games_relieved: int
    outs: int
    ip: str
    
# 3. 투수 구종별 성적 응답 데이터 구조
class PitchTypeResponse(BaseModel):

    season: int
    team_id: str
    team_name: str
    player_id: int
    player_name: str
    pitch_name: str
    pitch_count: int
    usage_rate: float
    avg_speed: float | None
    max_speed: float | None
    min_speed: float | None