// 투수 기본 정보 타입

export type Pitcher = {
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