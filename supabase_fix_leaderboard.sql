-- ============================================================
-- LEADERBOARD FIX: make players table publicly readable
-- Run in Supabase SQL Editor
-- ============================================================

-- Drop old policies on players
DROP POLICY IF EXISTS "players_public" ON players;
DROP POLICY IF EXISTS "players_select_all" ON players;
DROP POLICY IF EXISTS "players_insert_all" ON players;
DROP POLICY IF EXISTS "players_update_all" ON players;
DROP POLICY IF EXISTS "players_select_own" ON players;
DROP POLICY IF EXISTS "players_insert_own" ON players;
DROP POLICY IF EXISTS "players_update_own" ON players;

-- Full public access for game client
CREATE POLICY "players_public_all" ON players FOR ALL USING (true) WITH CHECK (true);

-- Enable RLS (should already be on)
ALTER TABLE players ENABLE ROW LEVEL SECURITY;
