"""Career gameplay Part 3 — electrician, sales, marketing, HR, engineer, architect, PM, CEO."""
import pygame
import math
import random
from ..constants import *
from ..state import state
from ..ui.components import Button, Panel, Label, ProgressBar, _get_font
from .bg import get_minigame_bg

# ═══════════════════════════════════════════════
# ELECTRICIAN — Circuit Puzzle
# ═══════════════════════════════════════════════
class CircuitPuzzleScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.nodes = []
        self.wires = []
        self.drawing = False
        self.start_node = None
        self.powered_nodes = set()
        self.circuits_complete = 0
        self.target_circuits = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._gen_circuit()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Wiring", C.GREEN,
                               callback=self._start_shift)

    def _gen_circuit(self):
        self.nodes = []
        self.wires = []
        self.powered_nodes = set()
        # Generate power source and outlets
        cx, cy = SCREEN_W//2, SCREEN_H//2
        self.nodes = [
            {"id": 0, "x": cx-300, "y": cy-120, "type": "source", "color": C.RED, "label": "🔌"},
            {"id": 1, "x": cx-300, "y": cy-30, "type": "outlet", "color": C.DIM, "label": "💡"},
            {"id": 2, "x": cx-300, "y": cy+60, "type": "outlet", "color": C.DIM, "label": "💡"},
            {"id": 3, "x": cx+200, "y": cy-120, "type": "outlet", "color": C.DIM, "label": "🔌"},
            {"id": 4, "x": cx+200, "y": cy-30, "type": "switch", "color": C.DIM, "label": "🔘"},
            {"id": 5, "x": cx+200, "y": cy+60, "type": "outlet", "color": C.DIM, "label": "💡"},
            {"id": 6, "x": cx-30, "y": cy-75, "type": "junction", "color": C.SURFACE2, "label": "⊙"},
            {"id": 7, "x": cx-30, "y": cy+60, "type": "outlet", "color": C.DIM, "label": "💡"},
        ]
        self.powered_nodes.add(0)  # source is always powered
        self.target_circuits = sum(1 for n in self.nodes if n["type"] == "outlet")

    def _start_shift(self):
        self.shift_active = True
        self.wires = []
        self.circuits_complete = 0
        self.timer = 0
        self.shift_progress = 0
        self._gen_circuit()

    def _propagate_power(self):
        """BFS from source to power nodes along wires."""
        self.powered_nodes = {0}  # source always powered
        # Build adjacency
        adj = {n["id"]: [] for n in self.nodes}
        for w in self.wires:
            adj[w[0]].append(w[1])
            adj[w[1]].append(w[0])
        # BFS from source
        q = [0]
        visited = {0}
        while q:
            cur = q.pop(0)
            for nbr in adj[cur]:
                if nbr not in visited:
                    visited.add(nbr)
                    self.powered_nodes.add(nbr)
                    q.append(nbr)
        # Count powered outlets
        self.circuits_complete = sum(
            1 for n in self.nodes 
            if n["type"] == "outlet" and n["id"] in self.powered_nodes
        )

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.shift_active = False
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Find nearest node
            mx, my = event.pos
            for node in self.nodes:
                if math.hypot(mx - node["x"], my - node["y"]) < 25:
                    self.drawing = True
                    self.start_node = node["id"]
                    break
        
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.drawing:
                mx, my = event.pos
                for node in self.nodes:
                    if node["id"] != self.start_node and math.hypot(mx - node["x"], my - node["y"]) < 25:
                        # Add wire (toggle)
                        wire = tuple(sorted([self.start_node, node["id"]]))
                        if wire in self.wires:
                            self.wires.remove(wire)
                        else:
                            self.wires.append(wire)
                        self._propagate_power()
                        break
                self.drawing = False
                self.start_node = None
                # Check if all outlets powered
                if self.circuits_complete >= self.target_circuits:
                    perf = 1.0
                    pay = state.work_shift(perf, track_race=True)
                    state.add_notification(f"⚡ All circuits powered! Earned: ${pay:.2f}")
                    state.promote()
                    state.save()
                    self._gen_circuit()

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # diff-scaled
        if self.shift_progress >= 100:
            perf = max(0.2, self.circuits_complete / max(self.target_circuits, 1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"⚡ Shift over! Circuits: {self.circuits_complete}/{self.target_circuits} | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"⚡ {self.career.title} — Wiring Panel", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Draw wires
        for wire in self.wires:
            n1 = next(n for n in self.nodes if n["id"] == wire[0])
            n2 = next(n for n in self.nodes if n["id"] == wire[1])
            powered = wire[0] in self.powered_nodes or wire[1] in self.powered_nodes
            c = C.YELLOW if powered else C.DIM
            w = 3 if powered else 2
            pygame.draw.line(screen, c, (n1["x"], n1["y"]), (n2["x"], n2["y"]), w)
        
        # Draw nodes
        for node in self.nodes:
            powered = node["id"] in self.powered_nodes
            r = 22
            nc = node["color"]
            if powered and node["type"] in ("outlet", "switch"):
                nc = C.GREEN
            pygame.draw.circle(screen, nc, (node["x"], node["y"]), r)
            pygame.draw.circle(screen, C.BORDER, (node["x"], node["y"]), r, 2)
            # Label
            lb = _get_font(16).render(node["label"], True, C.WHITE)
            screen.blit(lb, lb.get_rect(center=(node["x"], node["y"])))
        
        # Drawing preview
        if self.drawing and self.start_node is not None:
            mx, my = pygame.mouse.get_pos()
            sn = next(n for n in self.nodes if n["id"] == self.start_node)
            pygame.draw.line(screen, C.ACCENT, (sn["x"], sn["y"]), (mx, my), 2)

        Label(SCREEN_W//2-420, 120, f"Circuits: {self.circuits_complete}/{self.target_circuits} | Shift: {self.shift_progress:.0f}%",
              C.WHITE, font_size=16).draw(screen)
        ProgressBar(SCREEN_W//2-420, 142, 400, 12, self.shift_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2-420, 530, "🖱 Click nodes to connect wires | Power all outlets (💡)", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, f"⚡ Electrical Room", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


# ═══════════════════════════════════════════════
# SALES REPRESENTATIVE — Negotiation
# ═══════════════════════════════════════════════
class SalesNegotiationScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.clients = []
        self.current_client = None
        self.conversation_log = []
        self.trust_meter = 50
        self.budget = 0
        self.price_offered = 0
        self.price_accepted = 0
        self.deal_stage = "intro"
        self.deals_closed = 0
        self.total_commission = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self.options = []
        self._gen_clients()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Sales", C.GREEN,
                               callback=self._start_shift)

    def _gen_clients(self):
        self.clients = []
        names = ["Riverside Dev Co", "CityLine Builders", "Greenfield LLC", "Summit Properties",
                 "Atlas Construction", "Pinnacle Housing", "Metro Developers", "Suncoast Realty"]
        for name in random.sample(names, 4):
            self.clients.append({
                "name": name,
                "budget": random.randint(50000, 500000),
                "patience": random.randint(3, 7),
                "toughness": random.uniform(0.3, 0.8),
                "dealt": False,
            })

    def _start_shift(self):
        self.shift_active = True
        self.deals_closed = 0
        self.total_commission = 0
        self.timer = 0
        self.shift_progress = 0
        self._gen_clients()
        self._next_client()

    def _next_client(self):
        remaining = [c for c in self.clients if not c["dealt"]]
        if not remaining:
            perf = max(0.3, self.deals_closed / len(self.clients))
            pay = state.work_shift(perf, track_race=True) + self.total_commission
            state.player.balance += self.total_commission
            state.add_notification(f"💼 All clients met! Deals: {self.deals_closed}/{len(self.clients)} | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False
            return
        self.current_client = remaining[0]
        self.trust_meter = 50
        self.deal_stage = "intro"
        self.conversation_log = []
        self.price_offered = self.current_client["budget"] * random.uniform(0.7, 1.3)
        self._update_options()

    def _update_options(self):
        if self.deal_stage == "intro":
            self.options = [
                ("Warm greeting & company intro", "greet_warm", +8),
                ("Direct: ask about their project", "ask_direct", +3),
                ("Name-drop a past client", "namedrop", +5),
                ("Comment on the weather", "weather", -2),
            ]
        elif self.deal_stage == "pitch":
            self.options = [
                ("Showcase flagship modular system", "pitch_flagship", +10),
                ("Focus on cost savings", "pitch_cost", +7),
                ("Emphasize speed of construction", "pitch_speed", +8),
                ("Talk about sustainability", "pitch_green", +6),
            ]
        elif self.deal_stage == "negotiate":
            self.options = [
                (f"Offer: ${self.price_offered:,.0f} (market rate)", "offer_market", -5),
                (f"Offer: ${self.price_offered*0.85:,.0f} (discount)", "offer_discount", +10),
                (f"Offer: ${self.price_offered*0.75:,.0f} (aggressive)", "offer_low", +15),
                ("Ask what their budget is", "ask_budget", +2),
            ]
        elif self.deal_stage == "close":
            self.options = [
                ("Ask for the sale directly", "close_direct", 0),
                ("Offer limited-time discount", "close_urgency", +5),
                ("Propose next steps meeting", "close_next", +3),
                ("Thank them and follow up", "close_polite", +2),
            ]

    def _choose_option(self, idx):
        option = self.options[idx]
        self.conversation_log.append(f"You: {option[0]}")
        self.trust_meter += option[2]
        self.trust_meter = max(0, min(100, self.trust_meter))
        
        # Client response
        responses = {
            "greet_warm": "Client: Nice to meet you! We've heard great things about InstaBuilt.",
            "pitch_flagship": "Client: Impressive product line. Tell me more about the structural warranty.",
            "offer_discount": "Client: That's competitive. We might have a deal...",
            "close_direct": "Client: You know what? Let's do it. Send over the contract.",
            "close_urgency": "Client: A discount? On the spot? Deal!",
        }
        resp = responses.get(option[1], f"Client: Interesting... ({self.trust_meter:.0f}% trust)")
        if self.trust_meter > 75 and option[1].startswith("close_"):
            resp = f"Client: We're in! Deal closed at ${self.price_offered:,.0f}!"
            self.current_client["dealt"] = True
            self.deals_closed += 1
            commission = self.price_offered * 0.05
            self.total_commission += commission
            state.add_notification(f"💼 DEAL CLOSED: {self.current_client['name']} — +${commission:,.0f} commission!")
            
        self.conversation_log.append(resp)
        
        # Progress stages
        if self.deal_stage == "intro" and self.trust_meter > 30:
            self.deal_stage = "pitch"
        elif self.deal_stage == "pitch" and self.trust_meter > 55:
            self.deal_stage = "negotiate"
        elif self.deal_stage == "negotiate" and self.trust_meter > 70:
            self.deal_stage = "close"
        
        # Check if client lost patience
        if len(self.conversation_log) > self.current_client["patience"] * 3:
            self.conversation_log.append("Client: I need to think about it. We'll be in touch.")
            self.current_client["dealt"] = True
            self._next_client()
            return

        self._update_options()
        if self.current_client["dealt"]:
            self._next_client()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif pygame.K_1 <= event.key <= pygame.K_4:
                idx = event.key - pygame.K_1
                if idx < len(self.options):
                    self._choose_option(idx)

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # diff-scaled
        if self.shift_progress >= 100:
            perf = max(0.2, self.deals_closed / max(len(self.clients), 1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"💼 Sales shift done! {self.deals_closed} deals | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"💼 {self.career.title} — Sales Floor", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        if not self.shift_active:
            self.work_btn.draw(screen)
            self.back_btn.draw(screen)
            return

        # Client info panel
        if self.current_client:
            client = self.current_client
            # Client card
            px = SCREEN_W//2 - 400
            pygame.draw.rect(screen, C.SURFACE2, (px, 100, 350, 180), border_radius=10)
            Label(px+15, 110, f"🏢 {client['name']}", C.WHITE, font_size=20, bold=True).draw(screen)
            Label(px+15, 140, f"Budget: ~${client['budget']:,}", C.DIM, font_size=14).draw(screen)
            Label(px+15, 162, f"Patience: {'█' * client['patience']}{'░' * (7-client['patience'])}", 
                  C.YELLOW, font_size=14).draw(screen)
            Label(px+15, 184, f"Stage: {self.deal_stage.upper()}", C.ACCENT, font_size=16, bold=True).draw(screen)
            
            # Trust meter
            Label(px+15, 210, f"Trust: {self.trust_meter:.0f}%", C.GREEN, font_size=14).draw(screen)
            trust_bar = ProgressBar(px+15, 230, 320, 14, self.trust_meter/100, 
                                    C.GREEN if self.trust_meter > 50 else C.YELLOW)
            trust_bar.draw(screen)
            
            # Deal value
            if self.deal_stage in ("negotiate", "close"):
                Label(px+15, 255, f"Offering: ${self.price_offered:,.0f}", C.GREEN, font_size=15, bold=True).draw(screen)
        else:
            Label(SCREEN_W//2, 160, "All clients met! Great work!", C.GREEN, font_size=20, center=True).draw(screen)

        # Conversation log
        log_x = SCREEN_W//2 + 10
        Label(log_x, 110, "Conversation:", C.DIM, font_size=14).draw(screen)
        for i, line in enumerate(self.conversation_log[-8:]):
            c = C.WHITE if "You:" in line else C.STEEL
            if "DEAL CLOSED" in line or "deal!" in line.lower():
                c = C.GREEN
            Label(log_x, 135 + i*22, line[:55], c, font_size=13).draw(screen)

        # Options
        if self.options:
            Label(SCREEN_W//2-420, 470, "Choose your response:", C.ACCENT, font_size=16).draw(screen)
            for i, opt in enumerate(self.options):
                y = 500 + i*38
                key_label = f"[{i+1}]"
                pygame.draw.rect(screen, C.SURFACE2, (SCREEN_W//2-420, y-2, 700, 34), border_radius=6)
                Label(SCREEN_W//2-410, y+4, key_label, C.ACCENT, font_size=14, bold=True).draw(screen)
                effect = opt[2]
                ec = C.GREEN if effect > 0 else C.RED if effect < 0 else C.DIM
                Label(SCREEN_W//2-370, y+4, opt[0], C.TEXT, font_size=14).draw(screen)
                Label(SCREEN_W//2+250, y+4, f"{'+' if effect>=0 else ''}{effect} trust", ec, font_size=13).draw(screen)

        # Deals counter
        Label(SCREEN_W//2-420, 640, f"Deals: {self.deals_closed}/{len(self.clients)} | Commission: ${self.total_commission:,.0f}",
              C.GREEN, font_size=16).draw(screen)
        
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "💼 InstaBuilt HQ — Sales Department", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


# ═══════════════════════════════════════════════
# MARKETING SPECIALIST — Campaign Manager
# ═══════════════════════════════════════════════
class CampaignManagerScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.channels = {
            "social_media": {"name": "Social Media", "cost": 2000, "reach": 500, "conversion": 0.02, "active": False},
            "billboard": {"name": "Billboards", "cost": 5000, "reach": 2000, "conversion": 0.01, "active": False},
            "online_ads": {"name": "Online Ads", "cost": 3000, "reach": 800, "conversion": 0.03, "active": False},
            "trade_show": {"name": "Trade Shows", "cost": 8000, "reach": 3000, "conversion": 0.04, "active": False},
            "email_campaign": {"name": "Email Campaign", "cost": 1000, "reach": 300, "conversion": 0.05, "active": False},
            "print_media": {"name": "Print Media", "cost": 4000, "reach": 1500, "conversion": 0.015, "active": False},
        }
        self.budget = 15000
        self.leads_generated = 0
        self.campaigns_run = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Plan Campaigns", C.GREEN,
                               callback=self._start_shift)

    def _start_shift(self):
        self.shift_active = True
        self.budget = 15000 + state.player.level * 2000
        self.leads_generated = 0
        self.campaigns_run = 0
        self.timer = 0
        self.shift_progress = 0
        for ch in self.channels.values():
            ch["active"] = False

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif event.key == pygame.K_SPACE:
                self._launch_campaigns()
            elif pygame.K_1 <= event.key <= pygame.K_6:
                idx = event.key - pygame.K_1
                keys = list(self.channels.keys())
                if idx < len(keys):
                    ch = self.channels[keys[idx]]
                    if not ch["active"] and self.budget >= ch["cost"]:
                        ch["active"] = True
                        self.budget -= ch["cost"]
                    elif ch["active"]:
                        ch["active"] = False
                        self.budget += ch["cost"]

    def _launch_campaigns(self):
        active = [ch for ch in self.channels.values() if ch["active"]]
        if not active:
            state.add_notification("📊 Select at least one channel!")
            return
        total_leads = 0
        for ch in active:
            leads = int(ch["reach"] * ch["conversion"] * random.uniform(0.8, 1.2))
            total_leads += leads
            ch["active"] = False
        self.leads_generated += total_leads
        self.campaigns_run += 1
        # Refill budget a bit
        self.budget += 5000
        state.add_notification(f"📊 Campaign launched! Generated {total_leads} leads!")
        if self.leads_generated >= 100:
            perf = min(1.0, self.leads_generated / 200)
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"📊 Target hit! {self.leads_generated} leads | Earned: ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # diff-scaled
        if self.shift_progress >= 100:
            perf = max(0.2, self.leads_generated / 100)
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"📊 Marketing done! {self.leads_generated} leads | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"📊 {self.career.title} — Marketing Dashboard", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        if not self.shift_active:
            self.work_btn.draw(screen)
            self.back_btn.draw(screen)
            return
        
        # Budget
        Label(SCREEN_W//2-400, 100, f"💰 Budget: ${self.budget:,.0f}", C.GREEN, font_size=20, bold=True).draw(screen)
        Label(SCREEN_W//2-400, 125, f"📈 Leads Generated: {self.leads_generated}/100", C.ACCENT, font_size=16).draw(screen)
        
        # Channels
        cx = SCREEN_W//2
        keys = list(self.channels.keys())
        for i, (key, ch) in enumerate(self.channels.items()):
            col = i % 3
            row = i // 3
            x = cx - 320 + col * 230
            y = 160 + row * 180
            is_active = ch["active"]
            bg = C.ACCENT if is_active else C.SURFACE2
            pygame.draw.rect(screen, bg, (x, y, 210, 160), border_radius=10)
            pygame.draw.rect(screen, C.BORDER, (x, y, 210, 160), 2, border_radius=10)
            Label(x+105, y+25, ch["name"], C.WHITE, font_size=16, bold=True, center=True).draw(screen)
            Label(x+105, y+52, f"Cost: ${ch['cost']:,}", C.YELLOW if is_active else C.DIM, font_size=14, center=True).draw(screen)
            Label(x+105, y+74, f"Reach: {ch['reach']:,}", C.DIM, font_size=13, center=True).draw(screen)
            Label(x+105, y+94, f"Conversion: {ch['conversion']*100:.1f}%", C.DIM, font_size=13, center=True).draw(screen)
            Label(x+105, y+118, f"ACTIVE" if is_active else f"Press [{i+1}]", 
                  C.GREEN if is_active else C.ACCENT, font_size=14, bold=True, center=True).draw(screen)

        Label(SCREEN_W//2, 520, "Press 1-6 to toggle channels | SPACE to launch campaign",
              C.DIM, font_size=15, center=True).draw(screen)
        ProgressBar(SCREEN_W//2-200, 550, 400, 12, self.shift_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2, 570, f"Shift: {self.shift_progress:.0f}%", C.DIM, font_size=13, center=True).draw(screen)
        
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "📊 Marketing Department", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


# ═══════════════════════════════════════════════
# HR MANAGER, ENGINEER, ARCHITECT, PM, CEO — SIMPLIFIED
# ═══════════════════════════════════════════════

class PeopleManagementScreen:
    """HR Manager — employee management cards."""
    def __init__(self, game, career):
        self.game = game; self.career = career
        self.employees = []
        self.resolved = 0
        self.shift_active = False; self.shift_progress = 0; self.timer = 0
        self._gen_employees()
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start HR Day", C.GREEN,
                               callback=self._start_shift)

    def _gen_employees(self):
        names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace"]
        issues = ["Requesting raise", "Conflict with coworker", "Benefits question", 
                   "Training request", "Performance review", "Schedule change"]
        self.employees = []
        for _ in range(4):
            self.employees.append({
                "name": random.choice(names), "issue": random.choice(issues),
                "mood": random.randint(30, 80), "resolved": False,
            })

    def _start_shift(self):
        self.shift_active = True; self.resolved = 0; self.timer = 0; self.shift_progress = 0
        self._gen_employees()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active: self.work_btn.handle_event(event); return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.shift_active = False
            elif pygame.K_1 <= event.key <= pygame.K_4:
                idx = event.key - pygame.K_1
                if idx < len(self.employees) and not self.employees[idx]["resolved"]:
                    self.employees[idx]["resolved"] = True
                    self.employees[idx]["mood"] = min(100, self.employees[idx]["mood"] + 40)
                    self.resolved += 1
                    state.add_notification(f"👥 Resolved: {self.employees[idx]['name']}'s issue!")
                    if self.resolved >= len(self.employees):
                        pay = state.work_shift(1.0, track_race=True)
                        state.add_notification(f"👥 All issues resolved! ${pay:.2f}")
                        state.promote(); state.save(); self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt; self.shift_progress = min(100, self.timer/state.get_shift_time()*100)
        if self.shift_progress >= 100:
            perf = max(0.2, self.resolved/max(len(self.employees),1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"👥 HR day done! Resolved: {self.resolved} | ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def draw(self, screen):
        bg = get_minigame_bg(self.game.w, self.game.h) if hasattr(self, "game") and self.game else None
        screen.blit(bg, (0,0)) if bg else screen.fill(C.BG); self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"👥 {self.career.title} — HR Office", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        if not self.shift_active: self.work_btn.draw(screen); self.back_btn.draw(screen); return
        for i, emp in enumerate(self.employees):
            y = 120 + i*120
            bg = C.GREEN if emp["resolved"] else C.SURFACE2
            pygame.draw.rect(screen, bg, (SCREEN_W//2-380, y, 760, 100), border_radius=10)
            Label(SCREEN_W//2-360, y+12, f"👤 {emp['name']}", C.WHITE, font_size=18, bold=True).draw(screen)
            Label(SCREEN_W//2-360, y+40, f"Issue: {emp['issue']}", C.DIM, font_size=14).draw(screen)
            mood_c = C.GREEN if emp["mood"] > 60 else C.YELLOW if emp["mood"] > 30 else C.RED
            Label(SCREEN_W//2+150, y+12, f"Mood: {emp['mood']}", mood_c, font_size=14).draw(screen)
            if emp["resolved"]:
                Label(SCREEN_W//2+300, y+40, "✓ RESOLVED", C.GREEN, font_size=16, bold=True).draw(screen)
            else:
                Label(SCREEN_W//2+280, y+40, f"Press [{i+1}] to resolve", C.ACCENT, font_size=13).draw(screen)
        Label(SCREEN_W//2, 610, f"Resolved: {self.resolved}/{len(self.employees)}", C.GREEN, font_size=16, center=True).draw(screen)
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "👥 HR Department", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


class EngineeringDesignScreen:
    """Engineer — load calculation challenge."""
    def __init__(self, game, career):
        self.game = game; self.career = career
        self.beam_strength = 50; self.load = 0; self.max_load = 100
        self.calculations = 0; self.shift_active = False; self.shift_progress = 0; self.timer = 0
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Design", C.GREEN,
                               callback=self._start_shift)

    def _start_shift(self):
        self.shift_active = True; self.calculations = 0; self.load = 0
        self.timer = 0; self.shift_progress = 0; self.beam_strength = 40 + state.player.level * 5

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active: self.work_btn.handle_event(event); return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.shift_active = False
            elif event.key == pygame.K_SPACE:
                # Add load - player must release before it breaks
                self.load += random.randint(3, 12)
                if self.load >= self.beam_strength:
                    state.add_notification("💥 Beam failure! Overloaded!")
                    self.load = 0
                else:
                    self.calculations += 1
                    state.add_notification(f"⚙️ Load: {self.load}/{self.beam_strength} — Safe!")
                if self.calculations >= 5:
                    pay = state.work_shift(0.8, track_race=True)
                    state.add_notification(f"⚙️ Design checks complete! ${pay:.2f}")
                    state.promote(); state.save(); self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt; self.shift_progress = min(100, self.timer/state.get_shift_time()*100)
        if self.shift_progress >= 100:
            pay = state.work_shift(max(0.3, self.calculations/5), track_race=True)
            state.add_notification(f"⚙️ Engineering shift done! ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def draw(self, screen):
        bg = get_minigame_bg(self.game.w, self.game.h) if hasattr(self, "game") and self.game else None
        screen.blit(bg, (0,0)) if bg else screen.fill(C.BG); self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"⚙️ {self.career.title} — Structural Lab", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        if not self.shift_active: self.work_btn.draw(screen); self.back_btn.draw(screen); return
        # Beam visualization
        bx, by = SCREEN_W//2-200, 300
        stress = self.load / max(self.beam_strength, 1)
        c = C.GREEN if stress < 0.5 else C.YELLOW if stress < 0.8 else C.RED
        pygame.draw.rect(screen, C.STEEL, (bx, by, 400, 30), border_radius=4)
        # Stress fill
        fill_w = int(400 * stress)
        pygame.draw.rect(screen, c, (bx, by, fill_w, 30), border_radius=4)
        pygame.draw.rect(screen, C.BORDER, (bx, by, 400, 30), 2, border_radius=4)
        Label(SCREEN_W//2, by-25, f"Load: {self.load} / {self.beam_strength} kN", C.WHITE, font_size=18, center=True).draw(screen)
        Label(SCREEN_W//2, by+45, f"Calcs completed: {self.calculations}/5", C.ACCENT, font_size=16, center=True).draw(screen)
        Label(SCREEN_W//2, 450, "SPACE: Apply load increment | Don't overload!", C.DIM, font_size=15, center=True).draw(screen)
        Label(SCREEN_W//2, 475, f"Strength rating: {self.beam_strength} kN", C.STEEL, font_size=14, center=True).draw(screen)
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "⚙️ Engineering Department", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


class DesignStudioScreen:
    """Architect — style matching game."""
    def __init__(self, game, career):
        self.game = game; self.career = career
        self.styles = ["Modern", "Industrial", "Minimalist", "Traditional", "Sustainable"]
        self.target_style = ""; self.options = []; self.selected = -1
        self.designs_complete = 0; self.shift_active = False; self.shift_progress = 0; self.timer = 0
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Designing", C.GREEN,
                               callback=self._start_shift)

    def _start_shift(self):
        self.shift_active = True; self.designs_complete = 0
        self.timer = 0; self.shift_progress = 0; self._new_design()

    def _new_design(self):
        self.target_style = random.choice(self.styles)
        # Generate 4 options (one correct)
        others = random.sample([s for s in self.styles if s != self.target_style], 3)
        self.options = others + [self.target_style]
        random.shuffle(self.options)
        self.selected = -1

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active: self.work_btn.handle_event(event); return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.shift_active = False
            elif pygame.K_1 <= event.key <= pygame.K_4:
                idx = event.key - pygame.K_1
                if idx < len(self.options):
                    self.selected = idx
                    if self.options[idx] == self.target_style:
                        self.designs_complete += 1
                        state.add_notification(f"🎨 Perfect match! {self.target_style} style selected!")
                    else:
                        state.add_notification(f"🎨 Client wanted {self.target_style}, not {self.options[idx]}")
                    if self.designs_complete >= 4:
                        pay = state.work_shift(1.0, track_race=True)
                        state.add_notification(f"🎨 All designs approved! ${pay:.2f}")
                        state.promote(); state.save(); self.shift_active = False
                    else:
                        self._new_design()

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt; self.shift_progress = min(100, self.timer/state.get_shift_time()*100)
        if self.shift_progress >= 100:
            pay = state.work_shift(max(0.2, self.designs_complete/4), track_race=True)
            state.add_notification(f"🎨 Design session done! ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def draw(self, screen):
        bg = get_minigame_bg(self.game.w, self.game.h) if hasattr(self, "game") and self.game else None
        screen.blit(bg, (0,0)) if bg else screen.fill(C.BG); self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🎨 {self.career.title} — Design Studio", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        if not self.shift_active: self.work_btn.draw(screen); self.back_btn.draw(screen); return
        Label(SCREEN_W//2, 130, f"Client wants: {self.target_style.upper()} style", C.ACCENT, font_size=26, bold=True, center=True).draw(screen)
        Label(SCREEN_W//2, 168, "Choose the matching design:", C.DIM, font_size=16, center=True).draw(screen)
        style_colors = {"Modern": C.ACCENT, "Industrial": C.STEEL, "Minimalist": C.WHITE, 
                        "Traditional": C.WOOD, "Sustainable": C.GREEN}
        for i, opt in enumerate(self.options):
            x = SCREEN_W//2 - 350 + i * 190
            y = 220
            bg = C.GREEN if self.selected == i and opt == self.target_style else \
                 C.RED if self.selected == i and opt != self.target_style else C.SURFACE2
            pygame.draw.rect(screen, bg, (x, y, 170, 200), border_radius=12)
            pygame.draw.rect(screen, style_colors.get(opt, C.BORDER), (x, y, 170, 200), 3, border_radius=12)
            Label(x+85, y+25, opt, C.WHITE, font_size=16, bold=True, center=True).draw(screen)
            # Simulated building shape
            building_colors = {"Modern": C.ACCENT, "Industrial": C.STEEL, "Minimalist": (200,200,200),
                               "Traditional": C.WOOD, "Sustainable": C.GREEN}
            bc = building_colors.get(opt, C.DIM)
            pygame.draw.rect(screen, bc, (x+35, y+60, 40, 80))
            pygame.draw.rect(screen, bc, (x+85, y+40, 40, 100))
            pygame.draw.rect(screen, bc, (x+60, y+70, 60, 70))
            Label(x+85, y+170, f"[{i+1}]", C.ACCENT, font_size=18, bold=True, center=True).draw(screen)
        Label(SCREEN_W//2, 550, f"Designs approved: {self.designs_complete}/4", C.GREEN, font_size=16, center=True).draw(screen)
        Label(SCREEN_W//2, 575, "Press 1-4 to select the matching design", C.DIM, font_size=14, center=True).draw(screen)
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "🎨 Architecture Studio", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


class ProjectManagementScreen:
    """Project Manager — resource allocation."""
    def __init__(self, game, career):
        self.game = game; self.career = career
        self.tasks = []; self.resources = 100; self.completed = 0
        self.shift_active = False; self.shift_progress = 0; self.timer = 0
        self._gen_tasks()
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Manage Projects", C.GREEN,
                               callback=self._start_shift)

    def _gen_tasks(self):
        task_names = ["Foundation Pour", "Steel Frame Assembly", "Electrical Rough-in",
                      "Plumbing Install", "Drywall", "HVAC Setup", "Window Installation",
                      "Final Inspection", "Landscaping", "Roofing"]
        self.tasks = []
        for _ in range(5):
            self.tasks.append({
                "name": random.choice(task_names), "cost": random.randint(15, 40),
                "progress": 0, "done": False,
            })

    def _start_shift(self):
        self.shift_active = True; self.completed = 0
        self.timer = 0; self.shift_progress = 0; self.resources = 100
        self._gen_tasks()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active: self.work_btn.handle_event(event); return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.shift_active = False
            elif pygame.K_1 <= event.key <= pygame.K_5:
                idx = event.key - pygame.K_1
                if idx < len(self.tasks) and not self.tasks[idx]["done"]:
                    cost = self.tasks[idx]["cost"]
                    if self.resources >= cost:
                        self.resources -= cost
                        self.tasks[idx]["progress"] += 25 + random.randint(0, 25)
                        if self.tasks[idx]["progress"] >= 100:
                            self.tasks[idx]["done"] = True
                            self.completed += 1
                            state.add_notification(f"📋 Task complete: {self.tasks[idx]['name']}!")
                        if self.completed >= len(self.tasks):
                            pay = state.work_shift(1.0, track_race=True)
                            state.add_notification(f"📋 All projects managed! ${pay:.2f}")
                            state.promote(); state.save(); self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt; self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)
        self.resources = min(100, self.resources + 3 * dt)
        if self.shift_progress >= 100:
            pay = state.work_shift(max(0.2, self.completed/max(len(self.tasks),1)), track_race=True)
            state.add_notification(f"📋 Project management done! ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def draw(self, screen):
        bg = get_minigame_bg(self.game.w, self.game.h) if hasattr(self, "game") and self.game else None
        screen.blit(bg, (0,0)) if bg else screen.fill(C.BG); self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"📋 {self.career.title} — Project Dashboard", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        if not self.shift_active: self.work_btn.draw(screen); self.back_btn.draw(screen); return
        Label(SCREEN_W//2-400, 100, f"⚡ Energy: {self.resources:.0f}/100", C.ACCENT, font_size=18).draw(screen)
        ProgressBar(SCREEN_W//2-400, 125, 350, 14, self.resources/100, C.ACCENT).draw(screen)
        for i, task in enumerate(self.tasks):
            y = 160 + i*85
            bg = C.GREEN if task["done"] else C.SURFACE2
            pygame.draw.rect(screen, bg, (SCREEN_W//2-380, y, 760, 72), border_radius=8)
            Label(SCREEN_W//2-360, y+8, f"📌 {task['name']}", C.WHITE, font_size=16, bold=True).draw(screen)
            ProgressBar(SCREEN_W//2-360, y+32, 300, 14, task["progress"]/100, C.GREEN if task["done"] else C.YELLOW).draw(screen)
            Label(SCREEN_W//2-360, y+50, f"{task['progress']:.0f}% | Cost: {task['cost']}⚡", C.DIM, font_size=12).draw(screen)
            if task["done"]:
                Label(SCREEN_W//2+300, y+25, "✓", C.GREEN, font_size=24).draw(screen)
            else:
                Label(SCREEN_W//2+280, y+25, f"[{i+1}] Allocate", C.ACCENT, font_size=14, bold=True).draw(screen)
        Label(SCREEN_W//2, 610, f"Completed: {self.completed}/{len(self.tasks)}", C.GREEN, font_size=16, center=True).draw(screen)
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "📋 Project Management Office", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)


class CompanyStrategyScreen:
    """CEO — company-wide strategy decisions."""
    def __init__(self, game, career):
        self.game = game; self.career = career
        self.decisions = []; self.decisions_made = 0
        self.shift_active = False; self.shift_progress = 0; self.timer = 0
        self._gen_decisions()
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Executive Session", C.GREEN,
                               callback=self._start_shift)

    def _gen_decisions(self):
        self.decisions = [
            {"text": "Expand factory capacity (+$500K)?", "cost": 500000, "roi": 1.3, "done": False},
            {"text": "Acquire competitor for $2M?", "cost": 2000000, "roi": 1.6, "done": False},
            {"text": "Launch new product line? (R&D $300K)", "cost": 300000, "roi": 1.2, "done": False},
            {"text": "Increase marketing budget by 50%?", "cost": 200000, "roi": 1.15, "done": False},
            {"text": "Open new regional office? ($1M)", "cost": 1000000, "roi": 1.4, "done": False},
        ]

    def _start_shift(self):
        self.shift_active = True; self.decisions_made = 0
        self.timer = 0; self.shift_progress = 0; self._gen_decisions()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active: self.work_btn.handle_event(event); return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE: self.shift_active = False
            elif event.key == pygame.K_y: self._decide(True)
            elif event.key == pygame.K_n: self._decide(False)

    def _decide(self, accept):
        pending = [d for d in self.decisions if not d["done"]]
        if not pending: return
        dec = pending[0]
        dec["done"] = True
        self.decisions_made += 1
        stats = state.player.company_stats
        if accept:
            if stats["bank_balance"] >= dec["cost"]:
                stats["bank_balance"] -= dec["cost"]
                stats["reputation"] += random.randint(3, 10)
                stats["market_share"] += random.uniform(0.5, 2)
                state.add_notification(f"🏢 Approved: {dec['text'][:40]}... ROI: {dec['roi']}x")
            else:
                state.add_notification("🏢 Not enough funds for this decision!")
        else:
            state.add_notification(f"🏢 Declined: {dec['text'][:40]}...")
        
        if self.decisions_made >= len(self.decisions):
            pay = state.work_shift(1.0, track_race=True)
            state.add_notification(f"🏢 All executive decisions made! ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt; self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)
        if self.shift_progress >= 100:
            pay = state.work_shift(self.decisions_made/max(len(self.decisions),1), track_race=True)
            state.add_notification(f"🏢 CEO session done! ${pay:.2f}")
            state.promote(); state.save(); self.shift_active = False

    def draw(self, screen):
        bg = get_minigame_bg(self.game.w, self.game.h) if hasattr(self, "game") and self.game else None
        screen.blit(bg, (0,0)) if bg else screen.fill(C.BG); self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🏢 {self.career.title} — Board Room", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        if not self.shift_active: self.work_btn.draw(screen); self.back_btn.draw(screen); return
        
        # Company stats
        stats = state.player.company_stats
        for i, (key, label) in enumerate([
            ("bank_balance", f"💰 Treasury: ${stats['bank_balance']:,.0f}"),
            ("reputation", f"⭐ Reputation: {stats['reputation']:.0f}/100"),
            ("market_share", f"📊 Market Share: {stats['market_share']:.1f}%"),
            ("active_contracts", f"📋 Active Contracts: {stats['active_contracts']}"),
            ("employees", f"👥 Employees: {stats['employees']}"),
        ]):
            x = SCREEN_W//2-380 + (i%3)*270
            y = 100 + (i//3)*50
            Label(x, y, label, C.WHITE if i>0 else C.GREEN, font_size=15, bold=(i==0)).draw(screen)
        
        # Pending decisions
        pending = [d for d in self.decisions if not d["done"]]
        if pending:
            dec = pending[0]
            pygame.draw.rect(screen, C.SURFACE2, (SCREEN_W//2-350, 230, 700, 200), border_radius=12)
            pygame.draw.rect(screen, C.GOLD, (SCREEN_W//2-350, 230, 700, 200), 2, border_radius=12)
            Label(SCREEN_W//2, 255, "📋 EXECUTIVE DECISION REQUIRED", C.GOLD, font_size=18, bold=True, center=True).draw(screen)
            Label(SCREEN_W//2, 295, dec["text"], C.WHITE, font_size=20, center=True).draw(screen)
            cost_c = C.GREEN if stats["bank_balance"] >= dec["cost"] else C.RED
            Label(SCREEN_W//2, 330, f"Cost: ${dec['cost']:,}  |  ROI: {dec['roi']}x", cost_c, font_size=16, center=True).draw(screen)
            
            # Y/N buttons
            approve_btn = Button(SCREEN_W//2-160, 370, 140, 45, "APPROVE (Y)", C.GREEN, 
                                callback=lambda: self._decide(True))
            decline_btn = Button(SCREEN_W//2+20, 370, 140, 45, "DECLINE (N)", C.RED,
                                callback=lambda: self._decide(False))
            approve_btn.draw(screen); decline_btn.draw(screen)
        
        # Completed decisions
        done = [d for d in self.decisions if d["done"]]
        if done:
            for i, d in enumerate(done[-5:]):
                y = 460 + i*25
                Label(SCREEN_W//2-340, y, f"✓ {d['text'][:60]}", C.DIM, font_size=13).draw(screen)
        
        Label(SCREEN_W//2, 610, f"Decisions: {self.decisions_made}/{len(self.decisions)}", C.ACCENT, font_size=16, center=True).draw(screen)
        self.back_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "🏢 Executive Suite — CEO Office", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-200, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)
