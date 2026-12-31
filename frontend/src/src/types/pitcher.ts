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
  whip: number | null
  k_per_9: number | null
  bb_per_9: number | null
  hr_per_9: number | null
  k_bb: number | null
  fip: number | null
  avg_against: number | null
  obp_against: number | null
  slg_against: number | null
  ops_against: number | null
  babip: number | null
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

// 구종별 세부 지표
export type PitchMetrics = {
  ab: number
  hit: number
  hr: number

  swing: number
  miss: number
  strike: number
  two: number

  n: number
  tracked: number

  whiff: number | null
  strike_pct: number | null
  avg: number | null
  finish: number | null

  horizontal: number | null
  vertical: number | null
}


// 투수 구종별 분석 데이터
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

  metrics: PitchMetrics | null
}