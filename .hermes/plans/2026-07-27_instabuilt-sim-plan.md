# InstaBuilt: Multiplayer Company Simulation — Implementation Plan

> **For Hermes:** Build incrementally, verify each phase before moving on.

**Goal:** A realistic, multiplayer company simulation where players work for InstaBuilt, a modular construction company.

**Architecture:** Single-page static HTML/CSS/JS site with Supabase backend (auth, realtime broadcast, DB). 2D Canvas for factory/warehouse/construction sites, DOM-based UI for office/management. Screen-based navigation, dark industrial theme.

**Tech Stack:** HTML5, CSS3, vanilla JS, Supabase (auth + realtime broadcast + DB), Canvas 2D

---

## Phase 1: Core Shell — Auth + Navigation + UI Framework
### Files: `index.html`, `styles.css`, `script.js`

**What:** Full-page auth gate, 6 screens (JobApplication, CareerSelect, Game, Contracts, Profile, Leaderboard), dark industrial CSS theme, screen-based navigation.

**Key decisions:**
- Two-card auth pattern (login/register as separate DOM cards)
- Dynamic CDN loading for Supabase (prevents `file://` cascade failure)
- Dev-mode bypass when Supabase URL is placeholder
- Screen system: all screens in DOM, toggled via CSS `display`

---

## Phase 2: Character System + Job Application
**Files:** `index.html`, `script.js`

**What:** Job application form (name, experience, education), 13 career roles with descriptions/salaries/requirements, character state object.

---

## Phase 3: Game Map — Factory Floor
**Files:** `index.html`, `script.js`

**What:** 2D top-down Canvas with tile-based factory floor. Assembly lines, workstations, storage racks, break room. WASD movement. Camera follows player.

---

## Phase 4: Factory Worker Gameplay
**Files:** `index.html`, `script.js`

**What:** Assembly line mini-game — parts come down conveyor, player clicks/keys to assemble. Quality control checks. Daily quota. Salary+tips.

---

## Phase 5: Supabase Realtime Multiplayer
**Files:** `index.html`, `script.js`

**What:** Real-time player positions via Supabase Broadcast. See other players on factory floor. Player name tags. Stale player cleanup. Interpolation for smooth movement.

---

## Phase 6: Economy + Contracts + Progression
**Files:** `index.html`, `script.js`

**What:** Salary system, bank balance. Contract board (accept/complete contracts for bonus pay). XP and level system. Promotion requirements.

---

## Phase 7: Additional Careers (Truck Driver, Sales Rep, CEO)
**Files:** `index.html`, `script.js`

**What:** Unique mini-games per career. Truck Driver = delivery routes. Sales = client calls. CEO = business decisions, expansion.

---

## Phase 8: Warehouse + Construction Sites + Office
**Files:** `index.html`, `script.js`

**What:** Additional maps. Teleport between locations. Warehouse (forklifts, inventory). Construction site (building frames). Office (desks, meetings).

---

## Phase 9: Polish — Vehicles, Equipment, Uniforms, Teamwork
**Files:** `index.html`, `script.js`, `styles.css`

**What:** Visual equipment per job. Teamwork mechanics (workers depend on drivers depend on sales). Company-wide goals.

---

## Current Sprint: Phase 1 → Phase 6 (MVP)
