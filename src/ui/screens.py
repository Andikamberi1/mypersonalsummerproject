"""Screen management — main menu, job application, world map, career gameplay."""
import pygame
import math
import random
from ..constants import *
from ..state import state
from .components import Button, Panel, Label, ProgressBar, ScrollPanel, TextInput, _get_font

class Screen:
    def __init__(self, game): self.game = game
    def handle_event(self, event): pass
    def update(self, dt): pass
    def draw(self, screen): pass

# ═══════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════
class MainMenu(Screen):
    def __init__(self, game):
        super().__init__(game)
        cx, cy = SCREEN_W // 2, SCREEN_H // 2
        self.buttons = [
            Button(cx-150, cy-30, 300, 55, "Apply for a Job", C.ACCENT, icon="📋",
                   callback=lambda: self.game.set_phase(Phase.JOB_APPLY)),
            Button(cx-150, cy+40, 300, 55, "Continue Career", C.GREEN, icon="▶",
                   callback=self._continue_game),
            Button(cx-150, cy+110, 300, 55, "How to Play", C.SURFACE2, icon="❓",
                   callback=self._show_help),
            Button(cx-150, cy+180, 300, 55, "Quit", C.RED, icon="🚪",
                   callback=self.game.quit),
        ]
        self.anim_t = 0
        self.help_visible = False

    def _continue_game(self):
        if state.load():
            self.game.set_phase(Phase.WORLD_MAP)

    def _show_help(self):
        self.help_visible = not self.help_visible

    def update(self, dt):
        self.anim_t += dt

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.help_visible = False

    def draw(self, screen):
        screen.fill(C.BG)
        cx, cy = SCREEN_W // 2, SCREEN_H // 2

        # Animated background grid
        for i in range(0, SCREEN_W, 60):
            for j in range(0, SCREEN_H, 60):
                alpha = abs(math.sin(self.anim_t + i*0.01 + j*0.01)) * 0.06
                pygame.draw.rect(screen, (*C.ACCENT, int(alpha*255)), 
                                 (i, j, 58, 58), 1)

        # Title
        title_font = _get_font(72, bold=True)
        title = title_font.render("INSTABUILT", True, C.WHITE)
        subtitle_font = _get_font(24)
        subtitle = subtitle_font.render("Modular Construction Simulator", True, C.ACCENT)
        screen.blit(title, title.get_rect(center=(cx, cy-180)))
        screen.blit(subtitle, subtitle.get_rect(center=(cx, cy-120)))

        # Company tagline
        tag = _get_font(16).render("BUILD THE FUTURE. MODULE BY MODULE.", True, C.DIM)
        screen.blit(tag, tag.get_rect(center=(cx, cy-85)))

        # Stats if continuing
        if state.player.name:
            info = _get_font(16).render(
                f"Welcome back, {state.player.name} | {state.player.career_title} | "
                f"Level {state.player.level} | Day {state.day}",
                True, C.DIM)
            screen.blit(info, info.get_rect(center=(cx, cy+260)))

        for b in self.buttons:
            b.draw(screen)

        # Help panel
        if self.help_visible:
            help_panel = Panel(cx-350, cy-200, 700, 400, C.SURFACE)
            help_panel.draw(screen)
            lines = [
                "🎮 HOW TO PLAY",
                "",
                "1. Apply for a job at InstaBuilt — choose from 13+ careers",
                "2. Each career has unique gameplay, progression, and minigames",
                "3. Work shifts to earn money, gain XP, and level up",
                "4. Get promoted by gaining experience and performing well",
                "5. Explore the factory, warehouse, office, and construction sites",
                "6. Complete contracts, manage logistics, and grow the company",
                "",
                "Careers: Factory Worker | Forklift Op | Truck Driver | Crane Op",
                "Welder | Carpenter | Electrician | Sales Rep | Marketing",
                "HR Manager | Engineer | Architect | Project Manager | CEO",
                "",
                "Press ESC to close"
            ]
            for i, line in enumerate(lines):
                c = C.ACCENT if "🎮" in line else C.TEXT
                txt = _get_font(16).render(line, True, c)
                screen.blit(txt, (cx-330, cy-175 + i*26))

