import { Fragment, useEffect, useState } from "react"

import { getPitchers } from "../api/pitcher"
import type { Pitcher } from "../types/pitcher"

import PitcherDetail from "../components/pitcher/PitcherDetail"

// 전달받을 데이터 타입
type PitcherPageProps = {
  selectedYear: string
  selectedTeam: string
}


// 보직 목록
const roles = ["전체", "선발", "불펜", "마무리"]

function roleLabel(role: string) {
  return role === "마무리 후보" ? "마무리" : role
}


function PitcherPage({
  selectedYear,
  selectedTeam,
}: PitcherPageProps) {

  // 투수 목록
  const [pitchers, setPitchers] = useState<Pitcher[]>([])

  // 선택한 보직
  const [selectedRole, setSelectedRole] = useState("전체")
  const [selectedPitcher, setSelectedPitcher] = useState<string | null>(null)

  // 로딩 및 오류 상태
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")


  // 시즌 및 구단 변경 시 투수 조회
  useEffect(() => {

    const controller = new AbortController()

    async function loadPitchers() {

      try {

        setLoading(true)
        setError("")

        const data = await getPitchers(
          selectedYear,
          selectedTeam,
          controller.signal
        )

        if (!controller.signal.aborted) {
          setPitchers(data)
        }

      } catch {

        if (!controller.signal.aborted) {
          setError("투수 정보를 불러오지 못했습니다.")
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false)
        }

      }
    }

    loadPitchers()

    return () => controller.abort()

  }, [selectedYear, selectedTeam])


  // 보직별 필터링
  const filteredPitchers = pitchers.filter(
    (pitcher) =>
      selectedRole === "전체" ||
      roleLabel(pitcher.role) === selectedRole
  )


  // 로딩 화면
  if (loading) {
    return (
      <p className="text-slate-400">
        투수 정보를 불러오는 중입니다.
      </p>
    )
  }


  // 오류 화면
  if (error) {
    return (
      <p className="text-red-400">
        {error}
      </p>
    )
  }


  return (
    <div>

      {/* 페이지 제목 */}
      <div className="mb-6">

        <h1 className="text-3xl font-bold text-white">
          투수 분석
        </h1>

        <p className="mt-2 text-slate-400">
          {selectedYear} 시즌 · 총 {filteredPitchers.length}건
        </p>

      </div>


      {/* 보직 선택 버튼 */}
      <div className="mb-6 flex flex-wrap gap-3">

        {roles.map((role) => (

          <button
            key={role}
            onClick={() => setSelectedRole(role)}
            className={`rounded-lg px-5 py-2 text-sm font-medium transition-colors ${
              selectedRole === role
                ? "bg-blue-600 text-white"
                : "bg-slate-800 text-slate-400 hover:bg-slate-700"
            }`}
          >
            {role}
          </button>

        ))}

      </div>


      {/* 투수 명단 테이블 */}
      <div className="overflow-x-auto rounded-xl border border-slate-700">

        <table className="w-full text-center text-sm">

          <thead className="bg-slate-800 text-slate-300">

            <tr>
              <th className="px-4 py-4">구단</th>
              <th className="px-4 py-4">선수명</th>
              <th className="px-4 py-4">보직</th>
              <th className="px-4 py-4">등판</th>
              <th className="px-4 py-4">선발</th>
              <th className="px-4 py-4">구원</th>
              <th className="px-4 py-4">IP</th>
            </tr>

          </thead>


          <tbody className="divide-y divide-slate-800 text-slate-300">

            {filteredPitchers.map((pitcher) => {
              const pitcherKey = `${pitcher.season}-${pitcher.team_id}-${pitcher.player_id}`
              const isSelected = selectedPitcher === pitcherKey

              return (
                <Fragment key={pitcherKey}>
                  <tr className={isSelected ? "bg-blue-600/15" : "hover:bg-slate-800"}>
                    <td className="px-4 py-4">{pitcher.team_name}</td>
                    <td className="px-4 py-4">
                      <button
                        type="button"
                        aria-expanded={isSelected}
                        onClick={() => setSelectedPitcher(isSelected ? null : pitcherKey)}
                        className="cursor-pointer font-semibold text-blue-400 hover:text-blue-300 hover:underline"
                      >
                        {pitcher.player_name}
                        <span aria-hidden="true" className="ml-2 text-xs">
                          {isSelected ? "▲" : "▼"}
                        </span>
                      </button>
                    </td>
                    <td className="px-4 py-4">{roleLabel(pitcher.role)}</td>
                    <td className="px-4 py-4">{pitcher.games}</td>
                    <td className="px-4 py-4">{pitcher.games_started}</td>
                    <td className="px-4 py-4">{pitcher.games_relieved}</td>
                    <td className="px-4 py-4">{pitcher.ip}</td>
                  </tr>

                  {isSelected && (
                    <tr>
                      <td colSpan={7} className="p-0">
                        <PitcherDetail pitcher={pitcher} />
                      </td>
                    </tr>
                  )}
                </Fragment>
              )
            })}

          </tbody>

        </table>


        {/* 조회 결과가 없는 경우 */}
        {filteredPitchers.length === 0 && (

          <p className="py-10 text-center text-slate-400">
            해당 조건의 투수가 없습니다.
          </p>

        )}

      </div>

    </div>
  )
}

export default PitcherPage
