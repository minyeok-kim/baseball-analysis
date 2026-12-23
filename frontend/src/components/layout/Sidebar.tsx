import {
  LayoutDashboard,
  Users,
  Target,
  Crosshair,
  GitCompare,
  CalendarDays,
  Swords,
  FileChartColumn,
  Settings,
  ChartNoAxesCombined,
} from "lucide-react"


// 사이드바 메뉴 구성
const menuGroups = [
  {
    title: "OVERVIEW",
    items: [
      { name: "대시보드", icon: LayoutDashboard },
      { name: "구단 분석", icon: Users },
    ],
  },
  {
    title: "PLAYER",
    items: [
      { name: "투수 분석", icon: Target },
      { name: "타자 분석", icon: Crosshair },
      { name: "선수 비교", icon: GitCompare },
    ],
  },
  {
    title: "GAME",
    items: [
      { name: "경기 분석", icon: CalendarDays },
      { name: "상대 전적", icon: Swords },
    ],
  },
  {
    title: "REPORT",
    items: [
      { name: "분석 보고서", icon: FileChartColumn },
    ],
  },
]

type SidebarProps = {
  activeMenu: string
  setActiveMenu: (menu: string) => void
}

function Sidebar({
  activeMenu,
  setActiveMenu,
}: SidebarProps) {
  return (
    <aside className="flex h-screen w-64 shrink-0 flex-col bg-[#0B1120] border-r border-slate-800">

      {/* 로고 영역 */}
      <div className="flex items-center gap-3 px-6 py-7">

        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600">
          <ChartNoAxesCombined size={24} className="text-white" />
        </div>

        <div>
          <h1 className="text-lg font-bold tracking-tight text-white">
            KBO Analytics
          </h1>

          <p className="text-[10px] tracking-widest text-slate-400">
            BASEBALL DATA LAB
          </p>
        </div>

      </div>


      {/* 메뉴 영역 */}
      <nav className="flex-1 overflow-y-auto px-4 py-4">

        {menuGroups.map((group) => (

          <div key={group.title} className="mb-8">

            {/* 메뉴 그룹 제목 */}
            <p className="mb-3 px-3 text-xs font-semibold tracking-widest text-slate-500">
              {group.title}
            </p>

            <div className="space-y-1">

              {group.items.map((item) => {

                const Icon = item.icon

                return (
                  <button
                    key={item.name}
                    onClick={() => setActiveMenu(item.name)}
                    className={`
                      flex w-full items-center gap-3
                      rounded-lg px-3 py-3
                      text-sm font-medium
                      transition-all duration-200
                      cursor-pointer
                      ${
                        activeMenu === item.name
                          ? "bg-blue-600/20 text-blue-400"
                          : "text-slate-400 hover:bg-slate-800 hover:text-white"
                      }
                    `}
                  >

                    <Icon size={20} />

                    <span>{item.name}</span>

                  </button>
                )
              })}

            </div>

          </div>
        ))}

      </nav>


      {/* 하단 설정 영역 */}
      <div className="border-t border-slate-800 p-4">

        <button
          onClick={() => setActiveMenu("설정")}
          className={`
            flex w-full items-center gap-3
            rounded-lg px-3 py-3 text-sm
            cursor-pointer transition-all duration-200
            ${
              activeMenu === "설정"
                ? "bg-blue-600/20 text-blue-400"
                : "text-slate-400 hover:bg-slate-800 hover:text-white"
            }
          `}
        >

          <Settings size={20} />

          <span>설정</span>

        </button>

      </div>

    </aside>
  )
}

export default Sidebar