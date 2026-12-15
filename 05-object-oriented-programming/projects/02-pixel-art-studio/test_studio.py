import main as m
from pathlib import Path
from types import SimpleNamespace
import tempfile
import pygame
import unittest


class StudioTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        m.RECOVERY = self.folder/"recovery.json"
        m.SETTINGS = self.folder/"settings.json"
        root = m.create_root()
        root.withdraw()
        self.addCleanup(root.destroy)
        self.app = m.Studio(root)
        root.update()
        self.app.cell = 10
        self.app.origin = (0,0)

    def test_palette_and_animation(self):
        a = self.app
        p = a.p
        red,blue = (255,0,0,255),(0,0,255,255)
        a.use_colour(red)
        a.favourite()
        a.dialog = lambda *args:str(self.folder/"colours.palette")
        a.palette(True)
        a.favourites.clear()
        a.palette(False)
        self.assertEqual(a.favourites,[red])
        a.edit(lambda:p.put((0,0),red))
        a.edit(lambda:p.add_frame(False))
        a.edit(lambda:p.put((0,0),blue))
        a.choose_frame(0)
        a.play()
        self.assertEqual(p.frame,1)
        a.stop()
        path = self.folder/"sheet.png"
        p.export(path,True)
        sheet = pygame.image.load(str(path))
        self.assertEqual(tuple(sheet.get_at((0,0))),red)
        self.assertEqual(tuple(sheet.get_at((16,0))),blue)
        a.delete_frame()
        a.history(True)
        self.assertEqual(len(p.frames),2)

    def test_editor(self):
        a = self.app
        p = a.p
        def draw(tool,x,y,u,v):
            a.set_tool(tool)
            def event(i,j):
                return SimpleNamespace(x=a.origin[0]+i*a.cell,y=a.origin[1]+j*a.cell)
            a.press(event(x,y))
            a.release(event(u,v))
        draw("Brush",0,0,15,0)
        self.assertEqual(len(p.pixels),16)
        a.history(True)
        self.assertFalse(p.pixels)
        a.history(False)
        draw("Eraser",0,0,1,0)
        self.assertEqual(len(p.pixels),14)
        draw("Select",2,0,4,0)
        draw("Select",2,0,2,2)
        self.assertIn((2,2),p.pixels)
        a.copy()
        a.paste()
        self.assertIn((3,3),p.pixels)
        a.clear()
        for tool in ("Line","Rectangle","Circle","Fill","Picker"):
            draw(tool,1,1,6,6)
        a.toggle("Tiles")
        a.toggle("Mirror")
        a.set_width(4)
        a.clear()
        draw("Brush",0,0,0,0)
        self.assertIn((15,15),p.pixels)
        for k in ("Flip X","Flip Y","Rotate"):
            a.layer_action(k)
        a.edit(lambda:p.add_layer("Test"))
        a.use_colour((255,0,0,128))
        draw("Brush",8,8,8,8)
        self.assertEqual(p.render().get_at((8,8)).a,128)
        a.layer_action("Hide/show")
        self.assertEqual(p.render().get_at((8,8)).a,0)
        a.layer_action("Hide/show")
        a.edit(lambda:p.add_frame(True))
        a.toggle("Onion")
        a.play()
        a.stop()
        a.autosave()
        restored = m.Project()
        restored.load(m.json.loads(m.RECOVERY.read_text())[0])
        self.assertEqual(restored.dump(),p.dump())
        a.dialog = lambda *args:str(self.folder/"test.pixel")
        a.save()
        a.open_file()
        self.assertEqual(a.p.dump(),p.dump())
        for size in (16,32,64):
            a.sizes[size].invoke()
            for sheet in (True,False):
                file = self.folder/"sprite.png"
                a.p.export(file,sheet,2)
                img = pygame.image.load(str(file))
                self.assertEqual(img.get_size(),(size*(4 if sheet else 2),size*2))
                self.assertEqual(img.get_at((16,16)).a,128)
                self.assertEqual(img.get_at((10,10)).a,0)
        a.import_png(file)
        self.assertEqual(a.p.size,64)


if __name__=="__main__":
    unittest.main()

