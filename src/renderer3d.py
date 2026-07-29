"""City renderer — clean, buildings + roads only."""
import pygame, math, random
from .constants import C, LOCATIONS

_font_cache = None
def _f(size=12):
    global _font_cache
    if _font_cache is None:
        from .ui.components import _get_font
        _font_cache = _get_font
    return _font_cache(size)

class Building:
    def __init__(self, x, y, w, h, color, label, icon, data=None):
        self.x,self.y,self.w,self.h = x,y,w,h
        self.color,self.label,self.icon,self.data = color,label,icon,data
        self.hovered=False; self.clickable=True
    def rect(self): return pygame.Rect(self.x, self.y, self.w, self.h)
    def contains(self, sx, sy): return self.rect().collidepoint(sx, sy)

class CityRenderer:
    def __init__(self, w, h):
        self.w,self.h = w,h
        self.buildings,self.roads = [],[]
        self._build_city()

    def _build_city(self):
        w,h = self.w, self.h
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
        bw,bh = int(w*0.12), int(h*0.10)
        for lid,(fx,fy) in positions.items():
            if lid not in LOCATIONS: continue
            color,label = specs.get(lid,(C.SURFACE2,lid))
            bx,by = int(fx*w)-bw//2, int(fy*h)-bh//2
            self.buildings.append(Building(bx,by,bw,bh,color,label,LOCATIONS[lid].get("icon","📍"),lid))

        road_pairs = [("factory","warehouse"),("warehouse","office"),("factory","site_d"),
                      ("warehouse","site_a"),("warehouse","site_b"),("office","site_c"),
                      ("office","site_e"),("site_a","site_e"),("site_b","site_c")]
        bmap={b.data:b for b in self.buildings}
        for a,b_id in road_pairs:
            if a in bmap and b_id in bmap:
                ba,bb=bmap[a],bmap[b_id]
                self.roads.append((ba.x+ba.w//2,ba.y+ba.h//2,bb.x+bb.w//2,bb.y+bb.h//2))

    def hit_test(self, sx, sy):
        for b in reversed(self.buildings):
            if b.clickable and b.contains(sx, sy): return b
        return None

    def render(self, screen):
        w,h = screen.get_width(), screen.get_height()
        # Buildings + roads only — background is handled by WorldMap
        # Roads
        for x1,y1,x2,y2 in self.roads:
            pygame.draw.line(screen,(55,60,50),(x1+2,y1+2),(x2+2,y2+2),14)
            pygame.draw.line(screen,(75,80,68),(x1,y1),(x2,y2),10)
            dx,dy=x2-x1,y2-y1; dist=math.hypot(dx,dy)
            if dist>0:
                ux,uy=dx/dist,dy/dist
                for i in range(5,int(dist)-5,18):
                    sx,sy=int(x1+ux*i),int(y1+uy*i)
                    pygame.draw.circle(screen,(220,210,120),(sx,sy),3)
        # Buildings
        for b in self.buildings:
            self._draw_building(screen, b)

    def _draw_building(self, screen, b):
        x,y,w,h = b.x,b.y,b.w,b.h; depth=int(h*0.18)
        color=b.color
        if b.hovered: color=tuple(min(c+50,255) for c in color)
        dark=tuple(max(0,c-40) for c in color)
        darker=tuple(max(0,c-65) for c in color)
        # Right face
        pygame.draw.polygon(screen,dark,[(x+w,y),(x+w+depth,y-depth),(x+w+depth,y+h-depth),(x+w,y+h)])
        # Bottom face
        pygame.draw.polygon(screen,darker,[(x,y+h),(x+w,y+h),(x+w+depth,y+h-depth),(x+depth,y+h-depth)])
        # Front
        front=pygame.Rect(x,y,w,h); pygame.draw.rect(screen,color,front)
        wc=tuple(min(c+55,255) for c in color)
        for wx in range(x+8,x+w-6,14):
            for wy in range(y+8,y+h-6,16):
                pygame.draw.rect(screen,wc,(wx,wy,7,9),border_radius=1)
        # Roof
        roof=[(x,y),(x+depth,y-depth),(x+w+depth,y-depth),(x+w,y)]
        pygame.draw.polygon(screen,tuple(min(c+30,255) for c in color),roof)
        # Border
        bc=C.WHITE if b.hovered else tuple(max(0,c-75) for c in color)
        pygame.draw.rect(screen,bc,front,2 if b.hovered else 1)
        # Label
        lbl=_f(max(11,h//6))
        txt=lbl.render(f"{b.icon or ''} {b.label}",True,(255,255,255))
        screen.blit(txt,txt.get_rect(center=(x+w//2,y+h//2)))
