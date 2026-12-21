"""Seeded pixel scenery. Only the current room is cached."""
from functools import lru_cache
from math import sin, cos
from random import Random

import pygame as pg

# Floor, masonry, mineral deposits, water, torchlight
PALETTES = [
    ((44, 49, 67), (81, 87, 108), (89, 114, 132), (23, 80, 110), (255, 142, 49)),
    ((34, 52, 52), (66, 92, 82), (93, 134, 67), (18, 83, 86), (255, 185, 71)),
    ((55, 39, 61), (94, 73, 101), (144, 95, 169), (51, 56, 117), (85, 229, 255)),
    ((61, 43, 41), (110, 75, 58), (158, 109, 61), (35, 72, 81), (255, 108, 42)),
]


def shade(rgb, amount):
    return tuple(min(255, max(0, c + amount)) for c in rgb)


@lru_cache(maxsize=8)
def halo(color, radius):
    image = pg.Surface((radius*2, radius*2))
    for r in range(radius, 0, -2):
        pg.draw.circle(image, tuple(int(c * .55 * (1-r/radius)**2) for c in color),
                       (radius, radius), r)
    return image


def glow(surface, pos, color, radius):
    surface.blit(halo(color, radius), (pos[0]-radius, pos[1]-radius),
                 special_flags=pg.BLEND_RGB_ADD)


def brick(surface, rng, rect, color):
    x, y, w, h = rect
    c = shade(color, rng.randint(-7, 7))
    pg.draw.rect(surface, shade(c, -14), rect, border_radius=2)
    pg.draw.rect(surface, c, (x, y, w, h-2), border_radius=2)
    surface.fill(shade(c, 12), (x+2, y, w-4, 1))
    for _ in range(3):
        surface.fill(shade(c, -7), (x+rng.randrange(2,w-3), y+rng.randrange(2,h-2), 2, 1))


