import { useEffect, useState } from "react"

import Sidebar from "./components/layout/Sidebar"
import Header from "./components/layout/Header"

import { getTeams } from "./api/team"
import type { Team } from "./types/team"

import PitcherPage from "./pages/PitcherPage"
import PlayerPage from "./pages/PlayerPage"
import { go, listRoute, useRoute } from "./navigation"

function App() {

  const route = useRoute()
  const activeMenu = route.get("menu") || "대시보드"
  const selectedYear = route.get("year") || "2026"
  const selectedTeam = route.get("team") || ""
  const player = Number(route.get("player"))

  // DB에서 불러온 구단 목록
  const [teams, setTeams] = useState<Team[]>([])

  // 데이터 로딩 상태
  const [loading, setLoading] = useState(true)

  // 오류 상태
  const [error, setError] = useState("")


  // 홈페이지 최초 실행 시 구단 정보 조회
  useEffect(() => {

    async function loadTeams() {

      try {

        const data = await getTeams()

        setTeams(data)

      } catch {

        setError("구단 정보를 불러오지 못했습니다.")

      } finally {

        setLoading(false)

      }
    }

    loadTeams()

  }, [])


  // 선택한 구단 정보 조회
  const currentTeam = teams.find(
    (team) => team.team_id === selectedTeam
  )


  return (
    <div className="flex h-screen overflow-hidden bg-[#0F172A]">

      {/* 좌측 사이드바 */}
      <Sidebar
        activeMenu={activeMenu}
        setActiveMenu={menu => go({ ...listRoute, menu })}
      />


      {/* 헤더 및 메인 콘텐츠 영역 */}
      <div className="flex min-w-0 flex-1 flex-col">

        {/* 상단 헤더 */}
        <Header
          activeMenu={activeMenu}
          selectedYear={selectedYear}
          setSelectedYear={year => go({ year })}
          selectedTeam={selectedTeam}
          setSelectedTeam={team => go({ ...listRoute, team })}
          teams={teams}
        />


        {/* 메인 콘텐츠 */}
        <main key={activeMenu + player} className="flex-1 overflow-y-auto p-4 lg:p-8">
          {activeMenu === "투수 분석" && player > 0 ? (
            <PlayerPage key={player} player={player} year={Number(selectedYear)} />
          ) : activeMenu === "투수 분석" ? (
            <PitcherPage
              selectedYear={selectedYear}
              selectedTeam={selectedTeam}
            />
          ) : (
            <>
              <h1 className="text-3xl font-bold text-white">
                KBO Baseball Analytics Platform
              </h1>

              <p className="mt-3 text-slate-400">
                {selectedYear} 시즌 · {currentTeam?.team_name ?? "전체 구단"}
              </p>


              {/* 로딩 상태 */}
              {loading && (
                <p className="mt-6 text-slate-400">
                  구단 정보를 불러오는 중입니다.
                </p>
              )}


              {/* 오류 메시지 */}
              {error && (
                <p className="mt-6 text-red-400">
                  {error}
                </p>
              )}


              {/* DB 연동 확인용 구단 정보 */}
              {currentTeam && (

                <div className="mt-8 max-w-md rounded-xl border border-slate-700 bg-slate-800 p-6">

                  <h2 className="text-xl font-bold text-white">
                    {currentTeam.team_name}
                  </h2>

                  <p className="mt-4 text-slate-300">
                    구단 코드 : {currentTeam.team_id}
                  </p>

                  <p className="mt-2 text-slate-300">
                    홈구장 : {currentTeam.stadium}
                  </p>

                  <div className="mt-3 flex items-center gap-3">

                    <span className="text-slate-300">
                      구단 색상
                    </span>

                    <div
                      className="h-6 w-6 rounded-full border border-slate-500"
                      style={{
                        backgroundColor: currentTeam.team_color ?? "#64748B"
                      }}
                    />

                    <span className="text-slate-400">
                      {currentTeam.team_color}
                    </span>

                  </div>

                </div>

              )}
            </>
          )}
        </main>

      </div>

    </div>
  )
}

export default App
