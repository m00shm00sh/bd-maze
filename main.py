from dataclasses import dataclass
from itertools import pairwise
from random import choice
from time import sleep
from tkinter import Tk, BOTH, Canvas

@dataclass
class Point:
    x: int
    y: int

    def __iter__(self):
        return iter([self.x, self.y])

@dataclass
class Line:
    p1: Point
    p2: Point

    def draw(self, c: Canvas, fill: str):
        c.create_line(*self.p1, *self.p2, fill=fill, width=2)

class Window:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        root = Tk()
        root.title("02a-Maze")
        root.protocol("WM_DELETE_WINDOW", self.close)
        canvas = Canvas(root, width=self.width, height=self.height)
        canvas.configure(bg='white')
        canvas.pack()
        self.rwin = root
        self.canvas = canvas
        self.running = None

    def wait_for_close(self):
        self.running = True
        while self.running:
            self.redraw()
            sleep(0.1)

    def close(self):
        self.running = None

    def redraw(self):
        self.rwin.update_idletasks()
        self.rwin.update()

    def draw_line(self, l: Line, fill_color: str):
        l.draw(self.canvas, fill_color)

class Cell:
    def __init__(self, win: Window, **kw):
        self.win = win
        for w in ['left', 'right', 'top', 'bottom']:
            setattr(self, f"has_{w}_wall", True)
        for p in ["x1", "x2", "y1", "y2"]:
            setattr(self, p, kw.get(p, -1))
        self.visited = False

    def draw(self, *a):
        if a:
            if len(a) != 4:
                raise ValueError('draw: supply 0 or all points')
            self.x1, self.y1, self.x2, self.y2 = a
        else:
            if self.x1 == self.y1 and self.y1 == self.x2 and self.x2 == self.y2 and self.y2 == -1:
                raise ValueError('draw: no initial points to draw')

        def do_draw(x1, y1, x2, y2, col):
            self.win.draw_line(Line(Point(x1, y1), Point(x2, y2)), col)

        do_draw(self.x1, self.y1, self.x1, self.y2, "black" if self.has_left_wall else "white")
        do_draw(self.x2, self.y1, self.x2, self.y2, "black" if self.has_right_wall else "white")
        do_draw(self.x1, self.y1, self.x2, self.y1, "black" if self.has_top_wall else "white")
        do_draw(self.x1, self.y2, self.x2, self.y2, "black" if self.has_bottom_wall else "white")

    def draw_move(self, to_cell):
        c1 = Point((self.x1+self.x2)//2, (self.y1+self.y2)//2)
        c2 = Point((to_cell.x1+to_cell.x2)//2, (to_cell.y1+to_cell.y2)//2)
        col = "red"
        self.win.draw_line(Line(c1, c2), col)

class Maze:
    def __init__(self, x1, y1, ncol, nrow, xsiz, ysiz, win):
        self.x1 = x1
        self.y1 = y1
        self.ncol = ncol
        self.nrow = nrow
        self.xsiz = xsiz
        self.ysiz = ysiz
        self.win = win
        self.cells = None
        self.create_cells()
        self.break_ends()
        self.do_break_dfs(0, 0)
        self.reset_visited()
        self.animate() 
    
    def cells_iter(self):
        for r in self.cells:
            for c in r:
                yield c

    def create_cells(self):
        def do_row(ri=0):
            x1 = self.x1
            y1 = self.y1 + self.ysiz * ri
            row = [Cell(self.win, x1=x1+self.xsiz*ci, x2=x1+self.xsiz*(ci+1), y1=y1, y2=y1+self.ysiz) for ci in range(self.ncol)]
            return row
        self.cells = [do_row(ri) for ri in range(self.nrow)]

        for c in self.cells_iter():
            c.draw()
            self.animate()

    def animate(self):
        self.win.redraw()
        sleep(0.005)

    def break_ends(self):
        self.cells[0][0].has_top_wall = False
        self.cells[-1][-1].has_bottom_wall = False
        self.cells[0][0].draw()
        self.cells[-1][-1].draw()
        self.animate() 

    def reset_visited(self):
        for c in self.cells_iter():
            c.visited = False

    def available_neighbors_for_break(self, x, y):
        n = []
        if x > 0 and not self.cells[y][x-1].visited:
            n.append('left')
        if y > 0 and not self.cells[y-1][x].visited:
            n.append('up')
        if x < self.ncol - 1 and not self.cells[y][x+1].visited:
            n.append('right')
        if y < self.nrow - 1 and not self.cells[y+1][x].visited:
            n.append('down')
        return n
        
    def available_neighbors_for_solve(self, x, y):
        n = []
        if x > 0 and not self.cells[y][x-1].visited and not self.cells[y][x].has_left_wall:
            n.append('left')
        if y > 0 and not self.cells[y-1][x].visited and not self.cells[y][x].has_top_wall:
            n.append('up')
        if x < self.ncol - 1 and not self.cells[y][x+1].visited and not self.cells[y][x].has_right_wall:
            n.append('right')
        if y < self.nrow - 1 and not self.cells[y+1][x].visited and not self.cells[y][x].has_bottom_wall:
            n.append('down')
        return n
        
    def do_break_dfs(self, x, y):
        self.cells[y][x].visited = True
        nx, ny = x, y
        n = None
        while (n := self.available_neighbors_for_break(x, y)):
            match (c := choice(n)):
                case 'left':
                    nx = x - 1
                    self.cells[y][x].has_left_wall = False
                    self.cells[y][nx].has_right_wall = False
                case 'up':
                    ny = y - 1
                    self.cells[y][x].has_top_wall = False
                    self.cells[ny][x].has_bottom_wall = False
                case 'right':
                    nx = x + 1
                    self.cells[y][x].has_right_wall = False
                    self.cells[y][nx].has_left_wall = False
                case 'down':
                    ny = y + 1
                    self.cells[y][x].has_bottom_wall = False
                    self.cells[ny][x].has_top_wall = False
                case _:
                    raise RuntimeError(f'unexpected choice: {c}')
            self.do_break_dfs(nx, ny)
        if not n:
            self.cells[y][x].draw()

    def do_solve_bfs(self):
        q = [[[0, 0], []]]
        while (n := (q.pop() if q else None)):
            xy, path = n
            y, x = xy
            self.cells[y][x].visited = True
            if x == self.ncol - 1 and y == self.nrow - 1:
                for p1, p2 in pairwise(path):
                    self.cells[p1[0]][p1[1]].draw_move(self.cells[p2[0]][p2[1]])
                return True
            all_next = self.available_neighbors_for_solve(x, y)
            for next_ in all_next:
                nx, ny = x, y
                match next_:
                    case 'left':
                        nx = x-1
                    case 'up':
                        ny=y-1
                    case 'right':
                        nx=x+1
                    case 'down':
                        ny=y+1
                    case _:
                        raise RuntimeError(f'unexpected option: {next_}')
                q.append([[ny, nx], path + [[y,x]]])
        if not n:
            return False
            
    def solve(self):
        return self.do_solve_bfs()
        

win = Window(800, 600)
m = Maze(12, 12, 31, 23, 25, 25, win)
sleep(1)
m.solve()
win.wait_for_close()

