"""Pixel Art Studio. Run this file with Python and pygame-ce installed."""
import colorsys
import io
import json
import math
import os
import sys
import tempfile
import zipfile
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import pygame
from studio import Project, line, shape, surface, write_file, SIZES

HOME = Path(__file__).resolve().parent
RECOVERY = HOME / ".studio-recovery.json"
SETTINGS = HOME / ".studio-settings.json"
BG, PANEL, BUTTON, TEXT, ACCENT = "#111723","#1b2434","#303e55","#edf3ff","#79e7bc"
TOOLS = ["Brush","Eraser","Fill","Picker","Line","Rectangle","Circle","Select"]
R = 73


def photo(image, opaque=False):
    if opaque:
        header = f"P6\n{image.get_width()} {image.get_height()}\n255\n".encode()
        return tk.PhotoImage(data=header+pygame.image.tobytes(image,"RGB"),format="PPM")
    stream = io.BytesIO()
    pygame.image.save(image,stream,"image.png")
    return tk.PhotoImage(data=stream.getvalue())


def rgb(h,s,v):
    return tuple(round(i*255) for i in colorsys.hsv_to_rgb(h,s,v))


def wheel(x,y):
    return math.atan2(y,x)/math.tau%1, math.hypot(x,y)/R


def panel(parent,side="top",fill="x",expand=False):
    f = tk.Frame(parent,bg=PANEL)
    f.pack(side=side,fill=fill,expand=expand,padx=3,pady=2)
    return f


def label(parent,text):
    item = tk.Label(parent,text=text,bg=PANEL,fg=TEXT,anchor="w")
    item.pack(fill="x",padx=5)
    return item


def button(parent,text,action,side=None):
    item = tk.Button(parent,text=text,command=action,bg=BUTTON,fg=TEXT,relief="flat",
                     activebackground=ACCENT,activeforeground=BG,bd=0,pady=2,padx=4,
                     cursor="hand2",highlightthickness=0)
    if side:
        # The timeline arrows flank a canvas that takes all remaining space.
        item.configure(width=4)
        item.pack(side=side,padx=2,pady=1)
    else:
        column = len(parent.grid_slaves())
        parent.grid_columnconfigure(column,weight=1,uniform="buttons")
        item.grid(row=0,column=column,sticky="nsew",padx=2,pady=1)
    if text:
        item.bind("<Enter>",lambda e:item.configure(bg="#415673") if item.cget("bg")==BUTTON else None)
        item.bind("<Leave>",lambda e:item.configure(bg=BUTTON) if item.cget("bg")=="#415673" else None)
    return item


def highlight(item,active):
    item.configure(bg=ACCENT if active else BUTTON,fg=BG if active else TEXT)


def canvas(parent,w,h):
    item = tk.Canvas(parent,width=w,height=h,bg=PANEL,highlightthickness=0)
    item.pack()
    return item


