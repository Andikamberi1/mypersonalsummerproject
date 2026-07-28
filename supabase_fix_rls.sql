-- ============================================================
-- FIX: Allow anon inserts for the game client
-- Run this in Supabase SQL Editor
-- ============================================================

-- Drop the restrictive policy
DROP POLICY IF EXISTS "players_insert_own" ON players;

-- Allow any authenticated OR anon user to insert players
CREATE POLICY "players_insert_all" ON players FOR INSERT
  WITH CHECK (true);

-- Also allow public reads for leaderboard
DROP POLICY IF EXISTS "players_select_own" ON players;
CREATE POLICY "players_select_all" ON players FOR SELECT USING (true);

-- Allow updates by anyone (the game patches own stats by player id)
DROP POLICY IF EXISTS "players_update_own" ON players;
CREATE POLICY "players_update_all" ON players FOR UPDATE USING (true);

-- Same for game saves
DROP POLICY IF EXISTS "saves_insert_own" ON game_saves;
CREATE POLICY "saves_insert_all" ON game_saves FOR INSERT WITH CHECK (true);
DROP POLICY IF EXISTS "saves_select_own" ON game_saves;
CREATE POLICY "saves_select_all" ON game_saves FOR SELECT USING (true);

-- Sessions
DROP POLICY IF EXISTS "sessions_insert_host" ON sessions;
CREATE POLICY "sessions_insert_all" ON sessions FOR INSERT WITH CHECK (true);

-- Session players
DROP POLICY IF EXISTS "session_players_insert" ON session_players;
CREATE POLICY "session_players_insert_all" ON session_players FOR INSERT WITH CHECK (true);
