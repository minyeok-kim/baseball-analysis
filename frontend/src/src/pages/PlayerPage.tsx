import { useEffect, useState, type ReactNode } from "react"
import { ArrowLeft, ExternalLink } from "lucide-react"
import { playerData } from "../api/pitcher"
import type { Pitcher } from "../types/pitcher"
import PitcherDetail from "../components/pitcher/PitcherDetail"
import { go, listRoute, useRoute } from "../navigation"
import "./player.css"

type Season = {
  year: number; team: string; games: number; wins: number; losses: number; holds: number
  saves: number; outs: number; hits: number; hr: number; bb: number; k: number; er: number
}
type Profile = { fields: Record<string, string>; years: Season[]; url: string | null }
type Line = {
  n: number; strike: number; ab: number; hit: number; k: number; hr: number; bb: number; hbp: number
}
type Game = Line & {
  game: string; date: string; inning: number | null; venue: string; opponent: string; role: string; outs: number
}
type Analysis = {
  splits: (Line & { label: string; games: number; outs: number })[]
  situations: (Line & { label: string })[]
  counts: (Line & { label: string; outcomes: Record<string, number> })[]
  log: Game[]; league_rate: number; rank: number | null; population: number
}

const tabs = { profile: "상세 프로필", career: "통산 기록", season: "시즌 상세",
  split: "스플릿", strike: "스트라이크", count: "카운트 운영", log: "등판 로그" }
const ip = (outs: number) => Math.floor(outs / 3) + "." + outs % 3
const era = (r: Season) => r.outs ? (27 * r.er / r.outs).toFixed(2) : "–"
const pct = (n: number, total: number) => total ? (100 * n / total).toFixed(1) + "%" : "–"
const rate = (r: Line) => pct(r.strike, r.n)
const avg = (r: Line) => r.ab ? (r.hit / r.ab).toFixed(3) : "–"

