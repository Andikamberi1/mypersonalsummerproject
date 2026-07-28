"""City renderer — earth-toned, background image, neighbourhood houses."""
import pygame, math, random, os
from .constants import C, LOCATIONS

_font_cache = None
def _f(size=12):
    global _font_cache
    if _font_cache is None:
        from .ui.components import _get_font
        _font_cache = _get_font
    return _font_cache(size)

_bg_img = None
def _load_bg():
    global _bg_img
    if _bg_img is not None: return _bg_img
    paths = [
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "home_bg.png"),
        os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "assets", "home_bg.png"),
    ]
    for p in paths:
        if os.path.exists(p):
            try: _bg_img = pygame.image.load(p).convert(); return _bg_img
            except: 
                try: _bg_img = pygame.image.load(p); return _bg_img
                except: pass
    _bg_img = False; return None


class Building:
    def __init__(self, x, y, w, h, color, label, icon, data=None, is_house=False):
        self.x,self.y,self.w,self.h = x,y,w,h
        self.color,self.label,self.icon,self.data = color,label,icon,data
        self.hovered,self.clickable,self.is_house = False,True,is_house
    def rect(self): return pygame.Rect(self.x, self.y, self.w, self.h)
    def contains(self, sx, sy): return self.rect().collidepoint(sx, sy)

class Tree:
    def __init__(self, x, y, size=1.0): self.x,self.y,self.size = x,y,size

class Park:
    def __init__(self, x, y, w, h): self.x,self.y,self.w,self.h = x,y,w,h


