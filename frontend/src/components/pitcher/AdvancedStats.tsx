import type { SeasonLine } from "../../types/pitcher"

const groups = [
  {
    title: "출루 허용과 탈삼진",
    digits: 2,
    columns: [
      ["whip", "WHIP", "이닝당 피안타와 볼넷의 합"],
      ["k_per_9", "K/9", "9이닝당 탈삼진"],
      ["bb_per_9", "BB/9", "9이닝당 볼넷"],
      ["hr_per_9", "HR/9", "9이닝당 피홈런"],
      ["k_bb", "K/BB", "볼넷 1개당 탈삼진"],
      ["fip", "FIP", "피홈런·볼넷·사구·탈삼진으로 추정한 평균자책점"],
    ],
  },
  {
    title: "상대 타격 성적",
    digits: 3,
    columns: [
      ["avg_against", "피안타율", "상대 타수 중 안타 비율"],
      ["obp_against", "피출루율", "상대 타자가 안타·볼넷·사구로 출루한 비율"],
      ["slg_against", "피장타율", "상대 타수당 허용한 루타 수"],
      ["ops_against", "피OPS", "반올림 전 피출루율과 피장타율의 합"],
      ["babip", "BABIP", "홈런을 제외한 인플레이 타구가 안타가 된 비율"],
    ],
  },
] as const

export default function AdvancedStats({ lines, teamName }: { lines: SeasonLine[], teamName: string }) {
  return (
    <section className="mb-6 space-y-3">
      <h3 className="text-lg font-semibold text-white">정규시즌 심화 성적</h3>
      {groups.map(group => (
        <div key={group.title} className="overflow-x-auto rounded-xl border border-slate-700">
          <table className="w-full whitespace-nowrap text-center text-sm tabular-nums">
            <caption className="sr-only">{group.title}</caption>
            <thead className="bg-slate-800 text-slate-300">
              <tr>
                <th scope="col" className="px-3 py-3">구분</th>
                {group.columns.map(([key, label, info]) => (
                  <th key={key} scope="col" className="px-3 py-3" title={info}>{label}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-700">
              {lines.map(line => (
                <tr key={line.team_id ?? "total"} className={line.team_id === null
                  ? "bg-blue-500/10 font-semibold text-white" : "text-slate-300"}>
                  <th scope="row" className="px-3 py-4">{lines.length > 1 ? line.team_name : teamName}</th>
                  {group.columns.map(([key]) => (
                    <td key={key} className="px-3">{line[key]?.toFixed(group.digits) ?? "–"}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
      <details className="text-sm text-slate-400">
        <summary className="cursor-pointer text-sky-300">지표 설명과 계산 기준</summary>
        <dl className="my-3 grid gap-2 lg:grid-cols-2">
          {groups.flatMap(group => group.columns.map(([key, label, info]) => (
            <div key={key} className="flex gap-2">
              <dt className="w-16 shrink-0 font-medium text-slate-200">{label}</dt>
              <dd>{info}</dd>
            </div>
          )))}
        </dl>
        <p>공식 기록에 투구 데이터로 집계한 상대 타수·2루타·3루타·희생플라이를 반영했어요.
          FIP는 해당 시즌 KBO 리그 평균자책점에 맞춰 보정해요. 계산할 수 없는 값은 –로 표시해요.</p>
      </details>
    </section>
  )
}