@lru_cache(maxsize=1)
def scenery(seed, pos, walls):
    practice = seed is None
    seed = 41 if practice else seed
    rng = Random(f"{seed}:{pos}")
    theme = (seed + pos[0] + 2*pos[1]) % len(PALETTES)
    floor, stone, moss, water, fire = PALETTES[theme]
    canvas = pg.Surface((400, 300))
    canvas.fill(shade(floor, -14))
    tw, th = [(20, 16), (16, 16), (24, 12), (24, 20)][theme]
    for row, y in enumerate(range(0, 300, th)):
        for x in range(-(row%2)*(tw//2), 400, tw):
            brick(canvas, rng, (x,y,tw-1,th-1), floor)
            if rng.random() < .08:
                pg.draw.lines(canvas, shade(floor,-16), False,
                              [(x+3,y), (x+7,y+4), (x+5,y+6), (x+10,y+9)])

    # Shallow pools are decorative, so all generated routes stay open.
    ripples = []
    banks = [(54,49), (346,49), (54,242), (346,242), (200,226)]
    pools = rng.sample(banks, [2,3,1,1][theme]) if not practice else banks[:4]
    for cx, cy in pools:
        rx, ry = rng.randrange(32,55), rng.randrange(16,30)
        for y in range(-ry,ry,2):
            half = int(rx*(1-(y/ry)**2)**.5 + rng.randint(-3,3))
            if half < 5:
                continue
            x = cx-half+int(4*sin(y*.3))
            canvas.fill(shade(water, 22), (x-2,cy+y,half*2+4,2))
            canvas.fill(shade(water, rng.randint(-9,6)), (x,cy+y,half*2,2))
            ripples.append((x+rng.randrange(half*2-8), cy+y, rng.random()*6))

    lamps = []
    for bounds in walls:
        wall = pg.Rect(bounds)
        rect = pg.Rect(*(v//2 for v in wall))
        x,y,w,h = rect
        pg.draw.rect(canvas, shade(floor,-25), rect.move(2,4))
        canvas.set_clip(rect)
        canvas.fill(shade(stone,-43), rect)
        height = (8,10,7,9)[theme]
        for j in range(0,h,height):
            for i in range(-8*((j//height)%2),w,16):
                brick(canvas,rng,(x+i,y+j,15,height-1),stone)
        canvas.fill(shade(stone,32),(x,y,w,2))
        canvas.fill(shade(stone,-32),(x,y+h-3,w,3))
        for _ in range(w//6):
            mx,my = x+rng.randrange(w),y+rng.randrange(4)
            for k in range(rng.randrange(2,9)):
                canvas.fill(shade(moss,rng.randrange(-22,12)),(mx+rng.randrange(-1,2),my+k,2,2))
        canvas.set_clip(None)
        if 0 < wall.x < 768 and 0 < wall.y < 568:
            lamps.append((rect.centerx,rect.centery+3))
    if practice:
        lamps = [(83,125), (317,125), (154,58), (246,58), (164,209), (236,209)]
    else:
        lamps = rng.sample(lamps, min(len(lamps),rng.randint(2,4)))
    for x,y in lamps:
        canvas.fill("#201521",(x-3,y-3,7,10))
        canvas.fill("#9e653c",(x-1,y,3,6))
        canvas.fill("#e5b563",(x-4,y-2,9,2))
    return canvas, lamps, ripples, fire, water


def arrival_ring(frame, t):
    for radius, color in [(37,"#132829"), (36,"#9c8153"), (31,"#987852"), (30,"#162828")]:
        pg.draw.circle(frame, color, (200,150), radius, 1)
    for i in range(12):
        angle = i * 3.141593 / 6
        x,y = 200+round(34*cos(angle)), 150+round(34*sin(angle))
        color = shade((88,202,176),round(32*sin(2*t+angle)))
        pg.draw.polygon(frame,color,[(x-2,y),(x,y-3),(x+2,y),(x,y+3)])
    glow(frame,(200,150),(30,115,98),40)


def gateway(frame, t):
    # Recessed arch and descending steps in the north wall.
    for radius,color in [(26,"#152426"),(24,"#a18c60"),(22,"#394644"),(18,"#0c1820")]:
        pg.draw.circle(frame,color,(200,56),radius)
        frame.fill(color,(200-radius,56,radius*2,22))
    for i in range(5):
        frame.fill(shade((34,62,68),i*12),(185-i,61+i*4,30+i*2,3))
    for i in range(11):
        a = i * 3.141593 / 10
        x,y = 200+round(21*cos(a)),56-round(21*sin(a))
        frame.fill("#d2b571",(x-1,y-1,3,3))
    for x in (178,222):
        for y in (57,65,73):
            frame.fill("#827452",(x-4,y,9,7))
            frame.fill("#d2b571",(x-4,y,9,1))
    glow(frame,(200,54),(29,178,167),34)
    for i in range(13):
        y = 69-int((t*10+i*7)%27)
        frame.set_at((200+round(12*sin(i*8+t)),y),"#84ffe4")
    pg.draw.polygon(frame,"#fff1a8",[(200,43),(203,49),(200,55),(197,49)],1)


def draw_room(screen, dungeon, t, walls, arrival=False):
    seed = dungeon.seed if dungeon else None
    pos = dungeon.current if dungeon else (0,0)
    base, lamps, ripples, fire, water = scenery(seed, pos, tuple(map(tuple,walls)))
    frame = base.copy()
    for x,y,phase in ripples:
        pulse = sin(phase+t*2)
        if pulse > 0 and frame.get_at((x,y)).g in range(water[1]-10,water[1]+10):
            frame.fill(shade(water, int(60*pulse)),(x,y,2+int(5*pulse),1))
    for x,y in lamps:
        sway = round(2*sin(t*9+x))
        glow(frame,(x,y-6),fire,42+round(4*sin(t*8+y)))
        pg.draw.polygon(frame,fire,[(x-3,y-3),(x-4,y-8),(x-1,y-7),
                                   (x+sway,y-14),(x+4,y-7),(x+3,y-3)])
        pg.draw.polygon(frame,"#fff4bf",[(x-2,y-3),(x,y-10),(x+2,y-3)])
        frame.set_at((x+sway,y-14-int((t*12+x)%8)),fire)
    if not dungeon or arrival:
        arrival_ring(frame,t)
    if not dungeon:
        gateway(frame,t)
    pg.transform.scale(frame,screen.get_size(),screen)


def draw_key(screen, center, t):
    x,y = center
    pg.draw.ellipse(screen,"#161222",(x-18,y+18,36,9))
    glow(screen,(x,y),(255,169,38),56)
    y += round(3*sin(t*3))
    def point(a,b):
        return x+a+b,y-a+b
    for color,width in [("#27142a",9),("#ba6518",6),("#ffce48",4)]:
        for a,b in [(-14,8),(-8,6)]:
            pg.draw.line(screen,color,point(a,0),point(a,b),width)
        pg.draw.line(screen,color,point(-16,0),point(7,0),width)
    pg.draw.line(screen,"#fffbb0",point(-15,-1),point(6,-1),2)
    for r,color in [(13,"#28152b"),(11,"#c67a22"),(9,"#ffe67c"),(6,"#452147"),
                    (4,"#36e8e4")]:
        pg.draw.circle(screen,color,point(10,0),r)
    pg.draw.circle(screen,"white",point(10,-1),2)
    for i in range(5):
        a = i*1.257+t*.5
        u,v = x+round(28*cos(a)),y+round(24*sin(a))
        r = 2+round(2*sin(t*4+i))
        screen.fill("#fff3a0",(u-r,v,2*r+1,1))
        screen.fill("#fff3a0",(u,v-r,1,2*r+1))
