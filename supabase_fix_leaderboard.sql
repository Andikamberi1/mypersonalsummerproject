-- ============================================================
-- FIX: Make players table work with anon key (no auth required)
-- Run this in Supabase SQL Editor
-- ============================================================

-- 1. Make profile_id optional
ALTER TABLE players ALTER COLUMN profile_id DROP NOT NULL;

-- 2. Drop old RLS policies
DROP POLICY IF EXISTS "players_insert_all" ON players;
DROP POLICY IF EXISTS "players_select_all" ON players;
DROP POLICY IF EXISTS "players_update_all" ON players;
DROP POLICY IF EXISTS "players_insert_own" ON players;
DROP POLICY IF EXISTS "players_select_own" ON players;
DROP POLICY IF EXISTS "players_update_own" ON players;

-- 3. Allow anyone to read/write players (game client uses anon key)
CREATE POLICY "players_public" ON players FOR ALL USING (true) WITH CHECK (true);

-- 4. Drop old game_saves policies, make public
DROP POLICY IF EXISTS "saves_insert_all" ON game_saves;
DROP POLICY IF EXISTS "saves_select_all" ON game_saves;
CREATE POLICY "saves_public" ON game_saves FOR ALL USING (true) WITH CHECK (true);
