import { useSyncExternalStore } from "react"

function subscribe(listener: () => void) {
  window.addEventListener("popstate", listener)
  return () => window.removeEventListener("popstate", listener)
}

export function useRoute() {
  return new URLSearchParams(useSyncExternalStore(subscribe, () => location.search))
}

type Changes = Record<string, string | number | null>
export function href(changes: Changes) {
  const params = new URLSearchParams(location.search)
  for (const [key, value] of Object.entries(changes)) {
    if (value === null || value === "") params.delete(key)
    else params.set(key, String(value))
  }
  return "?" + params.toString()
}

export function go(changes: Changes) {
  const target = href(changes)
  if (location.search === target) return
  history.pushState(null, "", target)
  window.dispatchEvent(new PopStateEvent("popstate"))
}

export const listRoute = { player: null, club: null, tab: null, count: null }
