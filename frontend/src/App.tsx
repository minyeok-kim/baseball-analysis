import { useState } from "react"

import Sidebar from "./components/layout/Sidebar"
import Header from "./components/layout/Header"


function App() {

  // 현재 선택된 메뉴
  const [activeMenu, setActiveMenu] = useState("대시보드")

  // 현재 선택된 시즌
  const [selectedYear, setSelectedYear] = useState("2026")

  // 현재 선택된 구단
  const [selectedTeam, setSelectedTeam] = useState("전체 구단")


  return (
    <div className="flex h-screen overflow-hidden bg-[#0F172A]">

      {/* 좌측 사이드바 */}
      <Sidebar
        activeMenu={activeMenu}
        setActiveMenu={setActiveMenu}
      />


      {/* 헤더 및 메인 콘텐츠 영역 */}
      <div className="flex min-w-0 flex-1 flex-col">

        {/* 상단 헤더 */}
        <Header
          activeMenu={activeMenu}
          selectedYear={selectedYear}
          setSelectedYear={setSelectedYear}
          selectedTeam={selectedTeam}
          setSelectedTeam={setSelectedTeam}
        />


        {/* 메인 콘텐츠 */}
        <main className="flex-1 overflow-y-auto p-8">

          <h1 className="text-3xl font-bold text-white">
            KBO Baseball Analytics Platform
          </h1>

          <p className="mt-3 text-slate-400">
            {selectedYear} 시즌 · {selectedTeam}
          </p>

        </main>

      </div>

    </div>
  )
}

export default App