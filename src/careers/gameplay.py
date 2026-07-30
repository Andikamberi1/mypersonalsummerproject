"""Career gameplay — unique minigames for each job type."""
import pygame
import math
import random
from ..constants import *
from ..state import state
from ..ui.components import Button, Panel, Label, ProgressBar, _get_font
from .bg import get_minigame_bg

# ═══════════════════════════════════════════════
# BASE CAREER SCREEN
# ═══════════════════════════════════════════════
class CareerScreen:
    """Routed by career's gameplay_type. Each career gets a unique minigame."""
    
    @staticmethod
    def get_screen(game, career: Career):
        gtype = career.gameplay_type
        # Lazy imports to avoid circular dependencies
        from .gameplay2 import (
            CranePrecisionScreen, WeldingSkillScreen, CarpentryBlueprintScreen,
        )
        from .gameplay3 import (
            CircuitPuzzleScreen, SalesNegotiationScreen, CampaignManagerScreen,
            PeopleManagementScreen, EngineeringDesignScreen, DesignStudioScreen,
            ProjectManagementScreen, CompanyStrategyScreen,
        )
        screens = {
            "assembly_line":     AssemblyLineScreen,
            "forklift_puzzle":   ForkliftPuzzleScreen,
            "delivery_route":    DeliveryRouteScreen,
            "crane_precision":   CranePrecisionScreen,
            "welding_skill":     WeldingSkillScreen,
            "carpentry_blueprint": CarpentryBlueprintScreen,
            "circuit_puzzle":    CircuitPuzzleScreen,
            "sales_negotiation": SalesNegotiationScreen,
            "campaign_manager":  CampaignManagerScreen,
            "people_management": PeopleManagementScreen,
            "engineering_design": EngineeringDesignScreen,
            "design_studio":     DesignStudioScreen,
            "project_management": ProjectManagementScreen,
            "company_strategy":  CompanyStrategyScreen,
        }
        cls = screens.get(gtype, AssemblyLineScreen)
        return cls(game, career)