# ═══════════════════════════════════════════════
# JOB APPLICATION
# ═══════════════════════════════════════════════
class JobApplication(Screen):
    def __init__(self, game):
        super().__init__(game)
        cx = SCREEN_W // 2
        self.panel = Panel(cx-380, 40, 760, 640, C.SURFACE)
        self.name_input = TextInput(cx-150, 140, 300, 40, "Enter your name...")
        self.age_input = TextInput(cx-150, 200, 120, 40, "Age (18-65)")
        self.edu_choices = ["High School Diploma", "Associate's Degree", "Bachelor's Degree", 
                            "Master's Degree", "Trade School / Certification", "MBA"]
        self.edu_idx = 0
        self.edu_btns = []
        for i, edu in enumerate(self.edu_choices):
            y = 260 + (i % 3) * 36
            x = cx - 300 + (i // 3) * 300
            self.edu_btns.append(Button(x, y, 280, 30, edu, C.SURFACE2, font_size=13,
                                        callback=lambda e=i: setattr(self, 'edu_idx', e)))
        # Career list
        self.career_scroll = 0
        self.career_list = [(cid, c) for cid, c in CAREERS.items() if cid in state.unlocked_careers]
        if not self.career_list:
            self.career_list = [("factory_worker", CAREERS["factory_worker"])]  # fallback
        self.selected_career_idx = 0
        self.apply_btn = Button(cx-100, 610, 200, 50, "Submit Application", C.GREEN,
                                callback=self._submit)
        self.back_btn = Button(20, 20, 100, 35, "Back", C.RED, font_size=16,
                               callback=lambda: game.set_phase(Phase.MAIN_MENU))
        self.error_msg = ""

    def _submit(self):
        name = self.name_input.text.strip()
        if not name:
            self.error_msg = "Please enter your name"
            return
        try:
            age = int(self.age_input.text)
            if age < 18 or age > 65:
                self.error_msg = "Age must be 18-65"
                return
        except:
            self.error_msg = "Please enter a valid age"
            return
        education = self.edu_choices[self.edu_idx]
        career_id = self.career_list[self.selected_career_idx][0]
        state.apply_for_job(name, age, education, career_id)
        state.save()
        self.game.set_phase(Phase.WORLD_MAP)

    def handle_event(self, event):
        self.name_input.handle_event(event)
        self.age_input.handle_event(event)
        self.apply_btn.handle_event(event)
        self.back_btn.handle_event(event)
        for b in self.edu_btns:
            b.handle_event(event)
        if event.type == pygame.MOUSEWHEEL:
            self.career_scroll = max(0, min(self.career_scroll - event.y * 30, 
                                             max(0, len(self.career_list)*52 - 320)))
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            # Career click
            for i in range(len(self.career_list)):
                ry = 100 + i*52 - self.career_scroll
                if 30 < mx < 730 and ry < my < ry+48:
                    self.selected_career_idx = i
                    self.error_msg = ""

    def draw(self, screen):
        screen.fill(C.BG)
        cx = SCREEN_W // 2
        self.panel.draw(screen)
        # Header
        hdr = _get_font(28, bold=True).render("📋 Job Application — InstaBuilt Industries", True, C.WHITE)
        screen.blit(hdr, (cx-350, 55))

        # Form fields
        Label(cx-340, 148, "Full Name:", font_size=16).draw(screen)
        self.name_input.draw(screen)
        Label(cx-340, 208, "Age:", font_size=16).draw(screen)
        self.age_input.draw(screen)
        Label(cx-340, 235, "Education:", font_size=16).draw(screen)
        for i, b in enumerate(self.edu_btns):
            b.color = C.ACCENT if i == self.edu_idx else C.SURFACE2
            b.draw(screen)

        # Career selection
        Label(cx-340, 328, "Choose Your Career Path:", font_size=18, bold=True).draw(screen)
        
        # Career list with clipping
        clip_rect = pygame.Rect(30, 358, 760, 330)
        screen.set_clip(clip_rect)
        for i, (cid, career) in enumerate(self.career_list):
            y = 362 + i*52 - self.career_scroll
            if y < 320 or y > 660: continue
            is_sel = i == self.selected_career_idx
            bg_color = C.ACCENT if is_sel else C.SURFACE2
            row = pygame.Rect(35, y, 670, 48)
            pygame.draw.rect(screen, bg_color, row, border_radius=6)
            if is_sel:
                pygame.draw.rect(screen, C.WHITE, row, 2, border_radius=6)
            # Career info
            dept_color = DEPT_COLORS.get(career.department, C.DIM)
            Label(50, y+2, career.title, C.WHITE, font_size=17, bold=True).draw(screen)
            Label(50, y+24, f"{career.department} • {career.location} • ", C.DIM, font_size=13).draw(screen)
            Label(50 + _get_font(13).size(f"{career.department} • {career.location} • ")[0], y+24,
                  f"${career.salary_base:,}/yr", dept_color, font_size=13, bold=True).draw(screen)
            # Career icon based on type
            icons = {"assembly_line":"🔧","forklift_puzzle":"🏗️","delivery_route":"🚛",
                     "crane_precision":"🏗️","welding_skill":"⚡","carpentry_blueprint":"🪚",
                     "circuit_puzzle":"⚡","sales_negotiation":"💼","campaign_manager":"📊",
                     "people_management":"👥","engineering_design":"⚙️","design_studio":"🎨",
                     "project_management":"📋"}
            icon = icons.get(career.gameplay_type, "📌")
            Label(670, y+12, icon, font_size=22).draw(screen)
        
        # Scrollbar
        max_scroll = max(0, len(self.career_list)*52 - 335)
        if max_scroll > 0:
            bar_h = max(30, 335 * 335 / (len(self.career_list)*52))
            bar_y = 358 + (self.career_scroll / max_scroll) * (335 - bar_h)
            pygame.draw.rect(screen, C.BORDER, (745, bar_y, 6, bar_h), border_radius=3)
        screen.set_clip(None)

        # Selected career detail
        if self.career_list:
            career = self.career_list[self.selected_career_idx][1]
            det_y = 358 + 335 + 10 if len(self.career_list)*52 > 335 else 358 + min(len(self.career_list), 7)*52 + 10

        # Error
        if self.error_msg:
            err = _get_font(16).render(self.error_msg, True, C.RED)
            screen.blit(err, (cx-100, 680))

        self.apply_btn.draw(screen)
        self.back_btn.draw(screen)

# ═══════════════════════════════════════════════
# WORLD MAP
# ═══════════════════════════════════════════════
class WorldMap(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.anim_t = 0
        self.hovered_loc = None
        self.show_career_shop = False
        self.show_multiplayer = False
        self.career_shop_scroll = 0
        self.mp_session_code = ""
        self.mp_typing = False

        # ── 3D City Renderer ──
        from ..renderer3d import CityRenderer
        self.city = CityRenderer(game.w, game.h - 160)
        self._last_hover_building = None

        # ── Race ──
        try:
            from ..race import race
            race.register_player(state.player.name)
        except ImportError: pass

        self.dragging = False
        self.drag_start = (0, 0)

    # ── events ──

    def handle_event(self, event):
        if self.show_career_shop:
            self._handle_career_shop_event(event); return
        if self.show_multiplayer:
            self._handle_mp_event(event); return

        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            bld = self.city.hit_test(mx, my - 40)  # offset for top HUD bar
            if bld and bld.data:
                self.hovered_loc = bld.data
                if self._last_hover_building: self._last_hover_building.hovered = False
                bld.hovered = True; self._last_hover_building = bld
            elif self._last_hover_building:
                self._last_hover_building.hovered = False
                self._last_hover_building = None; self.hovered_loc = None
            if self.dragging:
                dx = mx - self.drag_start[0]; dy = my - self.drag_start[1]

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.hovered_loc:
                    self._travel_to(self.hovered_loc)

        if event.type == pygame.KEYDOWN:
            k = event.key
            if k == pygame.K_ESCAPE: self.game.set_phase(Phase.MAIN_MENU)
            elif k == pygame.K_w: self._work_quick()
            elif k == pygame.K_l: self._show_leaderboard()
            elif k == pygame.K_c: self.show_career_shop = True
            elif k == pygame.K_m: self.show_multiplayer = True

    def _handle_career_shop_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_c:
                self.show_career_shop = False
            elif pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                careers_list = [(cid, c) for cid, c in CAREERS.items()]
                if idx < len(careers_list):
                    cid, career = careers_list[idx]
                    if cid in state.unlocked_careers:
                        state.switch_career(cid)
                        self.show_career_shop = False
                    else:
                        state.buy_career_unlock(cid)
        if event.type == pygame.MOUSEWHEEL:
            self.career_shop_scroll = max(0, self.career_shop_scroll - event.y * 30)

    def _handle_mp_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                self.show_multiplayer = False; self.mp_typing = False
            elif event.key == pygame.K_h:
                try:
                    from ..multiplayer import mp
                    code = mp.create_session()
                    if code:
                        state.add_notification(f"🌐 Session created! Code: {code}")
                        self.mp_session_code = code
                except: state.add_notification("📡 Offline")
            elif event.key == pygame.K_j:
                try:
                    from ..multiplayer import mp
                    if mp.join_session(self.mp_session_code):
                        state.add_notification(f"🌐 Joined session {self.mp_session_code}!")
                except: state.add_notification("📡 Offline")
            elif event.key == pygame.K_BACKSPACE and self.mp_typing:
                self.mp_session_code = self.mp_session_code[:-1]
            elif self.mp_typing and event.unicode.isalnum():
                self.mp_session_code = (self.mp_session_code + event.unicode.upper())[:6]
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.mp_typing = False  # click away to stop typing

    # ── actions ──

    def _travel_to(self, lid):
        state.player.location_id = lid
        state.add_notification(f"📍 {LOCATIONS[lid]['name']}")
        self.game.set_phase(Phase.CAREER_PLAY)

    def _work_quick(self):
        perf = random.uniform(0.5, 1.0)
        pay = state.work_shift(perf)
        state.add_notification(f"💼 Day {state.day}: ${pay:.2f}")
        state.promote(); state.save()

    def _show_leaderboard(self):
        try:
            from ..multiplayer import mp
            lb = mp.get_leaderboard(force=True)
            if lb:
                names = ", ".join(f"{r.get('name','?')} Lv{r.get('level','?')}" for r in lb[:5])
                state.add_notification(f"🏆 {names}")
            else: state.add_notification("📡 Leaderboard unavailable")
        except: state.add_notification("📡 Offline mode")

    # ── update ──

    def update(self, dt):
        self.anim_t += dt
        try:
            from ..race import race
            if race.tick():
                w = race.last_winner; b = race.get_player_boost()
                if b > 0: state.add_notification(f"🏆 RACE WON! +{b*100:.0f}% promo boost!")
                else: state.add_notification(f"🏁 Race over. Winner: {w}")
        except ImportError: pass

    # ── draw ──

    def draw(self, screen):
        screen.fill(C.BG)
        w, h = self.game.w, self.game.h
        hud_top, hud_bot = 40, 120  # reserved pixels for HUD bars

        # 3D city in the middle area
        city_surf = pygame.Surface((w, h - hud_top - hud_bot))
        self.city.render(city_surf)
        screen.blit(city_surf, (0, hud_top))

        # Hover tooltip
        if self.hovered_loc and self.hovered_loc in LOCATIONS:
            loc = LOCATIONS[self.hovered_loc]
            career = CAREERS.get(state.player.career_id)
            mx, my = pygame.mouse.get_pos()
            tw, th = 270, 110
            tx = mx+20 if mx+tw+20<w else mx-tw-20
            ty = my-30 if my+th<h else my-th-20
            tip = pygame.Rect(tx, ty, tw, th)
            pygame.draw.rect(screen, C.SURFACE, tip, border_radius=8)
            pygame.draw.rect(screen, loc["color"], tip, 3, border_radius=8)
            Label(tx+10, ty+8, f"{loc['icon']} {loc['name']}", C.WHITE, 17, True).draw(screen)
            is_wp = career and career.location == self.hovered_loc
            Label(tx+10, ty+35, "🏠 Your Workplace" if is_wp else "📍 Click to travel",
                  C.GREEN if is_wp else C.ACCENT, 14).draw(screen)
            jobs = [c.title for c in CAREERS.values() if c.location == self.hovered_loc][:3]
            Label(tx+10, ty+60, f"Jobs: {', '.join(jobs)}", C.STEEL, 12).draw(screen)

        # ── Top HUD bar ──
        pygame.draw.rect(screen, C.HEADER, (0, 0, w, hud_top))
        p = state.player
        Label(12, 12, f"InstaBuilt City", C.WHITE, 16, True).draw(screen)
        Label(w//2-60, 12, f"Day {state.day}", C.ACCENT, 16, True).draw(screen)
        Label(w-320, 12, f"💰 ${p.balance:,.0f}", C.GREEN, 16, True).draw(screen)
        Label(w-120, 12, f"⭐ Lv{p.level}", C.YELLOW, 16).draw(screen)

        # ── Bottom HUD bar ──
        by = h - hud_bot
        pygame.draw.rect(screen, C.FOOTER, (0, by, w, hud_bot))
        Label(15, by+6, f"👤 {p.name} | {p.career_title}", C.WHITE, 16, True).draw(screen)
        Label(15, by+28, f"{p.department} | ${p.salary:,}/yr | {p.experience_years:.1f}yrs", C.DIM, 13).draw(screen)
        xp_pct = p.experience_points / max(p.level*100, 1)
        ProgressBar(15, by+48, 220, 10, xp_pct, C.ACCENT).draw(screen)
        Label(245, by+46, f"XP {p.experience_points:.0f}/{p.level*100}", C.DIM, 10).draw(screen)
        ProgressBar(15, by+64, 220, 6, p.company_stats["reputation"]/100, C.PURPLE).draw(screen)
        Label(245, by+62, f"Rep {p.company_stats['reputation']:.0f}", C.DIM, 10).draw(screen)

        # ── Race panel ──
        rx = w - 370
        Label(rx, by+4, "🏁 RACE", C.ORANGE, 14, True).draw(screen)
        try:
            from ..race import race
            frac = race.get_progress_frac()
            tfrac = race.get_time_progress()
            Label(rx, by+22, f"Completions: {frac*race.TARGET_COMPLETIONS:.0f}/{race.TARGET_COMPLETIONS}", C.DIM, 11).draw(screen)
            ProgressBar(rx, by+38, 350, 10, frac, C.ORANGE).draw(screen)
            # Time bar
            secs_left = race.get_time_remaining()
            Label(rx, by+52, f"⏱ {int(secs_left//60)}:{int(secs_left%60):02d}", C.DIM, 11).draw(screen)
            ProgressBar(rx, by+64, 350, 6, tfrac, (100,100,120)).draw(screen)
            # Top 3
            for i, e in enumerate(race.get_standings_snapshot()[:3]):
                m = "👑" if i==0 else "🥈" if i==1 else "🥉"
                Label(rx, by+76+i*16, f"{m} {e.name}{' (YOU)' if e.is_player else ''}: {e.minigames_done}",
                      C.YELLOW if e.is_player else C.DIM, 11).draw(screen)
        except: pass

        # Online status
        Label(rx, by+108, "🌐 OFFLINE", C.RED, 10).draw(screen)
        try:
            from ..multiplayer import mp
            if mp.online: Label(rx, by+108, "🌐 ONLINE", C.GREEN, 10).draw(screen)
        except: pass

        # Tips
        tips = ["W:Work  C:Careers  M:Multi  L:Leaderboard  ESC:Menu",
                "Click buildings to travel to construction sites"]
        Label(260, by+85, tips[int(self.anim_t*0.3)%len(tips)], C.DIM, 10).draw(screen)

        # Notifications
        for i, n in enumerate(reversed(state.notifications[-5:])):
            Label(15, by+85+i*16, n, C.YELLOW, 10).draw(screen)

        # ── Career Shop overlay ──
        if self.show_career_shop:
            self._draw_career_shop(screen)

        # ── Multiplayer overlay ──
        if self.show_multiplayer:
            self._draw_multiplayer(screen)

    # ── Career Shop ──

    def _draw_career_shop(self, screen):
        w, h = self.game.w, self.game.h
        # Dim background
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0,0,0,160)); screen.blit(dim, (0,0))
        # Panel
        pw, ph = 700, 520
        px, py = (w-pw)//2, (h-ph)//2
        pygame.draw.rect(screen, C.SURFACE, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(screen, C.ACCENT, (px, py, pw, ph), 3, border_radius=12)
        Label(px+pw//2, py+15, "🏢 CAREER CENTER", C.WHITE, 22, True, True).draw(screen)
        Label(px+pw//2, py+42, "Press 1-9 to switch/buy | Costs come from your salary | ESC to close",
              C.DIM, 13, center=True).draw(screen)

        # Career list
        careers_list = [(cid, c) for cid, c in CAREERS.items()]
        clip = pygame.Rect(px+15, py+65, pw-30, ph-85)
        screen.set_clip(clip)
        for i, (cid, c) in enumerate(careers_list):
            ry = py+68 + i*48 - self.career_shop_scroll
            if ry < py+50 or ry > py+ph-20: continue
            unlocked = cid in state.unlocked_careers
            can_buy = not unlocked and state.is_career_unlocked(cid)
            bg = C.GREEN if cid == state.player.career_id else \
                 C.SURFACE2 if unlocked else C.SURFACE2
            row = pygame.Rect(px+20, ry, pw-40, 44)
            pygame.draw.rect(screen, bg, row, border_radius=6)
            if cid == state.player.career_id:
                pygame.draw.rect(screen, C.GREEN, row, 2, border_radius=6)
            dept_c = DEPT_COLORS.get(c.department, C.DIM)
            Label(px+35, ry+4, f"[{i+1}]", C.ACCENT, 14, True).draw(screen)
            Label(px+70, ry+4, c.title, C.WHITE, 15, True).draw(screen)
            Label(px+70, ry+24, f"{c.department} • ${c.salary_base:,}/yr", dept_c, 12).draw(screen)
            if unlocked:
                action = "ACTIVE" if cid == state.player.career_id else "SWITCH"
                Label(px+pw-120, ry+12, action, C.GREEN if cid == state.player.career_id else C.ACCENT, 13, True).draw(screen)
            elif can_buy:
                Label(px+pw-140, ry+4, f"${c.unlock_cost:,}", C.YELLOW, 14, True).draw(screen)
                Label(px+pw-140, ry+24, f"Lv{c.unlock_level}+ {c.unlock_promotions}promos", C.DIM, 11).draw(screen)
                bal_ok = state.player.balance >= c.unlock_cost
                Label(px+pw-200, ry+12, "BUY" if bal_ok else "NEED $", 
                      C.GREEN if bal_ok else C.RED, 14, True).draw(screen)
            else:
                Label(px+pw-120, ry+12, f"🔒 Lv{c.unlock_level}", C.RED, 13, True).draw(screen)
        screen.set_clip(None)

    # ── Multiplayer Lobby ──

    def _draw_multiplayer(self, screen):
        w, h = self.game.w, self.game.h
        # Dim
        dim = pygame.Surface((w, h), pygame.SRCALPHA); dim.fill((0,0,0,170))
        screen.blit(dim, (0, 0))

        pw, ph = 620, 440
        px, py = (w - pw) // 2, (h - ph) // 2

        # Main panel
        pygame.draw.rect(screen, C.SURFACE, (px, py, pw, ph), border_radius=14)
        pygame.draw.rect(screen, C.PURPLE, (px, py, pw, ph), 3, border_radius=14)

        # Header
        Label(px + pw//2, py + 18, "🌐 MULTIPLAYER LOBBY", C.WHITE, 22, True, center=True).draw(screen)
        Label(px + pw//2, py + 44, "Host or join a session — race against friends in real time",
              C.DIM, 13, center=True).draw(screen)

        # ── Left: Host ──
        lx = px + 25
        pygame.draw.rect(screen, C.SURFACE2, (lx, py + 65, 270, 180), border_radius=10)
        Label(lx + 135, py + 80, "🎮 HOST A SESSION", C.GREEN, 16, True, center=True).draw(screen)
        for i, line in enumerate([
            "Press H to create a room",
            "A 6-letter code is generated",
            "Share it with your friends",
            "You'll see them join live",
        ]):
            Label(lx + 15, py + 110 + i * 22, line, C.TEXT, 13).draw(screen)

        host_btn = Button(lx + 45, py + 200, 180, 38, "H — HOST", C.GREEN, font_size=16)
        host_btn.draw(screen)

        # ── Right: Join ──
        rx_panel = px + 320
        pygame.draw.rect(screen, C.SURFACE2, (rx_panel, py + 65, 270, 180), border_radius=10)
        Label(rx_panel + 135, py + 80, "🔗 JOIN A SESSION", C.ACCENT, 16, True, center=True).draw(screen)

        # Code display
        code_bg = C.GREEN if self.mp_typing else C.SURFACE
        pygame.draw.rect(screen, code_bg, (rx_panel + 40, py + 110, 190, 46), border_radius=8)
        pygame.draw.rect(screen, C.ACCENT if self.mp_typing else C.BORDER,
                         (rx_panel + 40, py + 110, 190, 46), 2, border_radius=8)

        display_code = self.mp_session_code if self.mp_session_code else "______"
        code_txt = _get_font(26, True).render(display_code, True, C.WHITE if self.mp_session_code else C.DIM)
        screen.blit(code_txt, code_txt.get_rect(center=(rx_panel + 135, py + 133)))

        Label(rx_panel + 135, py + 168, "Click to type | Backspace to erase",
              C.DIM, 11, center=True).draw(screen)

        join_btn = Button(rx_panel + 45, py + 200, 180, 38, "J — JOIN", C.ACCENT, font_size=16)
        join_btn.draw(screen)

        # ── Players in session ──
        ply = py + 270
        pygame.draw.rect(screen, C.SURFACE2, (lx, ply, pw - 50, 90), border_radius=10)
        Label(lx + 15, ply + 10, "👥 PLAYERS IN SESSION", C.WHITE, 14, True).draw(screen)

        # Show current player + anyone else
        players = [(state.player.name, "YOU", C.GREEN)]
        try:
            from ..multiplayer import mp
            if mp.session_id:
                sp = mp.get_session_players()
                if sp:
                    players = []
                    for pdata in sp[:6]:
                        pid = pdata.get("player_id", "")
                        name = pdata.get("name", "?")
                        is_host = pid == getattr(mp, 'player_id', None)
                        players.append((name, "HOST" if is_host else "", C.YELLOW if is_host else C.ACCENT))
        except: pass

        for i, (name, tag, color) in enumerate(players[:5]):
            tag_str = f" [{tag}]" if tag else ""
            Label(lx + 15, ply + 32 + i * 18, f"• {name}{tag_str}", color, 13).draw(screen)

        if len(players) == 1 and len(players) < 2:
            Label(lx + 15, ply + 50, "No other players yet — invite friends!", C.DIM, 12).draw(screen)

        # ── Online status ──
        online_text = "📡 OFFLINE MODE"
        online_color = C.RED
        try:
            from ..multiplayer import mp
            if mp.online:
                online_text = "🌐 CONNECTED — Supabase online"
                online_color = C.GREEN
        except: pass
        Label(px + pw//2, py + ph - 18, online_text, online_color, 12, center=True).draw(screen)

        # Close hint
        Label(px + pw//2, py + ph - 38, "Press ESC or M to close", C.DIM, 11, center=True).draw(screen)

        # Check code-area click
        if pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            if rx_panel + 35 < mx < rx_panel + 235 and py + 108 < my < py + 158:
                self.mp_typing = True
