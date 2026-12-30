import type { Pitcher } from "../types/pitcher"


// 백엔드 서버 주소
const API_URL = "http://127.0.0.1:8000"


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