# ═══════════════════════════════════════════════
# FACTORY WORKER — Assembly Line
# ═══════════════════════════════════════════════
class AssemblyLineScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.conveyor_items = []
        self.score = 0
        self.missed = 0
        self.max_missed = 10
        self.timer = 0
        self.spawn_timer = 0
        self.shift_active = False  # wait for player to click Work Shift
        self.shift_progress = 0
        self._init_ui()
        self.instructions = [
            "🔧 PRESS A/S/D to process items at stations 1/2/3",
            "✅ Green items: press corresponding key when aligned",
            "❌ Red items: avoid — let them pass",
            "⭐ Gold items: double points!",
        ]

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Work Shift", C.GREEN,
                               callback=self._start_shift)

    def _start_shift(self):
        self.shift_active = True
        self.score = 0
        self.missed = 0
        self.conveyor_items = []
        self.timer = 0
        self.spawn_timer = 0
        self.shift_progress = 0
        # Randomize — FAST PACED
        self._spawn_rate = 0.12 + random.random() * 0.3   # blazing fast
        self._conveyor_speed = 350 + random.random() * 250  # rapid belt
        self._gold_chance = 0.02 + random.random() * 0.05   # rare gold
        self._bad_chance = 0.25 + random.random() * 0.30    # lots of junk

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
                return
            # Check items at stations
            stations = {pygame.K_a: 0, pygame.K_s: 1, pygame.K_d: 2}
            if event.key in stations:
                station = stations[event.key]
                self._process_station(station)

    def _process_station(self, station_idx):
        # Find closest item to station
        sx = SCREEN_W//2 - 300 + station_idx * 250
        best_item = None
        best_dist = 999
        for item in self.conveyor_items:
            if item["processed"]: continue
            dist = abs(item["x"] - sx)
            if dist < 50 and dist < best_dist:
                best_dist = dist
                best_item = item
        if best_item:
            best_item["processed"] = True
            if best_item["type"] == "bad":
                self.missed += 1
                state.add_notification("❌ Wrong part! Quality issue.")
            elif best_item["type"] == "gold":
                self.score += 2
            else:
                self.score += 1
            best_item["hit_anim"] = 15

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # difficulty-scaled
        
        # Spawn items — randomized per shift
        self.spawn_timer += dt
        if self.spawn_timer > self._spawn_rate:
            self.spawn_timer = 0
            r = random.random()
            if r < self._bad_chance: item_type = "bad"
            elif r < self._bad_chance + self._gold_chance: item_type = "gold"
            else: item_type = "good"
            colors = {"good": C.GREEN, "bad": C.RED, "gold": C.YELLOW}
            self.conveyor_items.append({
                "x": 80, "y": SCREEN_H//2 - 60,
                "type": item_type, "color": colors[item_type],
                "processed": False, "hit_anim": 0,
            })
        
        # Move items along conveyor — randomized speed
        for item in self.conveyor_items[:]:
            item["x"] += self._conveyor_speed * dt
            if item["hit_anim"] > 0:
                item["hit_anim"] -= 1
            if item["x"] > SCREEN_W - 80:
                if not item["processed"] and item["type"] != "bad":
                    self.missed += 1
                self.conveyor_items.remove(item)
        
        # End shift
        if self.shift_progress >= 100:
            perf = max(0, self.score / max(self.score + self.missed, 1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"🏭 Shift complete! Score: {self.score} | Earned: ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        
        # Factory background
        Panel(SCREEN_W//2-450, 60, 900, 500, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🏭 {self.career.title} — Assembly Line", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Conveyor belt
        belt_y = SCREEN_H//2 - 40
        pygame.draw.rect(screen, (40,45,55), (120, belt_y, SCREEN_W-340, 120))
        # Rollers
        for rx in range(130, SCREEN_W-250, 45):
            pygame.draw.line(screen, C.BORDER, (rx, belt_y+5), (rx, belt_y+115), 3)
        
        # Stations with labels
        stations = [
            (SCREEN_W//2-290, "Station 1", pygame.K_a),
            (SCREEN_W//2-40, "Station 2", pygame.K_s),
            (SCREEN_W//2+210, "Station 3", pygame.K_d),
        ]
        font = _get_font(16, bold=True)
        for sx, label, key in stations:
            # Station marker
            pygame.draw.rect(screen, C.ACCENT, (sx-40, belt_y-20, 80, 25), border_radius=4)
            txt = font.render(label, True, C.WHITE)
            screen.blit(txt, (sx - txt.get_width()//2, belt_y-17))
            # Key hint
            key_txt = _get_font(14).render(f"[{chr(key).upper()}]", True, C.YELLOW)
            screen.blit(key_txt, (sx - key_txt.get_width()//2, belt_y+125))
            # Vertical indicator
            pygame.draw.line(screen, (100,200,255,100), (sx, belt_y-3), (sx, belt_y+123), 2)

        # Items on conveyor
        for item in self.conveyor_items:
            ix, iy = item["x"], item["y"] + 30
            c = item["color"]
            if item["hit_anim"] > 0:
                c = C.WHITE
            shape_r = 18
            if item["type"] == "gold": shape_r = 22
            pygame.draw.rect(screen, c, (ix-shape_r, iy-shape_r, shape_r*2, shape_r*2), border_radius=4)
            if item["processed"]:
                pygame.draw.line(screen, C.WHITE, (ix-10, iy-10), (ix+10, iy+10), 3)
                pygame.draw.line(screen, C.WHITE, (ix+10, iy-10), (ix-10, iy+10), 3)

        # Score display
        Label(SCREEN_W//2-430, 120, f"Score: {self.score}  |  Missed: {self.missed}/{self.max_missed}", 
              C.WHITE, font_size=18).draw(screen)
        
        # Shift progress bar
        ProgressBar(SCREEN_W//2-430, 150, 400, 20, self.shift_progress/100, C.ACCENT).draw(screen)
        Label(SCREEN_W//2-430, 175, f"Shift: {self.shift_progress:.0f}%", C.DIM, font_size=13).draw(screen)

        # Instructions
        if self.shift_progress < 20:
            for i, instr in enumerate(self.instructions):
                alpha = max(0, 180 - i*30)
                Label(SCREEN_W//2-430, 520 + i*22, instr, (*C.DIM, alpha), font_size=13).draw(screen)

        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, f"🏭 InstaBuilt Factory", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W//2-50, 10, f"Day {state.day}", C.ACCENT, font_size=16).draw(screen)
        Label(SCREEN_W-200, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)
        Label(SCREEN_W-80, 10, f"Lv{p.level}", C.YELLOW, font_size=16).draw(screen)

# ═══════════════════════════════════════════════
# FORKLIFT OPERATOR — Warehouse Puzzle
# ═══════════════════════════════════════════════
class ForkliftPuzzleScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.forklift_x = SCREEN_W//2
        self.forklift_y = SCREEN_H//2 + 100
        self.speed = 180
        self.carrying = None
        self.pallets = []
        self.target_zones = []
        self.score = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._gen_level()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Shift", C.GREEN,
                               callback=self._start_shift)

    def _gen_level(self):
        self.pallets = []
        self.target_zones = []
        colors = [C.GREEN, C.ACCENT, C.YELLOW, C.PURPLE, C.ORANGE, C.RED]
        for i in range(4):
            px = 200 + random.randint(0, SCREEN_W-500)
            py = 180 + random.randint(0, SCREEN_H-350)
            c = colors[i % len(colors)]
            self.pallets.append({"x": px, "y": py, "color": c, "id": i, "delivered": False})
            tx = 200 + random.randint(0, SCREEN_W-500)
            ty = 180 + random.randint(0, SCREEN_H-350)
            self.target_zones.append({"x": tx, "y": ty, "color": c, "id": i, "filled": False})

    def _start_shift(self):
        self.shift_active = True
        self.score = 0
        self.timer = 0
        self.shift_progress = 0
        self.carrying = None
        self._gen_level()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.shift_active = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self._pickup_drop()

    def _pickup_drop(self):
        if self.carrying:
            # Check if near matching target
            for tz in self.target_zones:
                dist = math.hypot(self.forklift_x - tz["x"], self.forklift_y - tz["y"])
                if dist < 40 and tz["color"] == self.carrying["color"] and not tz["filled"]:
                    tz["filled"] = True
                    self.score += 1
                    state.add_notification(f"📦 Pallet delivered! Score: {self.score}")
                    self.carrying = None
                    # Check level complete
                    if all(tz["filled"] for tz in self.target_zones):
                        perf = 1.0
                        pay = state.work_shift(perf, track_race=True)
                        state.add_notification(f"🏪 All pallets delivered! Earned: ${pay:.2f}")
                        state.promote()
                        state.save()
                        self.shift_active = False
                    return
            # Drop anywhere
            self.carrying["x"] = self.forklift_x
            self.carrying["y"] = self.forklift_y - 30
            self.carrying = None
        else:
            # Try to pick up nearest pallet
            for p in self.pallets:
                if p["delivered"]: continue
                dist = math.hypot(self.forklift_x - p["x"], self.forklift_y - p["y"])
                if dist < 40:
                    self.carrying = p
                    break

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # diff-scaled
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += 1
        if dx != 0 or dy != 0:
            mag = math.sqrt(dx*dx + dy*dy)
            dx, dy = dx/mag, dy/mag
        self.forklift_x += dx * self.speed * dt
        self.forklift_y += dy * self.speed * dt
        self.forklift_x = max(150, min(SCREEN_W-150, self.forklift_x))
        self.forklift_y = max(120, min(SCREEN_H-120, self.forklift_y))
        if self.carrying:
            self.carrying["x"] = self.forklift_x
            self.carrying["y"] = self.forklift_y - 35
        if self.shift_progress >= 100:
            perf = max(0.2, self.score / 4)
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"🏭 Shift complete! Score: {self.score} | Earned: ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🏪 {self.career.title} — Warehouse Operations", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Shelving / aisles
        for sx in range(170, SCREEN_W-200, 120):
            pygame.draw.rect(screen, C.SURFACE2, (sx, 120, 8, SCREEN_H-280), border_radius=4)
            pygame.draw.rect(screen, C.SURFACE2, (sx+108, 120, 8, SCREEN_H-280), border_radius=4)
        
        # Target zones
        for tz in self.target_zones:
            c = tz["color"] if not tz["filled"] else C.DIM
            alpha = 100 if not tz["filled"] else 30
            pygame.draw.rect(screen, (*c, alpha), (tz["x"]-35, tz["y"]-35, 70, 70), 4, border_radius=8)
            if tz["filled"]:
                pygame.draw.rect(screen, (*C.GREEN, 60), (tz["x"]-35, tz["y"]-35, 70, 70), border_radius=8)
                txt = _get_font(18).render("✓", True, C.GREEN)
                screen.blit(txt, txt.get_rect(center=(tz["x"], tz["y"])))
        
        # Pallets
        for p in self.pallets:
            if p == self.carrying or p["delivered"]: continue
            pygame.draw.rect(screen, p["color"], (p["x"]-22, p["y"]-22, 44, 44), border_radius=4)
            pygame.draw.rect(screen, C.BORDER, (p["x"]-22, p["y"]-22, 44, 44), 2, border_radius=4)
        
        # Forklift (player)
        fl_color = C.ACCENT if self.carrying else C.ORANGE
        # Body
        pygame.draw.rect(screen, fl_color, (self.forklift_x-25, self.forklift_y-18, 50, 36), border_radius=6)
        # Forks
        for offset in [-14, 14]:
            pygame.draw.rect(screen, C.STEEL, (self.forklift_x-40, self.forklift_y-6+offset, 16, 6), border_radius=2)
        # Wheels
        for wx, wy in [(-18, -20), (18, -20), (-18, 20), (18, 20)]:
            pygame.draw.circle(screen, (30,30,30), (self.forklift_x+wx, self.forklift_y+wy), 7)
            pygame.draw.circle(screen, C.DIM, (self.forklift_x+wx, self.forklift_y+wy), 4)
        
        # Carried pallet
        if self.carrying:
            pygame.draw.rect(screen, self.carrying["color"], 
                           (self.forklift_x-22, self.forklift_y-57, 44, 44), border_radius=4)
            pygame.draw.rect(screen, C.WHITE, 
                           (self.forklift_x-22, self.forklift_y-57, 44, 44), 2, border_radius=4)
            Label(self.forklift_x, self.forklift_y-70, "▲ CARRYING", C.WHITE, font_size=12, center=True).draw(screen)
        
        # Controls
        Label(SCREEN_W//2-420, 120, f"Delivered: {self.score}/4 | Progress: {self.shift_progress:.0f}%", C.WHITE, font_size=16).draw(screen)
        ProgressBar(SCREEN_W//2-420, 142, 400, 12, self.shift_progress/100, C.ACCENT).draw(screen)
        Label(SCREEN_W//2-420, 530, "🕹 Arrow Keys: Move | SPACE: Pickup/Drop", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "🏪 InstaBuilt Warehouse", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W//2-50, 10, f"Day {state.day}", C.ACCENT, font_size=16).draw(screen)
        Label(SCREEN_W-200, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)

# ═══════════════════════════════════════════════
# TRUCK DRIVER — Delivery Route
# ═══════════════════════════════════════════════
class DeliveryRouteScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.routes = [
            {"name": "Factory → Site A (Riverside)", "dist": 45, "reward": 200, "time_limit": 35},
            {"name": "Warehouse → Site C (School)", "dist": 30, "reward": 150, "time_limit": 25},
            {"name": "Factory → Site D (Hospital)", "dist": 55, "reward": 250, "time_limit": 40},
            {"name": "Warehouse → Site E (Mall)", "dist": 40, "reward": 180, "time_limit": 30},
        ]
        self.current_route = None
        self.route_progress = 0
        self.hazards = []           # active hazards
        self.hazard_timer = 0
        self.player_lane = 2
        self.score = 0
        self.shift_active = False
        self.timer = 0
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.route_btns = []
        for i, route in enumerate(self.routes):
            y = 130 + i * 90
            self.route_btns.append(Button(SCREEN_W//2-300, y, 600, 75, 
                f"🚛 {route['name']} — ${route['reward']} — {route['dist']}mi",
                C.SURFACE2, callback=lambda r=route: self._start_route(r)))

    def _start_route(self, route):
        self.current_route = route
        self.route_progress = 0
        self.shift_active = True
        self.timer = 0
        self.hazards = []
        self.hazard_timer = 0
        self.player_lane = 2
        self.score = 0

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            for b in self.route_btns:
                b.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif event.key in [pygame.K_LEFT, pygame.K_a] and self.player_lane > 0:
                self.player_lane -= 1
            elif event.key in [pygame.K_RIGHT, pygame.K_d] and self.player_lane < 4:
                self.player_lane += 1

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.route_progress = min(100, (self.timer / self.current_route["time_limit"]) * 100)
        
        # Spawn hazards — slower, more spaced out
        self.hazard_timer += dt
        if self.hazard_timer > 1.0 + random.random() * 1.2:
            self.hazard_timer = 0
            h_lane = random.randint(0, 4)
            self.hazards.append({
                "lane": h_lane, "y": 560, 
                "type": random.choice(["cone", "debris", "slow_vehicle"]),
                "speed": 80 + random.random() * 80,
            })
        
        # Move hazards
        for h in self.hazards[:]:
            h["y"] -= h["speed"] * dt
            # Collision check — more forgiving
            if abs(h["lane"] - self.player_lane) < 0.6 and 455 < h["y"] < 500:
                self.score -= 3
                state.add_notification("⚠ Watch the road!")
                self.hazards.remove(h)
                continue
            if h["y"] < 40:
                self.hazards.remove(h)
        
        if self.route_progress >= 100:
            perf = max(0.3, 1.0 + self.score * 0.02)
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"🏭 Shift complete! Score: {self.score} | Earned: ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🚛 {self.career.title} — Delivery Routes", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        if not self.shift_active:
            Label(SCREEN_W//2, 110, "Select a delivery route:", C.DIM, font_size=16, center=True).draw(screen)
            for b in self.route_btns:
                b.draw(screen)
            self.back_btn.draw(screen)
            return

        # Road
        road_y = 450
        pygame.draw.rect(screen, (50, 55, 60), (150, road_y-20, SCREEN_W-400, 160))
        # Lane markings
        for lane_x in range(190, SCREEN_W-250, 100):
            for dy in range(0, 140, 20):
                pygame.draw.rect(screen, (100, 100, 100), (lane_x, road_y+dy, 60, 6))
        
        # Player truck
        tx = 190 + self.player_lane * 100
        # Truck body
        pygame.draw.rect(screen, C.ACCENT, (tx-35, road_y+10, 70, 50), border_radius=6)
        # Cabin
        pygame.draw.rect(screen, (40, 80, 160), (tx-30, road_y+45, 30, 30), border_radius=4)
        # Trailer
        pygame.draw.rect(screen, C.STEEL, (tx-5, road_y+12, 55, 44), border_radius=3)
        # Wheels
        for wx, wy in [(tx-25, road_y+15), (tx+20, road_y+15), (tx-25, road_y+48), (tx+20, road_y+48)]:
            pygame.draw.circle(screen, (20,20,20), (wx, wy), 8)
        
        # Hazards
        for h in self.hazards:
            hx = 190 + h["lane"] * 100
            if h["type"] == "cone":
                pygame.draw.polygon(screen, C.ORANGE, [(hx, h["y"]), (hx-10, h["y"]+25), (hx+10, h["y"]+25)])
            elif h["type"] == "debris":
                pygame.draw.rect(screen, C.RED, (hx-15, h["y"]-8, 30, 16), border_radius=3)
            else:
                pygame.draw.rect(screen, C.DIM, (hx-22, h["y"]-12, 44, 24), border_radius=4)
        
        # Progress
        Label(SCREEN_W//2-420, 120, f"Route: {self.current_route['name']}", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W//2-420, 145, f"Progress: {self.route_progress:.0f}% | Score: {self.score}", 
              C.WHITE if self.route_progress < 100 else C.GREEN, font_size=14).draw(screen)
        ProgressBar(SCREEN_W//2-420, 168, 400, 14, self.route_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2-420, 530, "← → or A/D: Change lanes | Avoid hazards!", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "🚛 Delivery Operations", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W//2-50, 10, f"Day {state.day}", C.ACCENT, font_size=16).draw(screen)
        Label(SCREEN_W-200, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)
