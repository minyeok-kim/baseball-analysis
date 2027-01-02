import { useEffect, useState } from "react"

import { getPitcherPitches } from "../../api/pitcher"
import AdvancedStats from "./AdvancedStats"
import type { Pitcher, PitchType } from "../../types/pitcher"


// 선수 상세 정보 타입
type PitcherDetailProps = {
  pitcher: Pitcher
}


// 구종별 색상 설정
const pitchColors: Record<string, string> = {
  직구: "#EF4444",
  투심: "#F97316",
  싱커: "#FB923C",
  커터: "#EAB308",
  슬라이더: "#3B82F6",
  커브: "#8B5CF6",
  체인지업: "#22C55E",
  포크: "#06B6D4",
  스위퍼: "#EC4899",
  슬러브: "#A855F7",
  너클볼: "#14B8A6",
  미분류: "#64748B",
}


// 구속 표시 함수
function formatSpeed(speed: number | null) {
  return speed === null ? "-" : speed.toFixed(1)
}


function formatPercent(value?: number | null) {
  return value == null ? "–" : value.toFixed(2) + "%"
}

function formatMovement(value?: number | null) {
  if (value == null) return "–"
  const rounded = value.toFixed(1)
  if (Number(rounded) === 0) return "0.0"
  return value > 0 ? "+" + rounded : rounded
}

const horizontalPitches = ["투심", "싱커", "커터", "슬라이더", "스위퍼"]
const verticalPitches = ["직구", "포크", "커브", "체인지업"]

