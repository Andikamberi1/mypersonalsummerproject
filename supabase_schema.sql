-- ============================================================
-- InstaBuilt: Modular Construction Simulator
-- Supabase Database Schema
-- URL: https://mgzziamswnegpvhbmomr.supabase.co
--
-- RUN THIS: Go to your Supabase dashboard → SQL Editor
-- Paste the ENTIRE file and click "Run"
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- PROFILES (linked to Supabase auth.users)
-- ============================================================
CREATE TABLE profiles (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID REFERENCES auth.users(id) ON DELETE CASCADE UNIQUE,
    username    TEXT NOT NULL UNIQUE,
    created_at  TIMESTAMPTZ DEFAULT now(),
    last_login  TIMESTAMPTZ DEFAULT now()
);

-- Auto-create profile on signup
CREATE OR REPLACE FUNCTION handle_new_user()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
  INSERT INTO profiles (user_id, username)
  VALUES (NEW.id, COALESCE(NEW.raw_user_meta_data->>'username', NEW.email));
  RETURN NEW;
END
$$;

CREATE TRIGGER on_auth_user_created AFTER INSERT ON auth.users FOR EACH ROW EXECUTE FUNCTION handle_new_user();

-- ============================================================
-- PLAYERS (game character data)
-- ============================================================
CREATE TABLE players (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    profile_id      UUID REFERENCES profiles(id) ON DELETE CASCADE UNIQUE,
    name            TEXT NOT NULL DEFAULT 'New Worker',
    age             INT CHECK (age >= 18 AND age <= 65) DEFAULT 25,
    education       TEXT DEFAULT 'High School Diploma',
    career_id       TEXT,
    career_title    TEXT DEFAULT 'Unemployed',
    department      TEXT DEFAULT '',
    salary          INT DEFAULT 0,
    balance         FLOAT DEFAULT 500.0,
    level           INT DEFAULT 1,
    experience_pts  FLOAT DEFAULT 0.0,
    experience_yrs  FLOAT DEFAULT 0.0,
    promotions      INT DEFAULT 0,
    days_worked     INT DEFAULT 0,
    reputation      INT DEFAULT 0,
    completed_contracts INT DEFAULT 0,
    achievements    JSONB DEFAULT '[]'::jsonb,
    skills          JSONB DEFAULT '{"Assembly":0,"Quality Inspection":0,"Machine Operation":0,"Forklift Operation":0,"Inventory Management":0,"Commercial Driving":0,"Crane Operation":0,"Welding":0,"Carpentry":0,"Electrical":0,"Negotiation":0,"Marketing":0,"HR Management":0,"Engineering":0,"Architecture":0,"Project Management":0,"Leadership":0,"Strategy":0,"Finance":0}'::jsonb,
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);

-- Update timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END
$$;

CREATE TRIGGER players_updated_at BEFORE UPDATE ON players FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ============================================================
-- GAME STATE (cloud saves)
-- ============================================================
CREATE TABLE game_saves (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    player_id   UUID REFERENCES players(id) ON DELETE CASCADE,
    slot        INT DEFAULT 1 CHECK (slot BETWEEN 1 AND 5),
    day         INT DEFAULT 1,
    time_of_day FLOAT DEFAULT 9.0,
    phase       TEXT DEFAULT 'world_map',
    data        JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at  TIMESTAMPTZ DEFAULT now(),
    updated_at  TIMESTAMPTZ DEFAULT now(),
    UNIQUE(player_id, slot)
);

CREATE TRIGGER game_saves_updated_at BEFORE UPDATE ON game_saves FOR EACH ROW EXECUTE FUNCTION update_updated_at();

-- ============================================================
-- CONTRACTS
-- ============================================================
CREATE TABLE contracts (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    player_id       UUID REFERENCES players(id) ON DELETE CASCADE,
    client_name     TEXT NOT NULL,
    project_type    TEXT NOT NULL,
    value           FLOAT NOT NULL,
    duration_days   INT NOT NULL,
    progress        FLOAT DEFAULT 0.0,
    quality         FLOAT DEFAULT 100.0,
    status          TEXT DEFAULT 'pending' CHECK (status IN ('pending','active','completed','failed')),
    location_id     TEXT DEFAULT 'site_a',
    modules_required INT DEFAULT 0,
    modules_delivered INT DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT now(),
    completed_at    TIMESTAMPTZ
);

