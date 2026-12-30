// 투수 기본 정보 타입

export type SeasonLine = {
  team_id: string | null
  team_name: string
  games: number
  outs: number
  wins: number
  losses: number
  saves: number
  holds: number
  strikeouts: number | null
  walks: number | null
  hits_allowed: number | null
  home_runs_allowed: number | null
  hit_by_pitch: number | null
  runs_allowed: number | null
  earned_runs: number
  era: number | null
}

export type Pitcher = {
  season_stats: SeasonLine[]
  season: number
  team_id: string
  team_name: string
  player_id: number
  player_name: string
  role: string
  games: number
  games_started: number
  games_relieved: number
  outs: number
  ip: string
}

// 투수 구종별 분석 데이터 타입

export type PitchType = {
  season: number
  team_id: string
  team_name: string
  player_id: number
  player_name: string
  pitch_name: string
  pitch_count: number
  usage_rate: number
  avg_speed: number | null
  max_speed: number | null
  min_speed: number | null
}
