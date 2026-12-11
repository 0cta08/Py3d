import random
import threading
import tkinter as tk
from types import FunctionType



def intToHexadecimal(i:int):
    if i == 0:
        return "0"
    ret = ""
    digitList = ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "a", "b", "c", "d", "e", "f")
    while i>0:
        ret = digitList[i%16]+ret
        i = int(i/16)
    return ret
def rgbToHexadecimal(t:tuple[int, int, int]):
    r = intToHexadecimal(t[0])
    g = intToHexadecimal(t[1])
    b = intToHexadecimal(t[2])
    if len(r)<2:
        r = "0"+r
    if len(g)<2:
        g = "0"+g
    if len(b)<2:
        b = "0"+b
    return r+g+b

class inputHandler:
    def __init__(self, absKey:bool = True):
        self.keys:dict[str, bool] = {}
        self.absKey=absKey
        self.mouse:dict[int, bool] = {}
        self.screen = None
    def getPressed(self, keyname:str):
        if self.absKey:
            k=keyname.lower()
        else:
            k = keyname
        if k in self.keys:
            return self.keys[keyname]
        else:
            self.keys[keyname] = False
            return False
    def press(self, keyname:str):
        if self.absKey:
            self.keys[keyname.lower()] = True
        else:
            self.keys[keyname] = True

    def release(self, keyname:str):
        if self.absKey:
            self.keys[keyname.lower()] = False
        else:
            self.keys[keyname] = False

    def pressEvent(self, keyevent:tk.Event):
        if self.absKey:
            self.keys[keyevent.keysym.lower()] = True
        else:
            self.keys[keyevent.keysym] = True

    def releaseEvent(self, keyevent:tk.Event):
        if self.absKey:
            self.keys[keyevent.keysym.lower()] = False
        else:
            self.keys[keyevent.keysym] = False
    
    def mousePressEvent(self, event:tk.Event):
        self.mouse[event.num] = True

    def mouseReleaseEvent(self, event:tk.Event):
        self.mouse[event.num] = True

    def getMousePressed(self, button:int):
        if button in self.mouse.keys():
            return self.mouse[button]
        else:
            self.mouse[button] = False
            return False
    
    def getMousePos(self):
        if type(self.screen) == tk.Tk:
            return self.screen.winfo_pointerxy()
        else:
            return None

    def bindAll(self, screen:tk.Tk):
        self.screen = screen
        screen.bind("<KeyPress>", self.pressEvent)
        screen.bind("<KeyRelease>", self.releaseEvent)
        screen.bind("<ButtonPress>", self.mousePressEvent)
        screen.bind("<ButtonRelease>", self.mouseReleaseEvent)
                    



class Screen:
    def __init__(self, resolution:tuple[int, int], main:FunctionType, args:dict = {}, tickrate:int = 10, background:tuple[int, int, int] = (0, 0, 0), autoclear:bool = False, absKey:bool=True, autostart:bool = True):
        self.xsize = resolution[0]
        self.ysize = resolution[1]
        self.autoclear = autoclear
        self.screen = tk.Tk()
        self.screen.anchor(tk.CENTER)
        self.screen.geometry(f"{self.xsize}x{self.ysize}")
        self.pixels = {}
        self.canvas = tk.Canvas(self.screen, width=self.xsize, height=self.ysize)
        self.canvas.anchor(tk.CENTER)
        self.screen.configure(background=f"#{rgbToHexadecimal(background)}", highlightthickness=0)
        self.canvas.configure(background=f"#{rgbToHexadecimal(background)}")
        self.canvas.pack(anchor=tk.CENTER, fill=tk.BOTH, expand=True)
        self.tickrate = tickrate
        self.input = inputHandler(absKey)
        self.input.bindAll(self.screen)
        self.args = args
        if callable(main) and self.tickrate>0:
            self.main = main
        else:
            raise ValueError
        if autostart:
            self.start()
    def start(self):
        self.args["s"] = self
        self.screen.after(self.tickrate, self.update, self.args)
        self.screen.mainloop()
    def update(self, args:dict):
        if self.autoclear:
            self.canvas.delete("all")
        self.main(**args)
        self.screen.after(self.tickrate, self.update, args)


class lineSegment:
    def __init__(self, start: tuple[int | float, int | float], end: tuple[int | float, int | float]):
        self.p1 = start
        self.p2 = end
        self.maxX = max(self.p1[0], self.p2[0])
        self.minX = min(self.p1[0], self.p2[0])
        self.maxY = max(self.p1[1], self.p2[1])
        self.minY = min(self.p1[1], self.p2[1])
        self.dx = self.maxX - self.minX
        self.dy = self.maxY - self.minY


class polygon:
    def __init__(self, points: list[tuple[int|float, int|float]]):
        self.points = points
        self.edges = []
        for p in range(len(self.points) - 1):
            self.edges.append(lineSegment(points[p], points[p + 1]))
        self.edges.append(lineSegment(points[len(self.points) - 1], points[0]))

    def render(self, screen:Screen, fillcolor:tuple[int, int, int], edgecolor:tuple[int, int, int] = (0, 0, 0), edgethickness:int = 0):
        screen.canvas.create_polygon(self.edges, fill=f"#{rgbToHexadecimal(fillcolor)}", outline=f"#{rgbToHexadecimal(edgecolor)}", width=edgethickness)