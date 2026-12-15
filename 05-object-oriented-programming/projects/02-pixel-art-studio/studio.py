"""Editable sprite data. Each frame has one sparse pixel map per layer."""
import json
from pathlib import Path
from collections import deque
import pygame

SIZES = (16, 32, 64)


def surface(size):
    return pygame.Surface((size, size), pygame.SRCALPHA)


def line(a, b):
    x, y = a
    dx, dy = b[0]-x, b[1]-y
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps+1):
        yield round(x+dx*i/steps), round(y+dy*i/steps)


def shape(tool, a, b):
    if tool == "Line":
        return line(a, b)
    x, y = min(a[0], b[0]), min(a[1], b[1])
    w, h = abs(a[0]-b[0])+1, abs(a[1]-b[1])+1
    if tool == "Circle":
        w = h = min(w, h)
    mask = surface(64)
    draw = pygame.draw.rect if tool == "Rectangle" else pygame.draw.ellipse
    draw(mask, "white", (x, y, w, h), 1)
    return [(i,j) for i in range(x,x+w) for j in range(y,y+h) if mask.get_at((i,j)).a]


class Project:
    def __init__(self):
        self.size = 16
        self.layers = [["Base", True]]
        self.frames = [[{}]]
        self.frame = self.layer = 0
        self.fps = 6
        self.path = None
        self.undo = deque(maxlen=50)
        self.redo = deque(maxlen=50)
        self.saved = self.dump()

    @property
    def pixels(self):
        return self.frames[self.frame][self.layer]

    def dump(self):
        frames = [[[[x,y,*c] for (x,y),c in layer.items()] for layer in frame]
                  for frame in self.frames]
        return json.dumps([self.size,self.layers,frames,self.fps], separators=(',',':'))

    def load(self, data):
        size, layers, frames, fps = json.loads(data)
        if size not in SIZES or not layers or not frames or type(fps)!=int or not 1<=fps<=30:
            raise ValueError("Invalid project settings")
        for name, visible in layers:
            if not isinstance(name,str) or type(visible)!=bool:
                raise ValueError("Invalid layer")
        result = []
        for frame in frames:
            if len(frame)!=len(layers):
                raise ValueError("Missing layer")
            row = []
            for layer in frame:
                pixels = {}
                for x,y,r,g,b,a in layer:
                    if not all(type(v)==int and 0<=v<=255 for v in (x,y,r,g,b,a)) or max(x,y)>=64:
                        raise ValueError("Invalid pixel")
                    pixels[x,y] = (r,g,b,a)
                row.append(pixels)
            result.append(row)
        self.size,self.layers,self.frames,self.fps = size,layers,result,fps
        self.frame = min(self.frame,len(result)-1)
        self.layer = min(self.layer,len(layers)-1)

    def state(self):
        return self.dump(), self.frame, self.layer

    def commit(self, before):
        if before[0] != self.dump():
            self.undo.append(before)
            self.redo.clear()

    def history(self, backwards):
        source,target = (self.undo,self.redo) if backwards else (self.redo,self.undo)
        if source:
            target.append(self.state())
            data,self.frame,self.layer = source.pop()
            self.load(data)

    def render(self, index=None, only=None):
        image = surface(self.size)
        for i,pixels in enumerate(self.frames[self.frame if index is None else index]):
            if (only is None and not self.layers[i][1]) or (only is not None and only!=i):
                continue
            layer = surface(self.size)
            for point,colour in pixels.items():
                if self.inside(point):
                    layer.set_at(point,colour)
            image.blit(layer,(0,0))
        return image

    def inside(self,p):
        return all(0<=v<self.size for v in p)

    def put(self,p,c):
        if self.inside(p):
            if c and c[3]:
                self.pixels[p] = c
            else:
                self.pixels.pop(p,None)

    def brush(self,points,c,width=1,mirror=False,tile=False):
        for x,y in points:
            for i in range(width):
                for j in range(width):
                    a,b = x+i-width//2,y+j-width//2
                    if tile:
                        a,b = a%self.size,b%self.size
                    self.put((a,b),c)
                    if mirror:
                        self.put((self.size-1-a,b),c)

    def fill(self,start,c,mirror=False,tile=False):
        old = self.pixels.get(start)
        stack,seen = [start],set()
        while stack:
            x,y = stack.pop()
            if tile:
                x,y = x%self.size,y%self.size
            p = x,y
            if p in seen or not self.inside(p) or self.pixels.get(p)!=old:
                continue
            seen.add(p)
            stack.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
        self.brush(seen,c,1,mirror,tile)

    def transform(self,kind):
        n = self.size-1
        data = self.pixels.copy()
        for p in data:
            self.put(p,None)
        for (x,y),c in data.items():
            if self.inside((x,y)):
                target = {"Flip X":(n-x,y),"Flip Y":(x,n-y),"Rotate":(n-y,x)}[kind]
                self.put(target,c)

    def add_frame(self,duplicate):
        layers = [p.copy() if duplicate else {} for p in self.frames[self.frame]]
        self.frame += 1
        self.frames.insert(self.frame,layers)

    def add_layer(self,name):
        self.layers.append([name,True])
        self.layer = len(self.layers)-1
        for frame in self.frames:
            frame.append({})

    def import_png(self,path):
        image = pygame.image.load(str(path))
        w,h = image.get_size()
        self.size = next((s for s in SIZES if s>=max(w,h)),64)
        if max(w,h)>64:
            image = pygame.transform.scale(image,(max(1,round(w*64/max(w,h))),max(1,round(h*64/max(w,h)))))
        for x in range(image.get_width()):
            for y in range(image.get_height()):
                self.put((x,y),tuple(image.get_at((x,y))))

    def export(self,path,sheet=False,scale=1):
        count = len(self.frames) if sheet else 1
        image = pygame.Surface((self.size*count,self.size),pygame.SRCALPHA)
        for i in range(count):
            image.blit(self.render(i if sheet else self.frame),(i*self.size,0))
        if scale>1:
            image = pygame.transform.scale(image,(image.get_width()*scale,self.size*scale))
        pygame.image.save(image,str(path))


def write_file(path,text):
    path = Path(path)
    temp = path.with_suffix(path.suffix+".tmp")
    temp.write_text(text,encoding="utf8")
    temp.replace(path)