class CityRenderer:
    def __init__(self, w, h):
        self.w,self.h = w,h
        self.buildings,self.roads,self.trees,self.parks = [],[],[],[]
        self._build_city()

    def _build_city(self):
        w,h = self.w, self.h; rng = random.Random(42)
        positions = {
            "factory":(0.15,0.22),"warehouse":(0.40,0.12),"office":(0.65,0.30),
            "site_a":(0.15,0.58),"site_b":(0.40,0.48),"site_c":(0.68,0.10),
            "site_d":(0.88,0.52),"site_e":(0.45,0.78),
        }
        specs = {
            "factory":(C.ORANGE,"Factory"),"warehouse":(C.STEEL,"Warehouse"),
            "office":(C.ACCENT,"HQ"),"site_a":(C.GREEN,"Riverside"),
            "site_b":(C.GOLD,"Downtown"),"site_c":(C.PURPLE,"Maple Grove"),
            "site_d":(C.RED,"Greenfield"),"site_e":(C.YELLOW,"Lakeside"),
        }
        bw,bh = int(w*0.10), int(h*0.08)
        for lid,(fx,fy) in positions.items():
            if lid not in LOCATIONS: continue
            color,label = specs.get(lid,(C.SURFACE2,lid))
            bx,by = int(fx*w)-bw//2, int(fy*h)-bh//2
            self.buildings.append(Building(bx,by,bw,bh,color,label,LOCATIONS[lid].get("icon","📍"),lid))

        # ── Neighbourhood houses (residential, smaller, warm colors) ──
        house_colors = [
            (190,150,110),(180,155,120),(200,145,100),(170,140,115),
            (185,160,125),(195,148,108),(175,152,118),(188,155,122),
            (192,145,112),(178,158,128),(182,148,105),(195,155,115),
        ]
        house_spots = [
            (0.08,0.12),(0.10,0.20),(0.06,0.32),(0.12,0.40),
            (0.20,0.08),(0.22,0.18),(0.25,0.30),(0.18,0.42),
            (0.52,0.08),(0.55,0.18),(0.50,0.28),(0.58,0.38),
            (0.72,0.48),(0.75,0.60),(0.70,0.70),(0.78,0.42),
            (0.82,0.08),(0.85,0.18),(0.80,0.30),(0.88,0.38),
            (0.32,0.70),(0.35,0.80),(0.28,0.85),(0.38,0.75),
            (0.08,0.70),(0.10,0.80),(0.05,0.85),
            (0.60,0.70),(0.65,0.80),(0.58,0.82),
        ]
        hw,hh = int(w*0.035), int(h*0.05)
        for i,(fx,fy) in enumerate(house_spots[:28]):
            hx,hy = int(fx*w), int(fy*h)
            color = house_colors[i % len(house_colors)]
            self.buildings.append(Building(
                hx,hy,hw,hh,color,"Home","🏠",is_house=True))
        self.buildings[-1].clickable = False  # houses aren't clickable

        # Roads
        road_pairs = [
            ("factory","warehouse"),("warehouse","office"),("factory","site_d"),
            ("warehouse","site_a"),("warehouse","site_b"),("office","site_c"),
            ("office","site_e"),("site_a","site_e"),("site_b","site_c"),
        ]
        bmap={b.data:b for b in self.buildings if b.data}
        for a,b_id in road_pairs:
            if a in bmap and b_id in bmap:
                ba,bb=bmap[a],bmap[b_id]
                self.roads.append((ba.x+ba.w//2,ba.y+ba.h//2,bb.x+bb.w//2,bb.y+bb.h//2))

        # Trees + greenery
        for _ in range(50):
            rx=int(rng.uniform(0.03,0.97)*w); ry=int(rng.uniform(0.03,0.95)*h)
            ok=True
            for b in self.buildings:
                if b.rect().inflate(16,16).collidepoint(rx,ry): ok=False; break
            if ok: self.trees.append(Tree(rx,ry,rng.uniform(0.5,1.5)))

        parks=[(0.03,0.14,0.06,0.06),(0.78,0.08,0.08,0.07),(0.04,0.80,0.07,0.06),
               (0.55,0.70,0.07,0.06),(0.30,0.04,0.06,0.05)]
        for fx,fy,fw,fh in parks:
            self.parks.append(Park(int(fx*w),int(fy*h),int(fw*w),int(fh*h)))

    def hit_test(self, sx, sy):
        for b in reversed(self.buildings):
            if b.clickable and b.contains(sx, sy): return b
        return None

    def render(self, screen):
        w,h = screen.get_width(), screen.get_height()

        # Background image
        bg = _load_bg()
        if bg:
            scaled = pygame.transform.smoothscale(bg, (w, h))
            screen.blit(scaled, (0, 0))
            # Darken for readability
            darken = pygame.Surface((w,h), pygame.SRCALPHA)
            darken.fill((0,0,0,120)); screen.blit(darken,(0,0))
        else:
            # Fallback green-brown gradient
            for y in range(h):
                t=y/h; c=(int(28+12*t),int(32+8*t),int(26+6*t))
                pygame.draw.line(screen,c,(0,y),(w,y))

        # Parks
        for p in self.parks:
            pygame.draw.rect(screen,(45,70,40),pygame.Rect(p.x,p.y,p.w,p.h),border_radius=14)
            pygame.draw.rect(screen,(55,85,48),pygame.Rect(p.x,p.y,p.w,p.h),2,border_radius=14)

        # Roads
        for x1,y1,x2,y2 in self.roads:
            pygame.draw.line(screen,(55,60,50),(x1+2,y1+2),(x2+2,y2+2),12)
            pygame.draw.line(screen,(75,80,68),(x1,y1),(x2,y2),8)
            dx,dy=x2-x1,y2-y1; dist=math.hypot(dx,dy)
            if dist>0:
                ux,uy=dx/dist,dy/dist
                for i in range(4,int(dist)-4,14):
                    sx,sy=int(x1+ux*i),int(y1+uy*i)
                    pygame.draw.circle(screen,(200,190,80),(sx,sy),2)

        # Trees
        for t in self.trees:
            pygame.draw.rect(screen,(70,50,30),(t.x-2,t.y,int(2*t.size),int(8*t.size)),border_radius=2)
            for r,color in [(int(8*t.size),(40,75,30)),(int(5*t.size),(50,90,40)),(int(3*t.size),(60,105,55))]:
                pygame.draw.circle(screen,color,(t.x,t.y-int(3*t.size)),r)

        # Buildings
        for b in self.buildings:
            if b.is_house: self._draw_house(screen, b)
            else: self._draw_building(screen, b)

    def _draw_house(self, screen, b):
        x,y,w,h = b.x,b.y,b.w,b.h; color=b.color
        if b.hovered: color=tuple(min(c+40,255) for c in color)
        # Base
        pygame.draw.rect(screen,color,(x,y,w,h),border_radius=3)
        # Roof (triangle)
        roof_h = int(h*0.6)
        roof_color = tuple(max(0,c-40) for c in color)
        pygame.draw.polygon(screen,roof_color,[(x-4,y),(x+w//2,y-roof_h),(x+w+4,y)])
        # Door
        door_w,door_h = int(w*0.25),int(h*0.45)
        pygame.draw.rect(screen,(80,50,30),(x+w//2-door_w//2,y+h-door_h,door_w,door_h),border_radius=2)
        # Window
        win_s = int(w*0.2)
        pygame.draw.rect(screen,C.GLASS,(x+w//4-win_s//2,y+h//4,win_s,win_s),border_radius=2)
        pygame.draw.rect(screen,C.GLASS,(x+3*w//4-win_s//2,y+h//4,win_s,win_s),border_radius=2)

    def _draw_building(self, screen, b):
        x,y,w,h = b.x,b.y,b.w,b.h; depth=int(h*0.15)
        color=b.color
        if b.hovered: color=tuple(min(c+45,255) for c in color)
        dark=tuple(max(0,c-35) for c in color); darker=tuple(max(0,c-60) for c in color)
        pygame.draw.polygon(screen,dark,[(x+w,y),(x+w+depth,y-depth),(x+w+depth,y+h-depth),(x+w,y+h)])
        pygame.draw.polygon(screen,darker,[(x,y+h),(x+w,y+h),(x+w+depth,y+h-depth),(x+depth,y+h-depth)])
        front=pygame.Rect(x,y,w,h); pygame.draw.rect(screen,color,front)
        wc=tuple(min(c+50,255) for c in color)
        for wx in range(x+6,x+w-6,12):
            for wy in range(y+8,y+h-6,14):
                pygame.draw.rect(screen,wc,(wx,wy,6,8),border_radius=1)
        roof=[(x,y),(x+depth,y-depth),(x+w+depth,y-depth),(x+w,y)]
        pygame.draw.polygon(screen,tuple(min(c+25,255) for c in color),roof)
        bc=C.WHITE if b.hovered else tuple(max(0,c-70) for c in color)
        pygame.draw.rect(screen,bc,front,2 if b.hovered else 1)
        lbl=_f(max(10,h//7))
        txt=lbl.render(f"{b.icon or ''} {b.label}",True,(255,255,255))
        screen.blit(txt,txt.get_rect(center=(x+w//2,y+h//2)))