-- ============================================================
-- COMPANY STATS (global single-row)
-- ============================================================
CREATE TABLE company_stats (
    id              INT PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    bank_balance    FLOAT DEFAULT 5000000,
    reputation      FLOAT DEFAULT 50,
    employees       INT DEFAULT 120,
    active_contracts INT DEFAULT 8,
    factory_output  INT DEFAULT 500,
    market_share    FLOAT DEFAULT 12.5,
    expansion_level INT DEFAULT 1,
    updated_at      TIMESTAMPTZ DEFAULT now()
);

INSERT INTO company_stats (id) VALUES (1) ON CONFLICT (id) DO NOTHING;

-- ============================================================
-- LEADERBOARD VIEW
-- ============================================================
CREATE VIEW leaderboard AS
SELECT
    p.name,
    p.career_title,
    p.level,
    p.salary,
    p.balance,
    p.experience_yrs,
    p.promotions,
    p.completed_contracts,
    p.reputation,
    pr.username,
    p.days_worked
FROM players p
JOIN profiles pr ON pr.id = p.profile_id
ORDER BY p.level DESC, p.balance DESC;

-- ============================================================
-- MULTIPLAYER SESSIONS
-- ============================================================
CREATE TABLE sessions (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    host_id     UUID REFERENCES players(id) ON DELETE CASCADE,
    session_code TEXT UNIQUE NOT NULL,
    max_players INT DEFAULT 4,
    is_active   BOOLEAN DEFAULT true,
    location_id TEXT DEFAULT 'office',
    created_at  TIMESTAMPTZ DEFAULT now(),
    closed_at   TIMESTAMPTZ
);

CREATE TABLE session_players (
    session_id  UUID REFERENCES sessions(id) ON DELETE CASCADE,
    player_id   UUID REFERENCES players(id) ON DELETE CASCADE,
    joined_at   TIMESTAMPTZ DEFAULT now(),
    is_ready    BOOLEAN DEFAULT false,
    PRIMARY KEY (session_id, player_id)
);

-- ============================================================
-- ROW LEVEL SECURITY
-- ============================================================
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE players ENABLE ROW LEVEL SECURITY;
ALTER TABLE game_saves ENABLE ROW LEVEL SECURITY;
ALTER TABLE contracts ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE session_players ENABLE ROW LEVEL SECURITY;

-- Profiles
CREATE POLICY "profiles_select_own" ON profiles FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "profiles_update_own" ON profiles FOR UPDATE USING (auth.uid() = user_id);

-- Players
CREATE POLICY "players_select_own" ON players FOR SELECT USING (EXISTS (SELECT 1 FROM profiles WHERE profiles.id = players.profile_id AND profiles.user_id = auth.uid()));
CREATE POLICY "players_insert_own" ON players FOR INSERT WITH CHECK (EXISTS (SELECT 1 FROM profiles WHERE profiles.id = profile_id AND profiles.user_id = auth.uid()));
CREATE POLICY "players_update_own" ON players FOR UPDATE USING (EXISTS (SELECT 1 FROM profiles WHERE profiles.id = players.profile_id AND profiles.user_id = auth.uid()));

-- Game saves
CREATE POLICY "saves_select_own" ON game_saves FOR SELECT USING (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = game_saves.player_id AND pr.user_id = auth.uid()));
CREATE POLICY "saves_insert_own" ON game_saves FOR INSERT WITH CHECK (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = game_saves.player_id AND pr.user_id = auth.uid()));
CREATE POLICY "saves_update_own" ON game_saves FOR UPDATE USING (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = game_saves.player_id AND pr.user_id = auth.uid()));

-- Contracts
CREATE POLICY "contracts_own" ON contracts FOR ALL USING (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = contracts.player_id AND pr.user_id = auth.uid()));

-- Sessions (public read for active, host-only create)
CREATE POLICY "sessions_select_active" ON sessions FOR SELECT USING (is_active = true);
CREATE POLICY "sessions_insert_host" ON sessions FOR INSERT WITH CHECK (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = sessions.host_id AND pr.user_id = auth.uid()));

-- Session players (public read, own join)
CREATE POLICY "session_players_select" ON session_players FOR SELECT USING (true);
CREATE POLICY "session_players_insert" ON session_players FOR INSERT WITH CHECK (EXISTS (SELECT 1 FROM players p JOIN profiles pr ON pr.id = p.profile_id WHERE p.id = session_players.player_id AND pr.user_id = auth.uid()));

-- Company stats: public read
CREATE POLICY "company_stats_select" ON company_stats FOR SELECT USING (true);

-- ============================================================
-- REALTIME (run these separately in another SQL tab if needed)
-- ============================================================
-- ALTER PUBLICATION supabase_realtime ADD TABLE sessions;
-- ALTER PUBLICATION supabase_realtime ADD TABLE session_players;
