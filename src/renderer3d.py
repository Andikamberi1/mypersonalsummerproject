"""Clean 2.5D city renderer — pseudo-3D buildings with proper layout.
Replaces fragile isometric projection with guaranteed-to-render city map."""
import pygame
import math
from .constants import C, LOCATIONS

# Cached font
_font_cache = None

def _f(size=12):
    global _font_cache
    if _font_cache is None:
        from .ui.components import _get_font
        _font_cache = _get_font
    return _font_cache(size)


class Building:
    """A clickable building on the city map."""
    def __init__(self, x, y, w, h, color, label, icon, data=None):
        self.x, self.y = x, y      # screen coords (top-left of building base)
        self.w, self.h = w, h      # screen size
        self.color = color
        self.label = label
        self.icon = icon
        self.data = data           # location_id
        self.hovered = False
        self.clickable = True

    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def contains(self, sx, sy):
        return self.rect().collidepoint(sx, sy)


class CityRenderer:
    """Draws a city view with pseudo-3D buildings, roads, and labels."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buildings = []
        self.roads = []
        self._build_city()

    def _build_city(self):
        """Layout all buildings and roads to fill the available space."""
        w, h = self.w, self.h

        # Grid layout — fit all 8 locations in a nice arrangement
        positions = {
            "factory":   (0.15, 0.25),
            "warehouse": (0.40, 0.15),
            "office":    (0.65, 0.35),
            "site_a":    (0.15, 0.60),
            "site_b":    (0.40, 0.50),
            "site_c":    (0.65, 0.10),
            "site_d":    (0.88, 0.55),
            "site_e":    (0.45, 0.80),
        }

        specs = {
            "factory":   (C.ORANGE,  "🏭 Factory"),
            "warehouse": (C.STEEL,   "🏪 Warehouse"),
            "office":    (C.ACCENT,  "🏢 HQ"),
            "site_a":    (C.GREEN,   "Riverside Apts"),
            "site_b":    (C.ACCENT2, "Downtown Tower"),
            "site_c":    (C.PURPLE,  "Maple Grove Sch"),
            "site_d":    (C.RED,     "Greenfield Hosp"),
            "site_e":    (C.YELLOW,  "Lakeside Mall"),
        }

        # Building size proportional to screen
        bw = int(w * 0.10)
        bh = int(h * 0.08)

        for lid, (fx, fy) in positions.items():
            if lid not in LOCATIONS: continue
            color, label = specs.get(lid, (C.SURFACE2, lid))
            bx = int(fx * w) - bw // 2
            by = int(fy * h) - bh // 2
            icon = LOCATIONS[lid].get("icon", "📍")
            b = Building(bx, by, bw, bh, color, label, icon, lid)
            self.buildings.append(b)

        # Roads
        road_pairs = [
            ("factory", "warehouse"), ("warehouse", "office"),
            ("factory", "site_d"), ("warehouse", "site_a"),
            ("warehouse", "site_b"), ("office", "site_c"),
            ("office", "site_e"), ("site_a", "site_e"),
            ("site_b", "site_c"),
        ]
        bmap = {b.data: b for b in self.buildings}
        for a, b_id in road_pairs:
            if a in bmap and b_id in bmap:
                ba, bb = bmap[a], bmap[b_id]
                self.roads.append((
                    ba.x + ba.w // 2, ba.y + ba.h // 2,
                    bb.x + bb.w // 2, bb.y + bb.h // 2,
                ))

    def hit_test(self, sx, sy):
        for b in reversed(self.buildings):
            if b.clickable and b.contains(sx, sy):
                return b
        return None

    def render(self, screen):
        """Draw the full city scene onto a Pygame surface."""
        # Ground — subtle grid
        screen.fill((22, 26, 34))
        w, h = screen.get_width(), screen.get_height()
        for x in range(0, w, 50):
            pygame.draw.line(screen, (26, 30, 38), (x, 0), (x, h), 1)
        for y in range(0, h, 50):
            pygame.draw.line(screen, (26, 30, 38), (0, y), (w, y), 1)

        # Roads
        for x1, y1, x2, y2 in self.roads:
            # Road shadow
            pygame.draw.line(screen, (40, 45, 55), (x1+2, y1+2), (x2+2, y2+2), 10)
            # Road surface
            pygame.draw.line(screen, (60, 65, 75), (x1, y1), (x2, y2), 8)
            # Center dashes
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy)
            if dist > 0:
                ux, uy = dx/dist, dy/dist
                for i in range(4, int(dist) - 4, 12):
                    sx = int(x1 + ux * i)
                    sy = int(y1 + uy * i)
                    pygame.draw.circle(screen, (180, 180, 80), (sx, sy), 2)

        # Buildings (3D effect via layered rectangles)
        for b in self.buildings:
            self._draw_building(screen, b)

    def _draw_building(self, screen, b):
        """Draw a pseudo-3D building with shadow, walls, roof."""
        x, y, w, h = b.x, b.y, b.w, b.h
        depth = int(h * 0.15)  # 3D extrusion
        color = b.color
        hovered = b.hovered

        # Highlight if hovered
        if hovered:
            color = tuple(min(cv + 45, 255) for cv in color)

        # Darken variations
        dark = tuple(max(0, c - 40) for c in color)
        darker = tuple(max(0, c - 70) for c in color)

        # ── 3D body (right face + bottom face) ──
        # Right face
        rface = [(x + w, y), (x + w + depth, y - depth),
                 (x + w + depth, y + h - depth), (x + w, y + h)]
        pygame.draw.polygon(screen, dark, rface)
        # Bottom face
        bface = [(x, y + h), (x + w, y + h),
                 (x + w + depth, y + h - depth), (x + depth, y + h - depth)]
        pygame.draw.polygon(screen, darker, bface)

        # ── Front face ──
        front = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, color, front)
        # Window pattern
        win_color = tuple(min(c + 60, 255) for c in color)
        for wx in range(x + 6, x + w - 6, 12):
            for wy in range(y + 8, y + h - 6, 14):
                pygame.draw.rect(screen, win_color, (wx, wy, 6, 8), border_radius=1)

        # ── Roof ──
        roof = [(x, y), (x + depth, y - depth),
                (x + w + depth, y - depth), (x + w, y)]
        pygame.draw.polygon(screen, tuple(min(c + 30, 255) for c in color), roof)

        # ── Border ──
        border_color = C.WHITE if hovered else tuple(max(0, c - 80) for c in color)
        bw = 2 if hovered else 1
        pygame.draw.rect(screen, border_color, front, bw)
        pygame.draw.polygon(screen, border_color, roof, bw)

        # ── Label on front face ──
        icon = b.icon if b.icon else ""
        lbl = _f(max(10, h // 7))
        txt = lbl.render(f"{icon} {b.label}", True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(x + w // 2, y + h // 2)))

        # ── Floor label ──
        floor_lbl = _f(9)
        ftext = floor_lbl.render(b.label, True, (200, 200, 210))
        flr_cy = y + h + depth // 2
        screen.blit(ftext, ftext.get_rect(center=(x + w // 2 + depth // 2, flr_cy)))