function PitchMetricsTables({ pitches }: { pitches: PitchType[] }) {
  const tables = [
    {
      title: "구종별 투구 결과",
      columns: ["구종", "헛스윙률", "스트라이크율", "피안타율", "피홈런", "결정구 사용률"],
      description: "결정구 사용률은 2스트라이크 이후 던진 전체 공 중 해당 구종의 비율입니다.",
      cells: ({ metrics: m }: PitchType) => (
        <>
          <td className="text-sky-300" title={m ? `헛스윙 ${m.miss} / 스윙 ${m.swing}` : undefined}>
            {formatPercent(m?.whiff)}
          </td>
          <td>{formatPercent(m?.strike_pct)}</td>
          <td title={m ? `${m.ab}타수 ${m.hit}피안타` : undefined}>{m?.avg?.toFixed(3) ?? "–"}</td>
          <td>{m?.hr ?? "–"}</td>
          <td className="text-emerald-400">{formatPercent(m?.finish)}</td>
        </>
      ),
    },
    {
      title: "구종별 무브먼트",
      columns: ["구종", "전체 투구 수", "측정 투구 수", "수평 (cm)", "수직 (cm)"],
      description: "궤적이 있는 공만으로 추정한 평균입니다. 하늘색은 구종별로 먼저 볼 방향입니다.",
      cells: ({ pitch_name: name, pitch_count, metrics: m }: PitchType) => (
        <>
          <td>{pitch_count.toLocaleString()}</td>
          <td>{m?.tracked?.toLocaleString() ?? "–"}</td>
          <td className={horizontalPitches.includes(name) ? "font-bold text-sky-300" : ""}>
            {formatMovement(m?.horizontal)}
          </td>
          <td className={verticalPitches.includes(name) ? "font-bold text-sky-300" : ""}>
            {formatMovement(m?.vertical)}
          </td>
        </>
      ),
    },
  ]

  return (
    <>
      {tables.map(({ title, columns, description, cells }) => (
        <section key={title} className="mt-8">
          <h3 className="mb-4 text-lg font-semibold text-white">{title}</h3>
          <div className="overflow-x-auto rounded-xl border border-slate-700">
            <table aria-label={title} className="w-full whitespace-nowrap text-center text-sm tabular-nums">
              <thead className="bg-slate-800 text-slate-300">
                <tr>
                  {columns.map(label => <th key={label} scope="col" className="px-4 py-3">{label}</th>)}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 text-slate-300">
                {pitches.map(pitch => (
                  <tr key={pitch.pitch_name} className="hover:bg-slate-800/50">
                    <th scope="row" className="px-4 py-4 font-semibold"
                      style={{ color: pitchColors[pitch.pitch_name] ?? "#94A3B8" }}>
                      {pitch.pitch_name}
                    </th>
                    {cells(pitch)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-xs text-slate-400">{description}</p>
        </section>
      ))}
      <details className="mt-3 text-sm leading-6 text-slate-400">
        <summary className="cursor-pointer text-sky-300">구종별 기록 계산 기준</summary>
        <p>헛스윙률은 번트 헛스윙과 번트 파울을 제외한 스윙 중 헛스윙 비율입니다.</p>
        <p>스트라이크율은 파울과 인플레이 타구를 포함합니다. 피안타율과 피홈런은 타석 마지막 공에 기록합니다.</p>
        <p>수평은 원자료의 X축 부호를 따릅니다. 수직 양수는 중력만 작용할 때보다 덜 떨어졌다는 뜻입니다.</p>
        <p>계산할 수 없는 값은 –로 표시합니다.</p>
      </details>
    </>
  )
}

function PitcherDetail({ pitcher }: PitcherDetailProps) {

  // 구종 데이터
  const [pitches, setPitches] = useState<PitchType[]>([])

  // 로딩 및 오류 상태
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")


  // 선수별 구종 데이터 조회
  useEffect(() => {

    const controller = new AbortController()

    async function loadPitches() {

      try {

        const data = await getPitcherPitches(
          pitcher.player_id,
          pitcher.season,
          pitcher.team_id,
          controller.signal
        )

        if (!controller.signal.aborted) {
          setPitches(data)
        }

      } catch {

        if (!controller.signal.aborted) {
          setError("구종 정보를 불러오지 못했습니다.")
        }

      } finally {

        if (!controller.signal.aborted) {
          setLoading(false)
        }

      }
    }

    loadPitches()

    return () => controller.abort()

  }, [pitcher.player_id, pitcher.season, pitcher.team_id])


  // 전체 투구 수 계산
  const totalPitches = pitches.reduce(
    (sum, pitch) => sum + pitch.pitch_count,
    0
  )


  const lines = pitcher.season_stats ?? []
  const transferred = lines.length > 2
  const club = lines.find(line => line.team_id === pitcher.team_id)
  const visibleLines = transferred ? lines : lines.slice(0, 1)

  // 기본 성적 카드 데이터
  const basicStats = [
    { label: "등판 경기", value: pitcher.games },
    { label: "투구 이닝", value: pitcher.ip },
    { label: "선발 등판", value: pitcher.games_started },
    { label: "구원 등판", value: pitcher.games_relieved },
    {
      label: "총 투구 수",
      value: loading || error ? "-" : totalPitches.toLocaleString()
    },
  ]


  return (
    <div className="bg-[#0B1120] p-6 text-left">



      {/* 기본 성적 */}
      <h3 className="mb-4 text-lg font-semibold text-white">
        정규시즌 기본 성적
      </h3>

      {visibleLines.length > 0 ? (
        <div className="mb-6 space-y-3">
          <div className="overflow-x-auto rounded-xl border border-slate-700">
          <table className="w-full whitespace-nowrap text-center text-sm tabular-nums">
            <caption className="sr-only">{pitcher.player_name} 시즌 및 소속 구단별 투수 성적</caption>
            <thead className="bg-slate-800 text-slate-300">
              <tr>
                {["구분", "등판", "이닝", "승", "패", "세이브", "홀드", "자책점", "ERA"].map(label => (
                  <th key={label} scope="col" className="px-3 py-3">{label}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700">
              {visibleLines.map(line => (
                <tr key={line.team_id ?? "total"}
                  className={line.team_id === null
                    ? "bg-blue-500/10 font-semibold text-white"
                    : "text-slate-300"}>
                  <th scope="row" className="px-3 py-4">
                    {transferred ? line.team_name : pitcher.team_name}
                  </th>
                  <td>{line.games}</td>
                  <td>{Math.floor(line.outs / 3)}.{line.outs % 3}</td>
                  <td>{line.wins}</td>
                  <td>{line.losses}</td>
                  <td>{line.saves}</td>
                  <td>{line.holds}</td>
                  <td>{line.earned_runs}</td>
                  <td className="px-3 font-bold text-sky-300">{line.era?.toFixed(2) ?? "–"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-700">
            <table className="w-full whitespace-nowrap text-center text-sm tabular-nums">
              <caption className="sr-only">{pitcher.player_name} 탈삼진과 출루 허용 및 실점</caption>
              <thead className="bg-slate-800 text-slate-300">
                <tr>
                  {["구분", "탈삼진", "볼넷", "피안타", "피홈런", "사구", "실점"].map(label => (
                    <th key={label} scope="col" className="px-3 py-3">{label}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {visibleLines.map(line => (
                  <tr key={line.team_id ?? "total"}
                    className={line.team_id === null
                      ? "bg-blue-500/10 font-semibold text-white"
                      : "text-slate-300"}>
                    <th scope="row" className="px-3 py-4">
                      {transferred ? line.team_name : pitcher.team_name}
                    </th>
                    <td>{line.strikeouts ?? "–"}</td>
                    <td>{line.walks ?? "–"}</td>
                    <td>{line.hits_allowed ?? "–"}</td>
                    <td>{line.home_runs_allowed ?? "–"}</td>
                    <td>{line.hit_by_pitch ?? "–"}</td>
                    <td>{line.runs_allowed ?? "–"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <p className="mb-5 text-slate-400">공식 시즌 기록이 없습니다.</p>
      )}

      {visibleLines.length > 0 && (
        <AdvancedStats lines={visibleLines} teamName={pitcher.team_name} />
      )}

      <h3 className="mb-4 text-lg font-semibold text-white">
        {pitcher.team_name} · 투구 데이터 기준
      </h3>
      {club && (club.games !== pitcher.games || club.outs !== pitcher.outs) && (
        <p className="mb-4 text-sm text-amber-300">
          투구 데이터에서 집계한 등판 수 또는 이닝이 위 공식 기록과 다릅니다.
        </p>
      )}
      <div className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-5">

        {basicStats.map((stat) => (

          <div
            key={stat.label}
            className="rounded-xl border border-slate-700 bg-slate-800/60 p-5"
          >

            <p className="text-sm text-slate-400">
              {stat.label}
            </p>

            <p className="mt-2 text-2xl font-bold text-white">
              {stat.value}
            </p>

          </div>

        ))}

      </div>


      {/* 로딩 및 오류 표시 */}
      {loading && (
        <p className="text-slate-400">
          구종 데이터를 불러오는 중입니다.
        </p>
      )}

      {error && (
        <p className="text-red-400">
          {error}
        </p>
      )}

      {!loading && !error && pitches.length === 0 && (
        <p className="text-slate-400">
          구종 데이터가 없습니다.
        </p>
      )}


      {!loading && !error && pitches.length > 0 && (

        <>
          {/* 구종별 구사율 */}
          <h3 className="mb-4 text-lg font-semibold text-white">
            구종별 구사율
          </h3>

          <div className="mb-8 space-y-4 rounded-xl border border-slate-700 bg-slate-800/40 p-6">

            {pitches.map((pitch) => (

              <div
                key={pitch.pitch_name}
                className="flex items-center gap-4"
              >

                <div className="flex w-24 shrink-0 items-center gap-2">

                  <div
                    className="h-3 w-3 rounded-full"
                    style={{
                      backgroundColor:
                        pitchColors[pitch.pitch_name] ?? "#64748B"
                    }}
                  />

                  <span className="text-sm text-slate-200">
                    {pitch.pitch_name}
                  </span>

                </div>


                {/* 구사율 막대 */}
                <div className="h-3 flex-1 overflow-hidden rounded-full bg-slate-700">

                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${pitch.usage_rate}%`,
                      backgroundColor:
                        pitchColors[pitch.pitch_name] ?? "#64748B"
                    }}
                  />

                </div>


                {/* 구사율 수치 */}
                <span className="w-20 text-right font-semibold text-white">
                  {pitch.usage_rate.toFixed(2)}%
                </span>

              </div>

            ))}

          </div>


          {/* 구종별 상세 기록 */}
          <div className="mb-4 flex items-center justify-between">

            <h3 className="text-lg font-semibold text-white">
              구종별 상세 기록
            </h3>

            <span className="text-xs text-slate-400">
              구속 단위 km/h
            </span>

          </div>


          <div className="overflow-x-auto rounded-xl border border-slate-700">

            <table className="w-full text-center text-sm">

              <thead className="bg-slate-800 text-slate-300">

                <tr>
                  <th className="px-4 py-3">구종</th>
                  <th className="px-4 py-3">투구 수</th>
                  <th className="px-4 py-3">구사율</th>
                  <th className="px-4 py-3">평균 구속</th>
                  <th className="px-4 py-3">최고 구속</th>
                  <th className="px-4 py-3">최저 구속</th>
                </tr>

              </thead>


              <tbody className="divide-y divide-slate-800 text-slate-300">

                {pitches.map((pitch) => (

                  <tr key={pitch.pitch_name}>

                    <td
                      className="px-4 py-4 font-semibold"
                      style={{
                        color: pitchColors[pitch.pitch_name] ?? "#94A3B8"
                      }}
                    >
                      {pitch.pitch_name}
                    </td>

                    <td className="px-4 py-4">
                      {pitch.pitch_count.toLocaleString()}
                    </td>

                    <td className="px-4 py-4">
                      {pitch.usage_rate.toFixed(2)}%
                    </td>

                    <td className="px-4 py-4">
                      {formatSpeed(pitch.avg_speed)}
                    </td>

                    <td className="px-4 py-4 text-red-400">
                      {formatSpeed(pitch.max_speed)}
                    </td>

                    <td className="px-4 py-4 text-blue-400">
                      {formatSpeed(pitch.min_speed)}
                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

          <PitchMetricsTables pitches={pitches} />
        </>

      )}

    </div>
  )
}

export default PitcherDetail
