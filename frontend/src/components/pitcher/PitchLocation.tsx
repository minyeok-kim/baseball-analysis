import { useEffect, useState } from "react"

import { playerData } from "../../api/pitcher"
import type { Pitcher } from "../../types/pitcher"


// 투구 위치 데이터 타입
type Location = {
  x: number
  z: number
  pitch_name: string
  stand: string
  speed: number | null
}

type LocationResponse = {
  total: number
  valid: number
  locations: Location[]
}


// 구종별 색상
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


// 타석 방향 필터
const stands = [
  { value: "ALL", label: "전체" },
  { value: "L", label: "좌타자" },
  { value: "R", label: "우타자" },
]


function PitchLocation({ pitcher }: { pitcher: Pitcher }) {

  const [data, setData] = useState<LocationResponse | null>(null)

  const [stand, setStand] = useState("ALL")

  const [pitchType, setPitchType] = useState("전체")

  const [error, setError] = useState(false)


  // 투구 위치 데이터 조회
  useEffect(() => {

    const controller = new AbortController()

    playerData<LocationResponse>(
      pitcher.player_id,
      `locations?season=${pitcher.season}&team_id=${pitcher.team_id}`,
      controller.signal
    )
      .then(setData)
      .catch(() => {
        if (!controller.signal.aborted) {
          setError(true)
        }
      })

    return () => controller.abort()

  }, [pitcher])


  if (error) {
    return (
      <p className="text-red-400">
        투구 위치 조회에 실패했습니다.
      </p>
    )
  }

  if (!data) {
    return (
      <p className="text-slate-400">
        투구 위치를 불러오는 중입니다.
      </p>
    )
  }


  // 구종 목록 생성
  const pitchNames = [
    ...new Set(data.locations.map(p => p.pitch_name))
  ]


  // 타석 방향 필터링
  const byStand = data.locations.filter(
    p => stand === "ALL" || p.stand === stand
  )


  // 구종 필터링
  const filtered = byStand.filter(
    p => pitchType === "전체" || p.pitch_name === pitchType
  )


  // 스트라이크존 좌표 설정
  const centerX = 250
  const centerY = 250

  // 홈플레이트 폭 17인치 기준
  const zoneWidth = 120
  const zoneHeight = 160

  const left = centerX - zoneWidth / 2
  const top = centerY - zoneHeight / 2

  // 원본 피트 단위를 화면 좌표로 변환
  const getX = (x: number) =>
    centerX + x * (zoneWidth / (17 / 12))

  const getY = (z: number) =>
    centerY + (0.5 - z) * zoneHeight


  // 화면 밖의 투구도 포함하도록 범위 설정
  const radius = filtered.reduce(
    (max, p) => Math.max(
      max,
      Math.abs(getX(p.x) - centerX) + 10,
      Math.abs(getY(p.z) - centerY) + 10
    ),
    250
  )


  return (
    <div className="rounded-xl border border-slate-700 bg-[#0B1426] p-6">

      {/* 제목 */}
      <h2 className="mb-6 text-xl font-bold text-white">
        투구 위치 분석
      </h2>


      {/* 타석 방향 선택 */}
      <div className="mb-5 flex flex-wrap gap-2">

        {stands.map(item => (

          <button
            key={item.value}
            onClick={() => setStand(item.value)}
            className={`rounded-lg px-5 py-2 text-sm ${
              stand === item.value
                ? "bg-blue-600 text-white"
                : "bg-slate-800 text-slate-400 hover:bg-slate-700"
            }`}
          >
            {item.label}
          </button>

        ))}

      </div>


      {/* 구종 선택 */}
      <div className="mb-6 flex flex-wrap gap-2">

        {["전체", ...pitchNames].map(name => (

          <button
            key={name}
            onClick={() => setPitchType(name)}
            className={`flex items-center gap-2 rounded-lg border px-4 py-2 text-sm ${
              pitchType === name
                ? "border-sky-400 bg-sky-500/15 text-white"
                : "border-slate-700 text-slate-400 hover:bg-slate-800"
            }`}
          >

            {name !== "전체" && (
              <span
                className="h-3 w-3 rounded-full"
                style={{
                  backgroundColor: pitchColors[name] ?? "#94A3B8"
                }}
              />
            )}

            {name}

          </button>

        ))}

      </div>


      {/* 투구 수 */}
      <div className="mb-4 flex flex-wrap justify-between gap-2">

        <p className="text-sm text-slate-400">
          선택 투구 수
          <span className="ml-2 font-bold text-sky-300">
            {filtered.length.toLocaleString()}구
          </span>
        </p>

        <p className="text-sm text-slate-400">
          위치 데이터 보유 {data.valid.toLocaleString()} /
          {" "}{data.total.toLocaleString()}구
        </p>

      </div>


      {/* 투구 위치 산점도 */}
      <div className="flex justify-center rounded-xl bg-[#070E1B]">

        <svg
          viewBox={`${centerX - radius} ${centerY - radius} ${radius * 2} ${radius * 2}`}
          className="w-full max-w-[600px]"
          role="img"
          aria-label="구종별 투구 위치 산점도"
        >

          {/* 스트라이크존 배경 */}
          <rect
            x={left}
            y={top}
            width={zoneWidth}
            height={zoneHeight}
            fill="#1E293B"
            fillOpacity={0.5}
          />


          {/* 투구 위치 */}
          {filtered.map((pitch, index) => (

            <circle
              key={index}
              cx={getX(pitch.x)}
              cy={getY(pitch.z)}
              r={3}
              fill={pitchColors[pitch.pitch_name] ?? "#94A3B8"}
              fillOpacity={0.6}
              className="cursor-pointer hover:fill-opacity-100"
            >

              <title>
                {pitch.pitch_name}
                {" / "}
                {pitch.speed ? `${pitch.speed}km/h` : "구속 미측정"}
              </title>

            </circle>

          ))}


          {/* 스트라이크존 외곽선 */}
          <rect
            x={left}
            y={top}
            width={zoneWidth}
            height={zoneHeight}
            fill="none"
            stroke="#F8FAFC"
            strokeWidth={1.5}
            pointerEvents="none"
          />


          {/* 스트라이크존 9분할 */}
          {[1, 2].map(i => (

            <g key={i} pointerEvents="none">

              <line
                x1={left + zoneWidth * i / 3}
                y1={top}
                x2={left + zoneWidth * i / 3}
                y2={top + zoneHeight}
                stroke="#CBD5E1"
                strokeDasharray="4 4"
                strokeOpacity={0.7}
              />

              <line
                x1={left}
                y1={top + zoneHeight * i / 3}
                x2={left + zoneWidth}
                y2={top + zoneHeight * i / 3}
                stroke="#CBD5E1"
                strokeDasharray="4 4"
                strokeOpacity={0.7}
              />

            </g>

          ))}


          {/* 홈플레이트 모양 */}
          <polygon
            points="190,380 310,380 310,405 250,430 190,405"
            fill="#334155"
            fillOpacity={0.3}
            stroke="#64748B"
            strokeWidth={1.5}
            pointerEvents="none"
          />

        </svg>

      </div>


      {filtered.length === 0 && (
        <p className="mt-4 text-center text-slate-400">
          해당 조건의 투구 기록이 없습니다.
        </p>
      )}


      {/* 안내 문구 */}
      <p className="mt-4 text-xs leading-6 text-slate-400">
        타자별 스트라이크존 높이를 표준화한 투구 위치입니다.
        위치 정보가 없는 투구는 제외됩니다.
        원본 데이터의 좌우 좌표 방향을 유지합니다.
      </p>

    </div>
  )
}

export default PitchLocation