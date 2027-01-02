import type { Pitcher, PitchType } from "../types/pitcher"


// 백엔드 서버 주소
const API_URL = "http://127.0.0.1:8000"

export async function playerData<T>(id: number, path: string, signal: AbortSignal): Promise<T> {
  const response = await fetch(`${API_URL}/api/pitchers/${id}/${path}`, { signal })
  if (!response.ok) throw new Error("선수 기록을 불러오지 못했습니다.")
  return response.json()
}


// 투수 목록 조회
export async function getPitchers(
  season: string,
  teamId: string,
  signal?: AbortSignal
): Promise<Pitcher[]> {

  const params = new URLSearchParams()

  // 시즌 설정
  params.set("season", season)

  // 구단 설정
  if (teamId) {
    params.set("team_id", teamId)
  }

  // API 요청
  const response = await fetch(
    `${API_URL}/api/pitchers?${params.toString()}`,
    { signal }
  )

  if (!response.ok) {
    throw new Error("투수 정보를 불러오지 못했습니다.")
  }

  return response.json()
}

// 투수 개인별 구종 조회
export async function getPitcherPitches(
  playerId: number,
  season: number,
  teamId: string,
  signal?: AbortSignal
): Promise<PitchType[]> {

  const params = new URLSearchParams()

  params.set("season", String(season))
  params.set("team_id", teamId)

  const response = await fetch(
    `${API_URL}/api/pitchers/${playerId}/pitches?${params.toString()}`,
    { signal }
  )

  if (!response.ok) {
    throw new Error("구종 정보를 불러오지 못했습니다.")
  }

  return response.json()
}
