# 1. 라이브러리 불러오기
from pydantic import BaseModel


# 2. 투수 정보 응답 데이터 구조
class SeasonLine(BaseModel):
    team_id: str | None
    team_name: str
    games: int
    outs: int
    wins: int
    losses: int
    saves: int
    holds: int
    strikeouts: int | None
    walks: int | None
    hits_allowed: int | None
    home_runs_allowed: int | None
    hit_by_pitch: int | None
    runs_allowed: int | None
    earned_runs: int
    era: float | None
    whip: float | None
    k_per_9: float | None
    bb_per_9: float | None
    hr_per_9: float | None
    k_bb: float | None
    fip: float | None
    avg_against: float | None
    obp_against: float | None
    slg_against: float | None
    ops_against: float | None
    babip: float | None


class PitcherResponse(BaseModel):
    season_stats: list[SeasonLine]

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
    
# 투수 구종별 성적 응답 데이터 구조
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

    # 구종별 세부 지표
    metrics: dict[str, int | float | None] | None = None