function Table({ title, heads, rows }: { title: string; heads: string[]; rows: ReactNode[][] }) {
  return <section className="stat-panel">
    <h2>{title}</h2>
    <div className="overflow-x-auto">
      <table aria-label={title}>
        <thead><tr>{heads.map(h => <th key={h}>{h}</th>)}</tr></thead>
        <tbody>{rows.map((row, i) => <tr key={i}>
          {row.map((cell, j) => <td key={j}>{cell}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
  </section>
}

function localYears(players: Pitcher[]): Season[] {
  return [...new Set(players.map(p => p.season))].flatMap(year => {
    const clubs = players.filter(p => p.season === year)
    const r = clubs[0].season_stats.find(x => x.team_id === null)
    if (!r) return []
    return [{ year, team: clubs.map(p => p.team_name).join("·"), games: r.games, wins: r.wins,
      losses: r.losses, holds: r.holds, saves: r.saves, outs: r.outs, hits: r.hits_allowed ?? 0,
      hr: r.home_runs_allowed ?? 0, bb: r.walks ?? 0, k: r.strikeouts ?? 0, er: r.earned_runs }]
  })
}

function Career({ years, official }: { years: Season[]; official: boolean }) {
  if (!years.length) return <p>기록이 없습니다.</p>
  const sum = (key: Exclude<keyof Season, "team">) => years.reduce((v, r) => v + r[key], 0)
  const total = { ...years[0], outs: sum("outs"), er: sum("er") }
  return <Table title={official ? "KBO 정규시즌 통산" : "보유 시즌 합계 · 2023–2026"}
    heads={["연도","구단","등판","이닝","승","패","세이브","홀드","탈삼진","볼넷","피안타","피홈런","자책","ERA"]}
    rows={[
      ["합계", years.length + "시즌", sum("games"), ip(total.outs), sum("wins"),sum("losses"),
        sum("saves"),sum("holds"),sum("k"),sum("bb"),sum("hits"),sum("hr"),total.er,era(total)],
      ...[...years].sort((a,b) => b.year-a.year).map(r =>
        [r.year,r.team,r.games,ip(r.outs),r.wins,r.losses,r.saves,r.holds,r.k,r.bb,r.hits,r.hr,r.er,era(r)])
    ]} />
}

function Bio({ profile, years, players }: { profile?: Profile; years: Season[]; players: Pitcher[] }) {
  const f = profile?.fields ?? {}
  const cards = [
    ["기본 정보", ["생년월일", f.Birthday], ["포지션 · 투타", f.Position], ["신장 · 체중", f.HeightWeight], ["현재 등번호", f.BackNo]],
    ["입단과 경력", ["입단", f.JoinInfo], ["지명", f.Draft], ["경력", f.Career]],
    ["기록 요약", ["기록 보유 기간", years.length ? Math.min(...years.map(y=>y.year)) + " – " + Math.max(...years.map(y=>y.year)) : "–"],
      ["등판 시즌", years.length + "시즌"], ["소속 구단", [...new Set(years.map(r=>r.team))].join(" · ")]],
  ] as const
  return <>
    {!profile && <p>기본 정보와 통산 기록을 조회하고 있어요.</p>}
    <div className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3">
      {cards.map(([title,...items]) => <section key={title} className="stat-panel">
        <h2>{title}</h2>
        <dl>{items.map(([label,value]) => <div key={label}><dt>{label}</dt><dd>{value || "–"}</dd></div>)}</dl>
      </section>)}
    </div>
    <Table title="시즌별 소속과 보직" heads={["시즌","구단","보직","등판","선발","구원","이닝"]}
      rows={players.map(p=>[p.season,p.team_name,p.role.replace(" 후보",""),p.games,p.games_started,p.games_relieved,p.ip])} />
  </>
}

function GameLog({ log }: { log: Game[] }) {
  return <>
    <Table title="경기별 성적" heads={["날짜","상대","구분","보직","등판 회","이닝","투구","스트라이크","볼","스트라이크율","탈삼진","볼넷","사구","피안타","피홈런","피안타율"]}
      rows={[...log].reverse().map(g=>[g.date,g.opponent,g.venue,g.role,g.inning ?? "–",ip(g.outs),g.n,g.strike,
        g.n-g.strike,rate(g),g.k,g.bb,g.hbp,g.hit,g.hr,avg(g)])} />
    <p>타석 결과는 마지막 투구 기준입니다. 투수 교체 중 나온 볼넷은 공식 기록의 귀속과 다를 수 있습니다.</p>
  </>
}

function Splits({ data }: { data: Analysis }) {
  const heads = ["투구","타수","피안타","피홈런","탈삼진","볼넷","사구","피안타율","스트라이크율"]
  const values = (r: Line) => [r.n,r.ab,r.hit,r.hr,r.k,r.bb,r.hbp,avg(r),rate(r)]
  return <>
    <Table title="타석 방향과 주자 상황" heads={["상황",...heads]}
      rows={data.situations.slice(0,7).map(r=>[r.label,...values(r)])} />
    <Table title="홈·원정과 등판 보직" heads={["구분","등판","이닝",...heads]}
      rows={data.splits.map(r=>[r.label,r.games,ip(r.outs),...values(r)])} />
    <p>마무리 상황은 9회 이후 1~3점 앞선 상태에서 구원 등판한 경기입니다. 나머지 구원 등판은 불펜으로 분류합니다.
      득점권은 주자 있음에 포함되며 타석 결과는 마지막 공 기준입니다.</p>
  </>
}

function Strikes({ data }: { data: Analysis }) {
  const r = data.situations[0]
  const league = data.league_rate * 100
  const [hovered, setHovered] = useState<Game>()
  const game = hovered ?? data.log.at(-1)
  return <>
    <section className="stat-panel">
      <h2>스트라이크 {rate(r)} · 볼 {pct(r.n-r.strike,r.n)}</h2>
      <div className="px-5 pb-5">
        <div className="relative h-4 rounded bg-amber-400">
          <div className="h-full rounded-l bg-sky-400" style={{width:rate(r)}}/>
          <span className="absolute -top-1 h-6 w-0.5 bg-white" style={{left:league+"%"}}/>
        </div>
        <p className="mt-4">리그 평균 {league.toFixed(1)}% (흰 선) · {r.n ? (r.strike*100/r.n-league).toFixed(1)+"%p" : "–"} ·
          투구 기록이 있는 {data.population}명 중 {data.rank ?? "–"}위</p>
        <p>파울과 인플레이 포함 · 최소 투구 수 제한 없음 · 이적 선수의 비교 대상은 시즌 전체 기록 기준</p>
      </div>
    </section>
    <section className="stat-panel">
      <h2>등판별 스트라이크율 <small>시간순 · 0–100%</small></h2>
      {game && <div className="px-5 pb-4 text-sm text-slate-300">
        {game.date} · {game.opponent}전 ({game.venue}) · {game.n}구 중 스트라이크 {game.strike}구
        <strong className="ml-2 text-sky-300">{rate(game)}</strong>
      </div>}
      <div className="overflow-x-auto px-5 pb-4">
        <div className="relative flex h-44 items-end gap-1 border-b border-slate-600" style={{minWidth:data.log.length*20}}>
          {data.log.map(g=><button className="flex h-full flex-1 items-end" key={g.game}
            onFocus={()=>setHovered(g)} onMouseEnter={()=>setHovered(g)} onClick={()=>setHovered(g)}
            aria-label={g.date+" "+g.opponent+" "+rate(g)}>
            <span className={`w-full rounded-t ${game===g?"bg-cyan-200":"bg-sky-400"}`} style={{height:g.n ? rate(g) : 0}}/>
          </button>)}
          <div className="pointer-events-none absolute inset-x-0 border-t border-dashed border-white/80" style={{bottom:league+"%"}}/>
        </div>
        <div className="mt-2 flex justify-between text-xs text-slate-400"><span>{data.log[0]?.date}</span><span>점선 · 리그 평균</span><span>{data.log.at(-1)?.date}</span></div>
      </div>
    </section>
    <Table title="상황별 스트라이크와 볼" heads={["상황","투구","스트라이크","스트라이크율","볼","볼 비율"]}
      rows={data.situations.map(s=>[s.label,s.n,s.strike,rate(s),s.n-s.strike,pct(s.n-s.strike,s.n)])}/>
    <GameLog log={data.log} />
  </>
}

const events: Record<string,string> = {
  single:"1루타",double:"2루타",triple:"3루타",home_run:"홈런",strikeout:"삼진",walk:"볼넷",
  hit_by_pitch:"사구",field_out:"필드 아웃",field_error:"실책",fielders_choice:"야수 선택",
  double_play:"병살",triple_play:"삼중살",sac_bunt:"희생번트",sac_fly:"희생플라이",
  catcher_interference:"타격 방해",other:"타석 미완료",
}

function Counts({ data }: { data: Analysis }) {
  const count = useRoute().get("count") || "0-0"
  const selected = data.counts.find(c => c.label === count) ?? data.counts[0]
  if (!selected) return <p>투구 기록이 없습니다.</p>
  function point(key: string) {
    const [balls, strikes] = key.split("-").map(Number)
    return { x: 290 + (strikes - balls) * 78, y: 45 + (balls + strikes) * 80 }
  }
  const high = Math.max(...data.counts.map(c=>c.n))
  return <div className="grid gap-4 xl:grid-cols-2">
    <section className="stat-panel">
      <h2>볼카운트 흐름 <small>볼–스트라이크</small></h2>
      <div className="relative mx-auto mb-4 aspect-[27/25] w-full max-w-[540px]">
        <svg aria-hidden="true" className="absolute inset-0 h-full w-full" viewBox="0 0 540 500">
          {data.counts.flatMap(c=>Object.entries(c.outcomes).map(([to,n])=>{
            if (to===c.label || !/^\d-\d$/.test(to)) return null
            const start = point(c.label)
            const end = point(to)
            return <line key={c.label+to} x1={start.x} y1={start.y} x2={end.x} y2={end.y}
              stroke={c===selected?"#5eead4":"#334962"} strokeWidth={2+10*Math.sqrt(n/high)}/>
          }))}
        </svg>
        {Array.from({length:12}, (_,i) => {
          const key = Math.floor(i/3)+"-"+i%3
          const c = data.counts.find(r=>r.label===key)
          const next = selected.outcomes[key]
          const pos = point(key)
          return <button key={key} disabled={!c} onClick={()=> go({count:key})}
            style={{left:pos.x/540*100+"%",top:pos.y/500*100+"%"}}
            aria-pressed={key===selected.label}
            className={`absolute w-[19%] -translate-x-1/2 -translate-y-1/2 rounded-xl border py-1 text-xs disabled:opacity-40 ${key===selected.label ? "border-sky-400 bg-sky-900" : next ? "border-teal-400 bg-teal-950" : "border-slate-600 bg-slate-800"}`}>
            <b>{key}</b><br/>{c?.n ?? 0}구
            {next && <span className="block text-teal-300">{pct(next,selected.n)}</span>}
          </button>
        })}
      </div>
      <p className="px-5 pb-4">카운트를 누르면 그 상태에서 던진 모든 구종의 다음 결과가 나옵니다. 2스트라이크 이후 파울은 같은 카운트에 포함합니다.</p>
    </section>
    <section className="stat-panel">
      <h2>{selected.label}에서 던진 {selected.n}구의 결과</h2>
      <div className="space-y-3 px-5 pb-5">
        {Object.entries(selected.outcomes).sort((a,b)=>b[1]-a[1]).map(([key,n])=>
          <div key={key} className="grid grid-cols-[6rem_1fr_6rem] items-center gap-2 text-sm">
            <span>{events[key] ?? (key===selected.label ? "카운트 유지" : "→ "+key)}</span>
            <div className="h-2 rounded bg-slate-800"><div className={events[key] ? "h-full rounded bg-sky-400" : "h-full rounded bg-teal-400"} style={{width:pct(n,selected.n)}}/></div>
            <span className="text-right">{n} · {pct(n,selected.n)}</span>
          </div>)}
      </div>
    </section>
  </div>
}

function Breakdown({ pitcher, tab }: { pitcher: Pitcher; tab: string }) {
  const [data,setData] = useState<Analysis>()
  const [error,setError] = useState(false)
  useEffect(()=>{
    const c = new AbortController()
    playerData<Analysis>(pitcher.player_id,`analysis?season=${pitcher.season}&team_id=${pitcher.team_id}`,c.signal)
      .then(setData).catch(()=>{ if (!c.signal.aborted) setError(true) })
    return ()=>c.abort()
  },[pitcher])
  if (error) return <p>경기 기록을 불러오지 못했습니다. 시즌별 투구 파일을 확인해 주세요.</p>
  if (!data) return <p>경기별 투구를 집계하고 있어요…</p>
  if (tab==="strike") return <Strikes data={data}/>
  if (tab==="count") return <Counts data={data}/>
  if (tab==="log") return <GameLog log={data.log}/>
  return <Splits data={data}/>
}

export default function PlayerPage({player,year}: {player:number;year:number}) {
  const route = useRoute()
  const tab = route.get("tab") || "profile"
  const [players,setPlayers] = useState<Pitcher[]>()
  const [profile,setProfile] = useState<Profile>()
  const [error,setError] = useState(false)
  useEffect(()=>{
    const c = new AbortController()
    playerData<Pitcher[]>(player,"seasons",c.signal).then(setPlayers)
      .catch(()=>{if(!c.signal.aborted) setError(true)})
    playerData<Profile>(player,"profile",c.signal).then(setProfile)
      .catch(()=>{if(!c.signal.aborted) setProfile({fields:{},years:[],url:null})})
    return ()=>c.abort()
  },[player])

  const back = <button className="flex items-center gap-2 text-sm text-slate-300 hover:text-sky-300" onClick={()=>go(listRoute)}><ArrowLeft size={16}/>투수 명단</button>
  if (!players?.length) return <div className="space-y-4 text-slate-300">{back}<p>{error ? "선수 조회에 실패했습니다." : players ? "선수 기록이 없습니다." : "선수 조회 중…"}</p></div>
  const clubs = players.filter(p=>p.season===year)
  const p = clubs.find(p=>p.team_id===route.get("club")) ?? clubs.find(p=>p.team_id===route.get("team")) ?? clubs[0]
  const available = [...new Set(players.map(r=>r.season))]
  const years = profile?.years.length ? profile.years : localYears(players)
  const line = p?.season_stats.find(r=>r.team_id===p.team_id)
  const f = profile?.fields
  return <article className="player-view space-y-5 text-slate-200">
    {back}
    <header className="player-banner">
      <div>
        <div className="mb-2 text-sm font-medium text-cyan-200">{year} 정규시즌 · {p ? p.team_name+" / "+p.role.replace(" 후보","") : "등판 기록 없음"}</div>
        <h1 className="text-3xl font-bold text-white">{(p ?? players[0]).player_name}</h1>
        <div className="mt-2 text-sm text-slate-300">{[f?.Position,f?.Birthday].filter(Boolean).join(" · ")}</div>
      </div>
      {p && <div className="grid grid-cols-4 gap-5 text-center">
        {[["등판",p.games],["이닝",p.ip],["탈삼진",line?.strikeouts ?? "–"],["ERA",line?.era?.toFixed(2) ?? "–"]].map(([label,value])=>
          <div key={label}><div className="text-xs text-slate-300">{label}</div><strong className="text-xl">{value}</strong></div>)}
      </div>}
    </header>
    <nav aria-label="투수 상세 메뉴" className="flex overflow-x-auto rounded-xl bg-[#0b1120]">
      {Object.entries(tabs).map(([id,title])=><button key={id} aria-current={tab===id?"page":undefined}
        className={`flex-1 whitespace-nowrap border-b-2 px-4 py-4 text-sm font-semibold ${tab===id?"border-sky-400 text-sky-300":"border-transparent text-slate-400 hover:text-white"}`}
        onClick={()=>go({tab:id,count:null})}>{title}</button>)}
    </nav>
    {tab==="profile" || tab==="career" ? <>
      {profile && !profile.years.length && <p>공식 프로필을 불러오지 못해 2023–2026년 보유 기록만 표시합니다.</p>}
      {tab==="profile" ? <Bio profile={profile} years={years} players={players}/> : <Career years={years} official={!!profile?.years.length}/>}
      {profile?.url && <a href={profile.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-2 text-sm text-sky-300">KBO 선수 기록 <ExternalLink size={14}/></a>}
    </> : <>
      <div className="flex flex-wrap items-center gap-3 text-sm">
        <label>분석 시즌 <select className="ml-1 rounded-md bg-slate-800 p-2" value={year} onChange={e=>go({year:e.target.value})}>
          {!p && <option value={year}>{year} · 등판 없음</option>}
          {available.map(y=><option key={y}>{y}</option>)}
        </select></label>
        {clubs.map(c=><button key={c.team_id} onClick={()=>go({club:c.team_id})}
          className={p===c ? "rounded-md bg-sky-500/20 px-3 py-2 text-sky-300" : "text-slate-400"}>{c.team_name}</button>)}
      </div>
      {!p ? <p>이 시즌의 등판 기록이 없습니다. 다른 시즌을 선택해 주세요.</p> :
        tab==="season" ? <PitcherDetail key={year+p.team_id} pitcher={p}/> :
        <Breakdown key={year+p.team_id} pitcher={p} tab={tab}/>}
    </>}
  </article>
}