class Studio:
    def __init__(self,root):
        self.root = root
        root.title("Pixel Art Studio")
        root.configure(bg=BG)
        root.geometry(f"{min(1200,root.winfo_screenwidth()-32)}x{min(820,root.winfo_screenheight()-68)}")
        root.option_add("*Font","{Segoe UI} 9")
        self.docs = []
        self.p = None
        self.tool = "Brush"
        self.width = self.scale = 1
        self.zoom = 1
        self.pan = (0,0)
        self.selection = self.clip = self.drag = None
        self.playing = False
        self.timer = None
        self.flags = {"Grid":True,"Mirror":False,"Tiles":False,"Onion":False}
        self.h,self.s,self.v,self.alpha = .4,.8,.8,255
        self.recent,self.favourites,self.library = [],[],[HOME]
        if SETTINGS.exists():
            try:
                recent,favs,folders = json.loads(SETTINGS.read_text(encoding="utf8"))
                self.recent = [tuple(c) for c in recent]
                self.favourites = [tuple(c) for c in favs]
                self.library = list(map(Path,folders))
            except Exception:
                pass
        self.build()
        self.bind()
        if RECOVERY.exists() and RECOVERY.read_text(encoding="utf8")!="[]" and messagebox.askyesno("Recovery","Restore autosaved projects?"):
            try:
                for data in json.loads(RECOVERY.read_text(encoding="utf8")):
                    project = Project()
                    project.load(data)
                    project.saved = ""
                    self.open_doc(project)
            except Exception as error:
                messagebox.showerror("Recovery",str(error))
        if not self.docs:
            self.open_doc(Project())
        self.root.after(15000,self.autosave)
        root.protocol("WM_DELETE_WINDOW",self.quit)

    def build(self):
        top = panel(self.root)
        tk.Label(top,text="  PIXEL STUDIO  ",fg=ACCENT,bg=PANEL,font=("Segoe UI",11,"bold")).grid(row=0,column=0)
        for name,action in [("New",lambda:self.open_doc(Project())),("Open",self.open_file),
              ("Save",self.save),("Save as",lambda:self.save(True)),("Import PNG",self.import_png),
              ("Library",self.browse),("Undo",lambda:self.history(True)),("Redo",lambda:self.history(False)),
              ("PNG",self.export),("Sheet",lambda:self.export(True)),("Help",self.help)]:
            item = button(top,name,action)
            if name=="Import PNG":
                top.grid_columnconfigure(item.grid_info()["column"],weight=2)
        self.tabs = panel(self.root)
        self.status = label(panel(self.root,"bottom"),"Ready")
        timeline = panel(self.root,"bottom")
        controls = panel(timeline)
        self.play_button = button(controls,"Play",self.play)
        for text,action in [("+ Frame",lambda:self.edit(lambda:self.p.add_frame(False))),
                            ("Duplicate",lambda:self.edit(lambda:self.p.add_frame(True))),
                            ("Delete frame",self.delete_frame),("Onion",lambda:self.toggle("Onion"))]:
            b = button(controls,text,action)
            if text=="Onion":
                self.onion = b
        self.speed = button(controls,"FPS",self.set_speed)
        strip = panel(timeline)
        button(strip,"‹",lambda:self.choose_frame(self.p.frame-1),"left")
        button(strip,"›",lambda:self.choose_frame(self.p.frame+1),"right")
        self.frames = canvas(strip,460,42)
        self.frames.pack_configure(side="left",fill="x",expand=True)
        self.frames.bind("<Button-1>",lambda e:self.choose_frame(int(self.frames.canvasx(e.x)//70)))
        self.frames.bind("<MouseWheel>",lambda e:self.frames.xview_scroll(-1 if e.delta>0 else 1,"units"))
        left = panel(self.root,"left","y")
        right = panel(self.root,"right","y")
        centre = panel(self.root,"left","both",True)
        label(left,"TOOLS")
        self.tools = {}
        for i,name in enumerate(TOOLS):
            if i%2==0:
                row = panel(left)
            self.tools[name] = button(row,name,lambda t=name:self.set_tool(t))
        label(left,"Brush width")
        self.widths = {}
        row = panel(left)
        for w in (1,2,4,8):
            self.widths[w] = button(row,str(w),lambda n=w:self.set_width(n))
        row = panel(left)
        self.options = {"Onion":self.onion}
        for name in ("Grid","Mirror","Tiles"):
            self.options[name] = button(row,name,lambda k=name:self.toggle(k))
        label(left,"ACTIVE LAYER")
        self.layers = tk.Listbox(left,height=4,width=21,bg=BG,fg=TEXT,selectbackground=ACCENT,
                                 selectforeground=BG,exportselection=False,highlightthickness=0,bd=0)
        self.layers.pack(fill="x",padx=5)
        self.layers.bind("<<ListboxSelect>>",self.choose_layer)
        for group in [("Add","Hide/show","Delete"),("Up","Down","Rename"),("Flip X","Flip Y","Rotate")]:
            row = panel(left)
            for name in group:
                button(row,name,lambda k=name:self.layer_action(k))
        row = panel(left)
        button(row,"Copy",self.copy)
        button(row,"Paste",self.paste)
        button(row,"Clear",self.clear)
        label(left,"PREVIEW  /  1:1")
        self.preview = canvas(left,150,68)
        bar = panel(centre)
        self.sizes = {}
        for n in SIZES:
            self.sizes[n] = button(bar,f"{n} × {n}",lambda size=n:self.edit(lambda:setattr(self.p,"size",size)))
        button(bar,"−",lambda:self.magnify(-1))
        button(bar,"Fit",lambda:self.magnify(0))
        button(bar,"+",lambda:self.magnify(1))
        self.board = canvas(centre,320,320)
        self.board.configure(bg=BG)
        self.board.pack_configure(fill="both",expand=True)
        label(right,"COLOUR")
        self.disc = canvas(right,160,154)
        disk = surface(2*R+1)
        for i in range(2*R+1):
            for j in range(2*R+1):
                h,s = wheel(i-R,j-R)
                if s<=1:
                    disk.set_at((i,j),rgb(h,s,1))
        self.disk = photo(disk)
        self.bars = canvas(right,192,64)
        self.colour_button = button(panel(right),"",self.enter_colour)
        label(right,"Recent")
        self.last = canvas(right,190,20)
        row = panel(right)
        button(row,"+ Colour",self.favourite)
        button(row,"Save set",lambda:self.palette(True))
        button(row,"Load set",lambda:self.palette(False))
        self.swatches = canvas(right,190,40)
        label(right,"EXPORT SCALE")
        row = panel(right)
        self.scales = {}
        for n in (1,2,4,8,16):
            self.scales[n] = button(row,f"{n}×",lambda k=n:self.set_scale(k))
        self.tile_preview = canvas(right,96,96)
        self.root.update_idletasks()
        # Keep the canvas centred and leave room for the widest control row.
        sidebar_width = max(left.winfo_reqwidth(),right.winfo_reqwidth())
        for sidebar in (left,right):
            sidebar.configure(width=sidebar_width)
            sidebar.pack_propagate(False)

    def bind(self):
        self.board.bind("<Configure>",lambda e:self.draw() if self.p else None)
        self.board.bind("<Button-1>",self.press)
        self.board.bind("<B1-Motion>",self.motion)
        self.board.bind("<ButtonRelease-1>",self.release)
        self.board.bind("<MouseWheel>",lambda e:self.magnify(1 if e.delta>0 else -1))
        for k in (2,3):
            self.board.bind(f"<Button-{k}>",self.start_pan)
            self.board.bind(f"<B{k}-Motion>",self.move_pan)
        for event in ("<Button-1>","<B1-Motion>"):
            self.disc.bind(event,self.pick_wheel)
            self.bars.bind(event,self.pick_bar)
        self.last.bind("<Button-1>",lambda e:self.swatch(e,self.recent))
        self.swatches.bind("<Button-1>",lambda e:self.swatch(e,self.favourites))
        self.swatches.bind("<Button-3>",self.remove_colour)
        for key,action in {"z":lambda:self.history(True),"y":lambda:self.history(False),
                           "s":self.save,"o":self.open_file,"c":self.copy,"v":self.paste}.items():
            self.root.bind("<Control-"+key+">",lambda e,f=action:self.shortcut(f))
        for key,t in zip("begilrcs",TOOLS):
            self.root.bind("<Key-"+key+">",lambda e,k=t:self.shortcut(lambda:self.set_tool(k)))
        self.root.bind("<Key-m>",lambda e:self.shortcut(lambda:self.toggle("Mirror")))
        self.root.bind("<space>",lambda e:self.shortcut(self.play))
        self.root.bind("<Delete>",lambda e:self.shortcut(self.clear))

    def shortcut(self,action):
        if not self.drag:
            action()
        return "break"

    def note(self,msg):
        self.status.configure(text=msg)

    def open_doc(self,p):
        self.docs.append(p)
        self.switch(p)

    def switch(self,p):
        self.stop()
        self.p = p
        self.selection = None
        self.magnify(0)
        self.refresh()

    def refresh(self):
        p = self.p
        for child in self.tabs.winfo_children():
            child.destroy()
        for i,d in enumerate(self.docs):
            name = d.path.name if d.path else f"Untitled {i+1}"
            b = button(self.tabs,name+(" *" if d.dump()!=d.saved else ""),lambda doc=d:self.switch(doc))
            b.configure(width=1)
            highlight(b,d is p)
        button(self.tabs,"Close tab",self.close)
        for group,value in [(self.tools,self.tool),(self.widths,self.width),(self.sizes,p.size),(self.scales,self.scale)]:
            for k,b in group.items():
                highlight(b,k==value)
        for k,b in self.options.items():
            highlight(b,self.flags[k])
        self.speed.configure(text=f"{p.fps} FPS")
        self.frames.delete("all")
        self.thumbnails = []
        self.frames.configure(scrollregion=(0,0,len(p.frames)*70,42),xscrollincrement=70)
        for i in range(len(p.frames)):
            self.thumbnails.append(photo(pygame.transform.scale(p.render(i),(32,32))))
            self.frames.create_rectangle(i*70,1,i*70+67,40,fill=BG,outline=BUTTON)
            self.frames.create_image(i*70+21,21,image=self.thumbnails[-1])
            self.frames.create_text(i*70+52,21,text=str(i+1),fill=TEXT)
        self.layers.delete(0,"end")
        for name,visible in reversed(p.layers):
            self.layers.insert("end",("   " if visible else "   [off] ")+name)
        self.select_row(self.layers,len(p.layers)-1-p.layer)
        self.mark_frame()
        self.update_colour()
        self.draw()
        self.note(f"  {self.tool}   /   {p.size} × {p.size}   /   Frame {p.frame+1} of {len(p.frames)}   /   {p.layers[p.layer][0]}       •       Wheel to zoom, right-drag to pan")

    def select_row(self,box,i):
        box.selection_clear(0,"end")
        box.selection_set(i)
        box.see(i)

    def edit(self,action):
        self.stop()
        before = self.p.state()
        action()
        self.p.commit(before)
        self.selection = None
        self.refresh()

    def history(self,back):
        self.stop()
        self.p.history(back)
        self.selection = None
        self.refresh()

    def set_tool(self,name):
        self.tool = name
        if name!="Select":
            self.selection = None
        self.refresh()

    def set_width(self,n):
        self.width = n
        self.refresh()

    def set_scale(self,n):
        self.scale = n
        self.refresh()

    def toggle(self,name):
        self.flags[name] = not self.flags[name]
        self.refresh()


    def draw(self):
        p,n = self.p,self.p.size
        w,h = self.board.winfo_width(),self.board.winfo_height()
        self.cell = max(1,min(w-16,h-16)//n)*self.zoom
        side = self.cell*n
        x,y = (w-side)//2+self.pan[0],(h-side)//2+self.pan[1]
        self.origin = x,y
        image = p.render()
        base = surface(n)
        for i in range(n):
            for j in range(n):
                base.set_at((i,j),"#cfdae5" if (i+j)%2 else "#f2f6fa")
        flat = base.copy()
        flat.blit(image,(0,0))
        self.small = photo(flat)
        self.preview.delete("all")
        self.preview.create_image(75,34,image=self.small)
        self.tile_preview.delete("all")
        if self.flags["Tiles"]:
            self.tile_pic = photo(pygame.transform.scale(flat,(32,32)))
            for i in range(3):
                for j in range(3):
                    self.tile_preview.create_image(i*32,j*32,anchor="nw",image=self.tile_pic)
        if self.flags["Onion"] and p.frame and not self.playing:
            ghost = p.render(p.frame-1)
            ghost.set_alpha(85)
            base.blit(ghost,(0,0))
        base.blit(image,(0,0))
        # Scale only the visible rows and columns when zoomed in.
        k = self.cell
        area = pygame.Rect(-x//k,-y//k,w//k+2,h//k+2).clip(base.get_rect())
        self.board.delete("all")
        if area.width and area.height:
            large = pygame.transform.scale(base.subsurface(area),(area.w*k,area.h*k))
            self.main_image = photo(large,True)
            self.board.create_image(x+area.x*k,y+area.y*k,image=self.main_image,anchor="nw")
        if self.flags["Grid"] and k>=5:
            for i in range(n+1):
                self.board.create_line(x+i*k,y,x+i*k,y+side,fill="#a9b5c6")
                self.board.create_line(x,y+i*k,x+side,y+i*k,fill="#a9b5c6")
        if self.selection:
            a,b,c,d = self.selection
            self.board.create_rectangle(x+a*k,y+b*k,x+(c+1)*k,y+(d+1)*k,outline="#1478ff",width=2,dash=(5,2))

    def magnify(self,delta):
        self.zoom = min(5,max(1,self.zoom+delta)) if delta else 1
        self.pan = (0,0)
        self.draw()

    def start_pan(self,e):
        self.anchor = e.x-self.pan[0],e.y-self.pan[1]

    def move_pan(self,e):
        self.pan = e.x-self.anchor[0],e.y-self.anchor[1]
        self.draw()

    def point(self,e):
        return (e.x-self.origin[0])//self.cell,(e.y-self.origin[1])//self.cell

    def press(self,e):
        self.stop()
        p = self.p
        pt = self.point(e)
        if not p.inside(pt):
            return
        if self.tool=="Picker":
            c = tuple(p.render().get_at(pt))
            if c[3]:
                self.use_colour(c)
                self.set_tool("Brush")
            return
        if not p.layers[p.layer][1]:
            self.note("Show the selected layer before editing it.")
            return
        self.before = p.state()
        self.original = p.pixels.copy()
        self.start = self.last_point = pt
        self.drag = self.tool
        if self.drag=="Select":
            if self.selection:
                a,b,c,d = self.selection
                if a<=pt[0]<=c and b<=pt[1]<=d:
                    self.drag = "Move"
                    self.source = self.selection
            if self.drag=="Select":
                self.selection = None
        elif self.drag!="Eraser":
            self.recent = ([self.colour]+[c for c in self.recent if c!=self.colour])[:10]
        if self.drag=="Fill":
            p.fill(pt,self.colour,self.flags["Mirror"],self.flags["Tiles"])
        self.motion(e)

    def motion(self,e):
        if not self.drag:
            return
        p = self.p
        end = tuple(max(0,min(p.size-1,v)) for v in self.point(e))
        x,y = end
        sx,sy = self.start
        if self.drag=="Select":
            self.selection = min(x,sx),min(y,sy),max(x,sx),max(y,sy)
        elif self.drag=="Move":
            a,b,c,d = self.source
            dx,dy = max(-a,min(x-sx,p.size-1-c)),max(-b,min(y-sy,p.size-1-d))
            p.pixels.clear()
            p.pixels.update(self.original)
            for i in range(a,c+1):
                for j in range(b,d+1):
                    p.put((i,j),None)
            for (i,j),colour in self.original.items():
                if a<=i<=c and b<=j<=d:
                    p.put((i+dx,j+dy),colour)
            self.selection = a+dx,b+dy,c+dx,d+dy
        elif self.drag!="Fill":
            if self.drag in ("Brush","Eraser"):
                points = line(self.last_point,end)
            else:
                p.pixels.clear()
                p.pixels.update(self.original)
                points = shape(self.drag,self.start,end)
            p.brush(points,None if self.drag=="Eraser" else self.colour,self.width,
                    self.flags["Mirror"],self.flags["Tiles"])
        self.last_point = end
        self.draw()

    def release(self,e):
        if self.drag:
            self.motion(e)
            self.drag = None
            self.p.commit(self.before)
            self.refresh()

    def bounds(self):
        return self.selection or (0,0,self.p.size-1,self.p.size-1)

    def copy(self):
        a,b,c,d = self.bounds()
        self.clip = (c-a,d-b,{(x-a,y-b):v for (x,y),v in self.p.pixels.items() if a<=x<=c and b<=y<=d})
        self.note("Copied. Paste, then drag the selection to move it.")

    def paste(self):
        if not self.clip:
            return
        w,h,data = self.clip
        n = self.p.size-1
        a,b,_,_ = self.bounds()
        x,y = max(0,min(n-w,a+1)),max(0,min(n-h,b+1))
        self.edit(lambda:[self.p.put((i+x,j+y),v) for (i,j),v in data.items()])
        self.selection = x,y,min(n,x+w),min(n,y+h)
        self.set_tool("Select")

    def clear(self):
        a,b,c,d = self.bounds()
        self.edit(lambda:[self.p.put((x,y),None) for x,y in list(self.p.pixels) if a<=x<=c and b<=y<=d])

    def choose_layer(self,e):
        if self.layers.curselection():
            self.p.layer = len(self.p.layers)-1-self.layers.curselection()[0]
            self.selection = None
            self.draw()
            self.note(self.p.layers[self.p.layer][0])

    def layer_action(self,k):
        p = self.p
        i = p.layer
        if k in ("Add","Rename"):
            name = simpledialog.askstring("Layer","Layer name",initialvalue=f"Layer {len(p.layers)+1}" if k=="Add" else p.layers[i][0])
            if not name:
                return
        def change():
            if k=="Add":
                p.add_layer(name)
            elif k=="Rename":
                p.layers[i][0] = name
            elif k=="Hide/show":
                p.layers[i][1] = not p.layers[i][1]
            elif k=="Delete":
                if len(p.layers)>1:
                    p.layers.pop(i)
                    for f in p.frames:
                        f.pop(i)
                    p.layer = max(0,i-1)
            elif k in ("Up","Down"):
                j = i+(1 if k=="Up" else -1)
                if 0<=j<len(p.layers):
                    for row in [p.layers]+p.frames:
                        row[i],row[j] = row[j],row[i]
                    p.layer = j
            else:
                p.transform(k)
        self.edit(change)

    def mark_frame(self):
        x = self.p.frame*70
        self.frames.delete("active_frame")
        self.frames.create_rectangle(x+1,2,x+66,39,outline=ACCENT,width=2,tags="active_frame")
        left = self.frames.canvasx(0)
        if x<left or x+70>left+self.frames.winfo_width():
            self.frames.xview_moveto(self.p.frame/len(self.p.frames))

    def choose_frame(self,index):
        self.stop()
        self.p.frame = index%len(self.p.frames)
        self.selection = None
        self.mark_frame()
        self.draw()
        self.note(f"Frame {self.p.frame+1}")

    def delete_frame(self):
        p = self.p
        def remove():
            p.frames.pop(p.frame)
            p.frame = min(p.frame,len(p.frames)-1)
        if len(p.frames)>1:
            self.edit(remove)

    def set_speed(self):
        fps = simpledialog.askinteger("Playback","Frames per second",initialvalue=self.p.fps,minvalue=1,maxvalue=30)
        if fps:
            self.edit(lambda:setattr(self.p,"fps",fps))

    def stop(self):
        if self.timer:
            self.root.after_cancel(self.timer)
        self.timer = None
        self.playing = False
        self.play_button.configure(text="Play")

    def play(self):
        if self.playing:
            self.stop()
            self.draw()
        else:
            self.selection = None
            self.playing = True
            self.play_button.configure(text="Pause")
            self.tick()

    def tick(self):
        self.p.frame = (self.p.frame+1)%len(self.p.frames)
        self.mark_frame()
        self.draw()
        self.timer = self.root.after(round(1000/self.p.fps),self.tick)

    @property
    def colour(self):
        return (*rgb(self.h,self.s,self.v),self.alpha)

    def use_colour(self,c):
        self.h,self.s,self.v = colorsys.rgb_to_hsv(*(i/255 for i in c[:3]))
        self.alpha = c[3]
        if self.tool=="Eraser":
            self.set_tool("Brush")
        self.update_colour()

    def update_colour(self):
        self.disc.delete("all")
        self.disc.create_image(80,77,image=self.disk)
        angle = self.h*math.tau
        x,y = 80+math.cos(angle)*R*self.s,77+math.sin(angle)*R*self.s
        self.disc.create_oval(x-5,y-5,x+5,y+5,outline="black",width=3)
        self.disc.create_oval(x-5,y-5,x+5,y+5,outline="white")
        self.bars.delete("all")
        colour = "#%02x%02x%02x"%self.colour[:3]
        for j,(name,value) in enumerate([("Light",self.v),("Alpha",self.alpha/255)]):
            y = j*32+15
            self.bars.create_text(2,y,text=name,anchor="w",fill=TEXT)
            self.bars.create_line(49,y,185,y,fill=BUTTON,width=8)
            x = 49+136*value
            self.bars.create_line(49,y,x,y,fill=ACCENT,width=8)
            self.bars.create_oval(x-5,y-6,x+5,y+6,fill="white")
        self.colour_button.configure(text=f"{colour.upper()}   {round(self.alpha/2.55)}%   Edit",bg=colour,
                                      fg="black" if sum(a*b for a,b in zip(self.colour,(.3,.59,.11)))>140 else "white")
        for box,items in [(self.last,self.recent),(self.swatches,self.favourites)]:
            box.delete("all")
            for i,c in enumerate(items):
                x,y = i%10*19,i//10*20
                box.create_rectangle(x,y,x+17,y+18,fill="#%02x%02x%02x"%c[:3],outline=BUTTON)

    def pick_wheel(self,e):
        self.h,s = wheel(e.x-80,e.y-77)
        self.s = min(s,1)
        if self.tool=="Eraser":
            self.set_tool("Brush")
        self.update_colour()

    def pick_bar(self,e):
        v = max(0,min(1,(e.x-49)/136))
        if e.y<32:
            self.v = v
        else:
            self.alpha = round(v*255)
        self.update_colour()

    def enter_colour(self):
        value = simpledialog.askstring("Colour","HEX (#FF8800) or RGB (255, 136, 0)")
        if not value:
            return
        try:
            values = tuple(map(int,value.split(","))) if "," in value else tuple(bytes.fromhex(value.strip().lstrip("#")))
            if len(values)!=3 or not all(0<=v<=255 for v in values):
                raise ValueError
            self.use_colour((*values,self.alpha))
        except ValueError:
            messagebox.showerror("Colour","Use six hex digits or three values from 0 to 255.")

    def swatch(self,e,items):
        i = e.x//19+10*(e.y//20)
        if 0<=i<len(items):
            self.use_colour(items[i])

    def favourite(self):
        self.favourites = ([self.colour]+[c for c in self.favourites if c!=self.colour])[:20]
        self.update_colour()

    def remove_colour(self,e):
        i = e.x//19+10*(e.y//20)
        if i<len(self.favourites):
            self.favourites.pop(i)
            self.update_colour()

    def palette(self,choice):
        path = self.dialog("palette",choice)
        if path:
            if choice:
                write_file(path,json.dumps(self.favourites))
            else:
                colours = json.loads(Path(path).read_text())
                if len(colours)>20 or any(len(c)!=4 or any(type(i)!=int or not 0<=i<=255 for i in c) for c in colours):
                    raise ValueError("Invalid palette")
                self.favourites = list(map(tuple,colours))
                self.update_colour()

    def dialog(self,ext,save=False):
        self.stop()
        ask = filedialog.asksaveasfilename if save else filedialog.askopenfilename
        return ask(initialdir=str(HOME),defaultextension="."+ext,filetypes=[(ext.upper(),"*."+ext)])

    def save(self,another=False):
        p = self.p
        path = self.dialog("pixel",True) if another or not p.path else p.path
        if not path:
            return False
        data = p.dump()
        write_file(path,data)
        p.path,p.saved = Path(path),data
        self.refresh()
        self.note(f"Saved {path}")
        return True

    def open_file(self):
        path = self.dialog("pixel")
        if path:
            p = Project()
            p.load(Path(path).read_text(encoding="utf8"))
            p.path,p.saved = Path(path),p.dump()
            self.open_doc(p)

    def import_png(self,path=None):
        path = path or self.dialog("png")
        if path:
            p = Project()
            p.import_png(path)
            self.open_doc(p)

    def export(self,sheet=False):
        path = self.dialog("png",True)
        if path:
            self.p.export(path,sheet,self.scale)
            folder = Path(path).parent
            if folder not in self.library:
                self.library.append(folder)
            self.note(f"Exported {path}")

    def browse(self):
        win = tk.Toplevel(self.root)
        win.title("Sprite library")
        win.configure(bg=PANEL)
        folder = tk.StringVar(value=str(self.library[-1]))
        tk.OptionMenu(win,folder,*map(str,self.library)).pack(fill="x")
        box = tk.Listbox(win,width=55,height=10,exportselection=False)
        box.pack()
        preview = canvas(win,200,180)
        paths = []
        def reload(*args):
            paths[:] = sorted(Path(folder.get()).glob("*.png"))
            box.delete(0,"end")
            preview.delete("all")
            for path in paths:
                box.insert("end",path.name)
        def selected():
            if box.curselection():
                return paths[box.curselection()[0]]
        def show(e):
            if selected():
                im = pygame.image.load(str(selected()))
                w,h = im.get_size()
                preview.pic = photo(pygame.transform.scale(im,(max(1,w*170//max(w,h)),max(1,h*170//max(w,h)))))
                preview.delete("all")
                preview.create_image(100,90,image=preview.pic)
        def add():
            path = filedialog.askdirectory(parent=win)
            if path:
                if Path(path) in self.library:
                    self.library.remove(Path(path))
                win.destroy()
                self.library.append(Path(path))
                self.browse()
        def rename():
            path = selected()
            if path:
                name = simpledialog.askstring("Rename PNG","New sprite name",initialvalue=path.stem,parent=win)
                if name and Path(name).name==name:
                    new = path.with_name(name+".png")
                    if new.exists():
                        return messagebox.showerror("Rename","Filename already exists.")
                    path.rename(new)
                    reload()
        box.bind("<<ListboxSelect>>",show)
        folder.trace_add("write",reload)
        reload()
        row = panel(win)
        button(row,"Add folder",add)
        button(row,"Rename",rename)
        button(row,"Import",lambda:self.import_png(selected()) if selected() else None)

    def autosave(self):
        try:
            dirty = []
            for p in self.docs:
                data = self.before[0] if self.drag and p is self.p else p.dump()
                if data!=p.saved:
                    dirty.append(data)
            write_file(RECOVERY,json.dumps(dirty))
            self.settings()
        finally:
            self.root.after(15000,self.autosave)

    def settings(self):
        write_file(SETTINGS,json.dumps([self.recent,self.favourites,list(map(str,self.library))]))

    def close(self):
        p = self.p
        if p.dump()!=p.saved:
            choice = messagebox.askyesnocancel("Close project","Save changes before closing?")
            if choice is None or (choice and not self.save()):
                return False
        self.docs.remove(p)
        if self.docs:
            self.switch(self.docs[-1])
        else:
            self.open_doc(Project())
        return True

    def quit(self):
        self.stop()
        for p in list(self.docs):
            self.switch(p)
            if not self.close():
                return
        self.settings()
        write_file(RECOVERY,"[]")
        self.root.destroy()

    def help(self):
        messagebox.showinfo("Pixel Art Studio",
            "B brush   E eraser   G fill   I picker   L line   R rectangle   C circle   S select\n"
            "M mirror   Space play/pause   Ctrl+Z/Y undo/redo   Ctrl+S/O save/open\n\n"
            "Drag a selection, then drag inside to move it. Ctrl+C/V copies and pastes. "
            "Clear or Delete affects the selection or visible active layer.\n\n"
            "Smaller sizes hide outer pixels. Tiles wraps brushes and fills across edges. "
            "Use the mouse wheel to zoom and right-drag to pan. Right-click a favourite to remove it.\n\n"
            "Layers are shared across frames. Onion shows the previous frame. "
            "Sheet exports all frames left to right. PNG imports open a new tab and fit within 64 × 64. "
            "Save .pixel files for editable projects. Unsaved changes autosave every 15 seconds.")


def create_root():
    try:
        return tk.Tk()
    except tk.TclError as error:
        if "init.tcl" not in str(error):
            raise
        # Some Windows Python builds distribute Tcl/Tk scripts as ZIP files.
        cache = tempfile.TemporaryDirectory()
        for lib in ("tcl","tk"):
            archive = next(Path(sys.base_prefix,"tcl").glob(f"lib{lib}*.zip"),None)
            if not archive:
                cache.cleanup()
                raise
            with zipfile.ZipFile(archive) as scripts:
                scripts.extractall(cache.name)
            os.environ[lib.upper()+"_LIBRARY"] = str(Path(cache.name,lib+"_library"))
        root = tk.Tk()
        root.script_cache = cache
        return root


if __name__ == "__main__":
    root = create_root()
    root.report_callback_exception = lambda kind,error,tb: messagebox.showerror("Pixel Art Studio",str(error))
    Studio(root)
    root.mainloop()

