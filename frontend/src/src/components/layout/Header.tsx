import {
  Bell,
  User,
  CalendarDays,
  Shield,
} from "lucide-react"

import type { Team } from "../../types/team"

// Header에서 전달받을 데이터의 타입 정의
type HeaderProps = {
  teams: Team[]
  activeMenu: string
  selectedYear: string
  setSelectedYear: (year: string) => void
  selectedTeam: string
  setSelectedTeam: (team: string) => void
}


// 시즌 목록
const years = ["2026", "2025", "2024", "2023"]


function Header({
  teams,
  activeMenu,
  selectedYear,
  setSelectedYear,
  selectedTeam,
  setSelectedTeam,
}: HeaderProps) {

  return (
    <header className="flex min-h-20 flex-wrap items-center justify-between gap-4 border-b border-slate-800 bg-[#0B1120] px-8 py-4">

      {/* 현재 페이지 제목 */}
      <div>
        <h2 className="text-xl font-bold text-white">
          {activeMenu}
        </h2>
      </div>


      {/* 헤더 우측 영역 */}
      <div className="flex flex-wrap items-center gap-4">

        {/* 시즌 선택 */}
        <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800 px-4 py-2">

          <CalendarDays size={17} className="text-slate-400" />

          <select
            aria-label="시즌 선택"
            value={selectedYear}
            onChange={(e) => setSelectedYear(e.target.value)}
            className="cursor-pointer bg-slate-800 text-sm text-white focus:outline-none"
          >

            {years.map((year) => (
              <option key={year} value={year}>
                {year} 시즌
              </option>
            ))}

          </select>

        </div>


        {/* 구단 선택 */}
        <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800 px-4 py-2">

          <Shield size={17} className="text-slate-400" />

          <select
            aria-label="구단 선택"
            value={selectedTeam}
            onChange={(e) => setSelectedTeam(e.target.value)}
            className="cursor-pointer bg-slate-800 text-sm text-white focus:outline-none"
          >

            <option value="">전체 구단</option>
            {teams.map((team) => (
              <option key={team.team_id} value={team.team_id}>
                {team.team_name}
              </option>
            ))}

          </select>

        </div>


        {/* 구분선 */}
        <div className="h-7 w-px bg-slate-700" />


        {/* 알림 영역 */}
        <button
          disabled
          aria-label="알림 준비 중"
          className="rounded-lg p-2 text-slate-400"
        >
          <Bell size={21} />
        </button>


        {/* 사용자 프로필 */}
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-700">

          <User size={21} className="text-slate-300" />

        </div>

      </div>

    </header>
  )
}

export default Header
