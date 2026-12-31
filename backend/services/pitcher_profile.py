"""KBO 공개 선수 프로필과 정규시즌 연도별 기록만 캐시한다."""
import html
import json
import re
import time
from urllib.request import urlopen

from data_pipeline.database.fetch_official import BASE, DATA, table_rows
from data_pipeline.database.official_stats import outs


def official_profile(pid: int):
    path = DATA / "pitcher/profiles" / f"{pid}.json"
    cached = None
    if path.exists():
        try:
            cached = json.loads(path.read_text(encoding="utf8"))
            if time.time() - path.stat().st_mtime < 86400:
                return cached
        except (ValueError, OSError):
            pass
    for endpoint in ("Player/PitcherDetail/Total", "Retire/Pitcher"):
        url = f"{BASE}{endpoint}.aspx?playerId={pid}"
        try:
            with urlopen(url, timeout=4) as response:
                page = response.read().decode()
            fields = {k: html.unescape(v).strip() for k, v in re.findall(
                r'playerProfile_lbl(Name|BackNo|Birthday|Position|HeightWeight|Career|Draft|JoinInfo)">([^<]*)', page)}
            years = []
            for r in table_rows(page):
                if len(r) == 20 and r[0].isdigit():
                    years.append(dict(year=int(r[0]), team=r[1], games=int(r[3]), wins=int(r[6]),
                                      losses=int(r[7]), saves=int(r[8]), holds=int(r[9]), outs=outs(r[12]),
                                      hits=int(r[13]), hr=int(r[14]), bb=int(r[15]), k=int(r[17]), er=int(r[19])))
        except (OSError, ValueError):
            continue
        if years:
            result = dict(fields=fields, years=years, url=url)
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf8")
            except OSError:
                pass
            return result
    return cached or dict(fields={}, years=[], url=None)
