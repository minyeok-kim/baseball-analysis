-- 공식 기록을 구단별로 보존하고, 시즌 합계는 조회 시 계산한다.
CREATE TABLE IF NOT EXISTS official_pitcher_seasons (
    player_season_id INTEGER PRIMARY KEY REFERENCES player_seasons(player_season_id),
    games INTEGER NOT NULL CHECK (games > 0),
    outs INTEGER NOT NULL CHECK (outs >= 0),
    wins INTEGER NOT NULL CHECK (wins >= 0),
    losses INTEGER NOT NULL CHECK (losses >= 0),
    saves INTEGER NOT NULL CHECK (saves >= 0),
    holds INTEGER NOT NULL CHECK (holds >= 0),
    earned_runs INTEGER NOT NULL CHECK (earned_runs >= 0)
);

-- 이전 버전의 테이블에서도 기존 행을 유지한다. 미수집 값은 NULL로 둔다.
ALTER TABLE official_pitcher_seasons
    ADD COLUMN IF NOT EXISTS hits_allowed INTEGER CHECK (hits_allowed >= 0),
    ADD COLUMN IF NOT EXISTS home_runs_allowed INTEGER CHECK (home_runs_allowed >= 0),
    ADD COLUMN IF NOT EXISTS walks INTEGER CHECK (walks >= 0),
    ADD COLUMN IF NOT EXISTS hit_by_pitch INTEGER CHECK (hit_by_pitch >= 0),
    ADD COLUMN IF NOT EXISTS strikeouts INTEGER CHECK (strikeouts >= 0),
    ADD COLUMN IF NOT EXISTS runs_allowed INTEGER CHECK (runs_allowed >= 0);
