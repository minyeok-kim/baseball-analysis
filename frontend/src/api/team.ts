import type { Team } from "../types/team"


// 백엔드 서버 주소
const API_URL = "http://127.0.0.1:8000"


// 전체 구단 조회
export async function getTeams(): Promise<Team[]> {

  const response = await fetch(`${API_URL}/api/teams`)

  if (!response.ok) {
    throw new Error("구단 정보를 불러오지 못했습니다.")
  }

  const data: Team[] = await response.json()

  return data
}