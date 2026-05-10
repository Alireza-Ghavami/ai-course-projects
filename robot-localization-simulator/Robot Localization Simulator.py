import tkinter as tk
from tkinter import ttk, messagebox
import random
from collections import deque
import heapq
import math
import gettext
import os
from typing import List, Set, Tuple, Optional, Deque, Dict

# ---------- Internationalization ----------
def setup_i18n(lang='en'):
    try:
        localedir = os.path.join(os.path.dirname(__file__), 'locale')
        t = gettext.translation('robot_localization', localedir=localedir, languages=[lang], fallback=True)
        t.install()
        return t.gettext
    except Exception:
        return gettext.gettext

_ = setup_i18n()

def set_language(lang):
    global _
    _ = setup_i18n(lang)
    if hasattr(LocalizationApp, 'instance') and LocalizationApp.instance:
        LocalizationApp.instance.toggle_language_callback()

# ---------- نقشه‌های پیش‌فرض ----------
maps: List[Tuple[str, int, int, List[List[int]]]] = [
    ("Empty Room", 6, 6, [
        [0,0,0,0,0,0],
        [0,0,0,0,0,0],
        [0,0,0,0,0,0],
        [0,0,0,0,0,0],
        [0,0,0,0,0,0],
        [0,0,0,0,0,0],
    ]),
    ("Classic Corridor", 6, 6, [
        [0,0,0,0,0,0],
        [1,1,1,1,1,0],
        [0,0,0,0,1,0],
        [0,1,1,0,1,0],
        [0,1,0,0,0,0],
        [0,0,0,1,1,0],
    ]),
    ("Office Layout", 6, 6, [
        [0,0,1,0,0,0],
        [0,0,1,0,1,0],
        [1,0,0,0,1,0],
        [0,0,1,0,0,0],
        [0,1,1,0,0,0],
        [0,0,0,0,0,0],
    ]),
    ("Simple Maze", 7, 7, [
        [0,0,0,0,0,0,0],
        [0,1,1,0,1,1,0],
        [0,0,1,0,0,1,0],
        [0,1,0,0,1,0,0],
        [0,1,1,1,1,0,0],
        [0,0,0,0,1,0,0],
        [0,1,0,0,0,0,0],
    ]),
    ("Divided Room", 6, 6, [
        [0,0,0,0,0,0],
        [0,1,1,0,1,0],
        [0,1,0,0,1,0],
        [0,0,0,1,0,0],
        [0,1,1,0,0,0],
        [0,0,0,0,0,0],
    ]),
    ("C-shaped Maze", 6, 6, [
        [0,0,0,0,0,0],
        [0,1,1,1,1,0],
        [0,1,0,0,1,0],
        [0,1,0,0,1,0],
        [0,1,1,1,1,0],
        [0,0,0,0,0,0],
    ]),
    ("6x18 Corridor Map", 6, 18, [
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,0,0,0,0,1,0,0,0,0,1,1,0,0,0,1,0,1],
        [1,1,1,0,0,1,0,1,1,0,1,0,1,0,1,1,1,1],
        [1,1,0,0,0,1,0,1,1,0,0,0,0,0,1,1,0,1],
        [1,0,0,1,0,0,0,1,0,0,0,0,1,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    ]),
]

def get_cell_size(rows: int = 6) -> int:
    return 45 if rows >= 12 else 60

# ---------- متغیرهای سراسری ----------
map_rows: int = 6
map_cols: int = 6
world_map: List[List[int]] = []
obstacles: Set[Tuple[int, int]] = set()
free_cells: List[Tuple[int, int]] = []
cell_size: int = get_cell_size()

def load_map_from_matrix(_name: str, rows: int, cols: int, matrix: List[List[int]]) -> None:
    global map_rows, map_cols, world_map, obstacles, free_cells, cell_size
    map_rows, map_cols = rows, cols
    world_map = [row[:] for row in matrix]
    obstacles = {(r, c) for r in range(rows) for c in range(cols) if world_map[r][c] == 1}
    free_cells = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in obstacles]
    cell_size = get_cell_size(rows)

def load_map(index: int) -> None:
    name, rows, cols, matrix = maps[index]
    load_map_from_matrix(name, rows, cols, matrix)

load_map(0)

def get_percept(r: int, c: int) -> str:
    dirs: List[str] = []
    if r-1 < 0 or (r-1, c) in obstacles: dirs.append('N')
    if r+1 >= map_rows or (r+1, c) in obstacles: dirs.append('S')
    if c+1 >= map_cols or (r, c+1) in obstacles: dirs.append('E')
    if c-1 < 0 or (r, c-1) in obstacles: dirs.append('W')
    return ''.join(dirs) if dirs else 'None'

def move(r: int, c: int) -> Tuple[int, int]:
    d = random.choice(['N','S','E','W'])
    nr, nc = r, c
    if d == 'N': nr = r-1
    elif d == 'S': nr = r+1
    elif d == 'E': nc = c+1
    elif d == 'W': nc = c-1
    if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
        return nr, nc
    return r, c

def predict(belief_set: Set[Tuple[int, int]]) -> Set[Tuple[int, int]]:
    new_belief: Set[Tuple[int, int]] = set()
    for (r, c) in belief_set:
        for dr, dc in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                new_belief.add((nr, nc))
            else:
                new_belief.add((r, c))
    return new_belief

def update(belief_set: Set[Tuple[int, int]], percept: str) -> Set[Tuple[int, int]]:
    return {(r, c) for (r, c) in belief_set if get_percept(r, c) == percept}

# ---------- الگوریتم‌های مسیریابی ----------
def bfs_path(start: Tuple[int,int], goal: Tuple[int,int]) -> Optional[List[Tuple[int,int]]]:
    if start == goal:
        return [start]
    queue: Deque[Tuple[int,int]] = deque([start])
    visited: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            break
        r, c = current
        for dr, dc in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            neighbor = (nr, nc)
            if 0 <= nr < map_rows and 0 <= nc < map_cols and neighbor not in obstacles and neighbor not in visited:
                visited[neighbor] = current
                queue.append(neighbor)
    if goal not in visited:
        return None
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = visited[node]
    path.reverse()
    return path

def dfs_path(start: Tuple[int,int], goal: Tuple[int,int]) -> Optional[List[Tuple[int,int]]]:
    stack: List[Tuple[Tuple[int, int], List[Tuple[int, int]]]] = [(start, [start])]
    visited: Set[Tuple[int, int]] = set()
    while stack:
        node, path = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        if node == goal:
            return path
        r, c = node
        for dr, dc in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            neighbor = (nr, nc)
            if 0 <= nr < map_rows and 0 <= nc < map_cols and neighbor not in obstacles and neighbor not in visited:
                stack.append((neighbor, path + [neighbor]))
    return None

def iddfs_path(start: Tuple[int,int], goal: Tuple[int,int]) -> Optional[List[Tuple[int,int]]]:
    def dls(node, depth, path, visited):
        if depth == 0:
            return node == goal, path
        if node == goal:
            return True, path
        r, c = node
        for dr, dc in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            neighbor = (nr, nc)
            if 0 <= nr < map_rows and 0 <= nc < map_cols and neighbor not in obstacles and neighbor not in visited:
                visited.add(neighbor)
                found, p = dls(neighbor, depth-1, path + [neighbor], visited)
                if found:
                    return True, p
                visited.remove(neighbor)
        return False, path
    max_depth = map_rows * map_cols
    for depth in range(1, max_depth+1):
        visited: Set[Tuple[int, int]] = {start}
        found, path = dls(start, depth, [start], visited)
        if found:
            return path
    return None

def astar_path(start: Tuple[int,int], goal: Tuple[int,int]) -> Optional[List[Tuple[int,int]]]:
    if start == goal:
        return [start]
    def h(a, b): return abs(a[0]-b[0]) + abs(a[1]-b[1])
    open_set = []
    heapq.heappush(open_set, (0 + h(start, goal), 0, id(start), start))
    came_from: Dict[Tuple[int, int], Tuple[int, int]] = {}
    g_score: Dict[Tuple[int, int], int] = {start: 0}
    while open_set:
        _, current_g, _, current = heapq.heappop(open_set)
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path
        r, c = current
        for dr, dc in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr, c+dc
            neighbor = (nr, nc)
            if not (0 <= nr < map_rows and 0 <= nc < map_cols) or neighbor in obstacles:
                continue
            tentative_g = g_score[current] + 1
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f = tentative_g + h(neighbor, goal)
                heapq.heappush(open_set, (f, tentative_g, id(neighbor), neighbor))
    return None

def genetic_algorithm_path(start: Tuple[int,int], goal: Tuple[int,int],
                           pop_size: int = 50, mutation_rate: float = 0.05,
                           max_generations: int = 200) -> Optional[List[Tuple[int,int]]]:
    max_len = map_rows * map_cols
    moves = [(-1,0),(1,0),(0,1),(0,-1)]
    def decode(chrom):
        pos = start
        path = [pos]
        for m in chrom:
            if pos == goal: break
            dr, dc = moves[m]
            nr, nc = pos[0]+dr, pos[1]+dc
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                pos = (nr, nc)
                path.append(pos)
            else:
                break
        return path, pos

    def fitness(chrom):
        _, final_pos = decode(chrom)
        return abs(final_pos[0]-goal[0]) + abs(final_pos[1]-goal[1])

    population = [[random.randint(0,3) for _ in range(max_len)] for _ in range(pop_size)]
    best_chrom = None
    best_fit = float('inf')
    for _ in range(max_generations):
        fits = [fitness(c) for c in population]
        for i, f in enumerate(fits):
            if f < best_fit:
                best_fit = f
                best_chrom = population[i][:]
                if best_fit == 0:
                    path, _ = decode(best_chrom)
                    idx = path.index(goal) if goal in path else len(path)
                    return path[:idx+1]
        sorted_idx = sorted(range(pop_size), key=lambda i: fits[i])
        new_pop = [population[sorted_idx[0]][:], population[sorted_idx[1]][:]]
        while len(new_pop) < pop_size:
            i1, i2 = random.sample(range(pop_size), 2)
            p1 = population[i1] if fits[i1] < fits[i2] else population[i2]
            i1, i2 = random.sample(range(pop_size), 2)
            p2 = population[i1] if fits[i1] < fits[i2] else population[i2]
            point = random.randint(1, max_len-1)
            c1 = p1[:point] + p2[point:]
            c2 = p2[:point] + p1[point:]
            for chrom in (c1, c2):
                for idx in range(max_len):
                    if random.random() < mutation_rate:
                        chrom[idx] = random.randint(0,3)
            new_pop.append(c1)
            if len(new_pop) < pop_size:
                new_pop.append(c2)
        population = new_pop
    if best_chrom:
        path, _ = decode(best_chrom)
        if path and path[-1] == goal:
            return path
    return None

# ========== کلاس اصلی ==========
class LocalizationApp:
    ALGORITHMS = [
        "Random", "Biased Random", "Greedy",
        "Simulated Annealing", "Local Beam",
        "BFS", "DFS", "IDDFS", "UCS", "A*", "Genetic Algorithm"
    ]
    instance = None

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(True, True)
        try:
            self.root.state('zoomed')
        except:
            self.root.attributes('-zoomed', True)

        # ----- بارگذاری آیکن از logo.png (جایگزین iconbitmap) -----
        self.icon_img = None
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, 'logo.png')
            self.icon_img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, self.icon_img)
        except tk.TclError:
            pass   # در صورت نبود فایل، بی‌صدا ادامه می‌دهیم

        self.current_lang = 'en'
        LocalizationApp.instance = self

        self.editor_mode = False
        self.edit_rows = tk.StringVar(value="6")
        self.edit_cols = tk.StringVar(value="6")
        self.destination_mode = False
        self.destination_pos: Optional[Tuple[int, int]] = None
        self.reached_destination = False
        self.selected_algo = tk.StringVar()
        self.current_path: Optional[List[Tuple[int,int]]] = None
        self.path_index = 0
        self.ga_pop_var = tk.StringVar(value="50")
        self.ga_mut_var = tk.StringVar(value="0.05")
        self.ga_gen_var = tk.StringVar(value="200")
        self.auto_playing = False
        self.auto_timer_id: Optional[str] = None
        self._sa_temp: float = 10.0

        self.true_pos: Tuple[int, int] = (0, 0)
        self.belief: Set[Tuple[int, int]] = set()
        self.belief_after_move: Set[Tuple[int, int]] = set()
        self.belief_step_index = 0
        self.last_percept: Optional[str] = None
        self.editor_grid: List[List[int]] = []

        self.algo_names_original = self.ALGORITHMS
        self.algo_display_names = []
        self.algo_from_display = {}
        self.map_names_original = []
        self.map_display_names = []

        self.build_ui()
        self.reset_simulation()

    def toggle_language_callback(self):
        self.stop_auto()
        self.build_ui()
        self.draw()

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        if self.current_lang == 'fa':
            self.root.option_add("*TCombobox*Listbox.justify", "right")
            self.root.option_add('*TCombobox*Entry.anchor', 'e')
        else:
            self.root.option_add("*TCombobox*Listbox.justify", "left")
            self.root.option_add('*TCombobox*Entry.anchor', 'w')

        self.root.option_add("*TCombobox*Listbox.background", "#2d2d2d")
        self.root.option_add("*TCombobox*Listbox.foreground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#505050")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        try:
            self.root.tk.call('set', 'tk::dialog::useRTL', 1 if self.current_lang == 'fa' else 0)
        except tk.TclError:
            pass

        self.root.title(_("Robot Localization - Ghavami"))

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#1e1e1e")
        self.style.configure("TLabel", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10))
        self.style.configure("TButton", background="#3a3a3a", foreground="#ffffff", borderwidth=1, font=("Segoe UI", 10, "bold"))
        self.style.map("TButton", background=[("active", "#505050")])
        self.style.configure("TEntry", fieldbackground="#2d2d2d", foreground="#ffffff", insertcolor="#ffffff")
        self.style.configure("TCombobox", fieldbackground="#2d2d2d", background="#3a3a3a", foreground="#ffffff", arrowcolor="#ffffff")
        self.style.map("TCombobox", fieldbackground=[("readonly", "#2d2d2d")], background=[("readonly", "#3a3a3a")], foreground=[("readonly", "#ffffff")])

        if self.current_lang == 'fa':
            self.style.configure("RTL.TEntry", anchor='e')
        else:
            self.style.configure("RTL.TEntry", anchor='w')

        self.style.configure("Red.TButton", background="#8B0000", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        self.style.map("Red.TButton", background=[("active", "#a04040")])
        self.style.configure("Green.TButton", background="#2D6A4F", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        self.style.map("Green.TButton", background=[("active", "#3d8b63")])
        self.style.configure("Yellow.TButton", background="#8B8B00", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        self.style.map("Yellow.TButton", background=[("active", "#bdbd00")])
        self.style.configure("Cyan.TButton", background="#008B8B", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        self.style.map("Cyan.TButton", background=[("active", "#20B2AA")])

        main_side = tk.LEFT if self.current_lang == 'en' else tk.RIGHT

        # ========== نوار ابزار بالا ==========
        top_bar = ttk.Frame(self.root, padding="10 5")
        top_bar.pack(fill=tk.X)

        btn_side = tk.RIGHT if self.current_lang == 'fa' else tk.LEFT
        lang_btn = ttk.Button(top_bar, text="FA | EN", command=self.toggle_language)
        lang_btn.pack(side=btn_side, padx=10)
        about_btn = ttk.Button(top_bar, text=_("About"), command=self.show_about)
        about_btn.pack(side=btn_side, padx=10)

        ttk.Label(top_bar, text=_("Map:")).pack(side=main_side, padx=(0,5))
        self.map_names_original = [m[0] for m in maps]
        self.map_display_names = [_(name) for name in self.map_names_original] + [_("Custom (edit)")]
        self.map_var = tk.StringVar(value=self.map_display_names[0])
        self.map_combo = ttk.Combobox(top_bar, textvariable=self.map_var, values=self.map_display_names, state="readonly", width=22)
        self.map_combo.pack(side=main_side, padx=5)
        self.map_combo.bind("<<ComboboxSelected>>", self._on_map_combo)

        self.btn_edit_toggle = ttk.Button(top_bar, text=_("✎ Edit Map"), command=self.toggle_editor, style="Yellow.TButton")
        self.btn_edit_toggle.pack(side=main_side, padx=10)

        self.btn_move = ttk.Button(top_bar, text=_("1) Move"), command=self.step_move, style="TButton")
        self.btn_move.pack(side=main_side, padx=5)
        self.btn_predict = ttk.Button(top_bar, text=_("2) Predict"), command=self.step_predict, state=tk.DISABLED, style="Red.TButton")
        self.btn_predict.pack(side=main_side, padx=5)
        self.btn_update = ttk.Button(top_bar, text=_("3) Update"), command=self.step_update, state=tk.DISABLED, style="Red.TButton")
        self.btn_update.pack(side=main_side, padx=5)
        self.btn_reset = ttk.Button(top_bar, text=_("Reset"), command=self.reset_simulation, style="TButton")
        self.btn_reset.pack(side=main_side, padx=10)

        self.btn_auto = ttk.Button(top_bar, text=_("▶ Auto Cycle"), command=self.toggle_auto, style="Green.TButton")
        self.btn_auto.pack(side=main_side, padx=(0,5))

        speed_frame = ttk.Frame(top_bar)
        speed_frame.pack(side=main_side, padx=5)

        if self.current_lang == 'fa':
            ttk.Label(speed_frame, text=_("Speed (ms):")).pack(side=tk.RIGHT)
            self.speed_var = tk.StringVar(value="1000")
            vcmd = (self.root.register(self._validate_int), '%P')
            self.speed_entry = ttk.Entry(speed_frame, textvariable=self.speed_var, width=6,
                                         validate='key', validatecommand=vcmd, style="RTL.TEntry")
            self.speed_entry.pack(side=tk.RIGHT, padx=2)
        else:
            ttk.Label(speed_frame, text=_("Speed (ms):")).pack(side=tk.LEFT)
            self.speed_var = tk.StringVar(value="1000")
            vcmd = (self.root.register(self._validate_int), '%P')
            self.speed_entry = ttk.Entry(speed_frame, textvariable=self.speed_var, width=6,
                                         validate='key', validatecommand=vcmd, style="RTL.TEntry")
            self.speed_entry.pack(side=tk.LEFT, padx=2)

        self.btn_destination = ttk.Button(top_bar, text=_("📍 Set Destination"), command=self.toggle_destination, style="Cyan.TButton")
        self.btn_destination.pack(side=main_side, padx=10)

        # ========== نوار الگوریتم ==========
        algo_frame = ttk.Frame(self.root, padding="5 5")
        algo_frame.pack(fill=tk.X, pady=(5,0))

        ttk.Label(algo_frame, text=_("Algorithm:")).pack(side=main_side, padx=(10,5))

        self.algo_names_original = self.ALGORITHMS
        self.algo_display_names = [_(algo) for algo in self.algo_names_original]
        self.algo_from_display = dict(zip(self.algo_display_names, self.algo_names_original))
        self.selected_algo.set(self.algo_display_names[1] if len(self.algo_display_names) > 1 else self.algo_display_names[0])
        self.algo_combo = ttk.Combobox(algo_frame, textvariable=self.selected_algo, values=self.algo_display_names, state="readonly", width=18)
        self.algo_combo.pack(side=main_side, padx=5)
        self.algo_combo.bind("<<ComboboxSelected>>", self._on_algo_change)

        self.ga_params_frame = ttk.Frame(self.root, padding="5 2")
        ttk.Label(self.ga_params_frame, text=_("GA Pop:")).pack(side=main_side, padx=(0,2))
        self.ga_pop_entry = ttk.Entry(self.ga_params_frame, textvariable=self.ga_pop_var, width=5, style="RTL.TEntry")
        self.ga_pop_entry.pack(side=main_side, padx=2)
        ttk.Label(self.ga_params_frame, text=_("Mut Rate:")).pack(side=main_side, padx=(10,2))
        self.ga_mut_entry = ttk.Entry(self.ga_params_frame, textvariable=self.ga_mut_var, width=5, style="RTL.TEntry")
        self.ga_mut_entry.pack(side=main_side, padx=2)
        ttk.Label(self.ga_params_frame, text=_("Max Gen:")).pack(side=main_side, padx=(10,2))
        self.ga_gen_entry = ttk.Entry(self.ga_params_frame, textvariable=self.ga_gen_var, width=6, style="RTL.TEntry")
        self.ga_gen_entry.pack(side=main_side, padx=2)

        self.editor_frame = ttk.Frame(self.root, padding="5 0")
        tools_row = ttk.Frame(self.editor_frame)
        tools_row.pack(fill=tk.X, pady=2)
        ttk.Label(tools_row, text=_("Rows:")).pack(side=main_side, padx=(0,2))
        self.row_entry = ttk.Entry(tools_row, textvariable=self.edit_rows, width=4, style="RTL.TEntry")
        self.row_entry.pack(side=main_side, padx=2)
        ttk.Label(tools_row, text=_("Cols:")).pack(side=main_side, padx=(5,2))
        self.col_entry = ttk.Entry(tools_row, textvariable=self.edit_cols, width=4, style="RTL.TEntry")
        self.col_entry.pack(side=main_side, padx=2)
        self.btn_resize = ttk.Button(tools_row, text=_("Resize Grid"), command=self.resize_editor_grid, style="TButton")
        self.btn_resize.pack(side=main_side, padx=5)
        self.btn_clear = ttk.Button(tools_row, text=_("Clear All"), command=self.clear_editor, style="TButton")
        self.btn_clear.pack(side=main_side, padx=5)
        self.btn_use_map = ttk.Button(tools_row, text=_("✓ Use This Map"), command=self.use_editor_map, style="Green.TButton")
        self.btn_use_map.pack(side=main_side, padx=10)
        ttk.Label(self.editor_frame, text=_("Matrix:")).pack(anchor=tk.W, padx=5, pady=(5,0))
        self.matrix_text = tk.Text(self.editor_frame, height=8, width=40, bg="#2d2d2d", fg="#ffffff", font=("Consolas", 9), state=tk.DISABLED, relief=tk.FLAT, borderwidth=2)
        self.matrix_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        if self.current_lang == 'fa':
            self.matrix_text.tag_configure("right", justify="right")
            self.matrix_text.tag_add("right", "1.0", "end")

        self.formula_label = ttk.Label(self.root, text=_("b⁰ = all free cells"), font=("Segoe UI", 14, "bold"), foreground="#FFD966", background="#1e1e1e")
        self.formula_label.pack(pady=5)
        self.step_desc_label = ttk.Label(self.root, text=_("Ready. Initial belief is all free cells."), font=("Segoe UI", 10))
        self.step_desc_label.pack()

        self.canvas = tk.Canvas(self.root, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        credit_frame = ttk.Frame(self.root)
        credit_frame.pack(side=tk.BOTTOM, pady=(5,0))
        if self.current_lang == 'fa':
            ttk.Label(credit_frame, text=_(" by Alireza Ghavami"), background="#1e1e1e", foreground="#aaaaaa", font=("Segoe UI", 8)).pack(side=tk.LEFT)
            ttk.Label(credit_frame, text="❤️", background="#1e1e1e", foreground="#ff4444", font=("Segoe UI", 8)).pack(side=tk.LEFT)
            ttk.Label(credit_frame, text=_("Made with "), background="#1e1e1e", foreground="#aaaaaa", font=("Segoe UI", 8)).pack(side=tk.LEFT)
        else:
            ttk.Label(credit_frame, text=_("Made with "), background="#1e1e1e", foreground="#aaaaaa", font=("Segoe UI", 8)).pack(side=tk.LEFT)
            ttk.Label(credit_frame, text="❤️", background="#1e1e1e", foreground="#ff4444", font=("Segoe UI", 8)).pack(side=tk.LEFT)
            ttk.Label(credit_frame, text=_(" by Alireza Ghavami"), background="#1e1e1e", foreground="#aaaaaa", font=("Segoe UI", 8)).pack(side=tk.LEFT)

    def _get_algo_original(self) -> str:
        return self.algo_from_display.get(self.selected_algo.get(), self.selected_algo.get())

    def toggle_language(self):
        new_lang = 'fa' if self.current_lang == 'en' else 'en'
        self.current_lang = new_lang
        set_language(new_lang)

    def _validate_int(self, val: str) -> bool:
        return val == "" or val.isdigit()

    def _get_speed(self):
        try:
            return max(50, int(self.speed_var.get()))
        except:
            return 1000

    def _get_ga_params(self):
        try:
            pop = int(self.ga_pop_var.get())
            if pop < 2:
                pop = 50
        except:
            pop = 50
        try:
            mut = float(self.ga_mut_var.get())
            if not (0 <= mut <= 1):
                mut = 0.05
        except:
            mut = 0.05
        try:
            gen = int(self.ga_gen_var.get())
            if gen < 1:
                gen = 200
        except:
            gen = 200
        return pop, mut, gen

    def _is_pathfinding_mode(self):
        return self.destination_pos is not None and self._get_algo_original() in ("BFS", "DFS", "IDDFS", "UCS", "A*", "Genetic Algorithm")

    def _on_algo_change(self, event=None):
        self.current_path = None
        self.path_index = 0
        algo = self._get_algo_original()
        if algo == "Genetic Algorithm":
            self.ga_params_frame.pack(after=self.algo_combo.master, fill=tk.X, pady=2)
        else:
            self.ga_params_frame.pack_forget()

        if self._is_pathfinding_mode():
            # دکمه‌ها غیرفعال می‌شوند (نه مخفی)
            self._enable_move_only()
            # پاک کردن باورها تا دایره‌ای رسم نشود
            self.belief.clear()
            self.belief_after_move.clear()
            self.belief_step_index = 0
            self.formula_label.config(text=_("Pathfinding mode – localization cycle off"))
            self.step_desc_label.config(text=_("Robot navigates using {}. Predict/Update disabled.").format(algo))
        else:
            # اگر قبلاً در حالت مسیریابی نبوده، دکمه‌ها را به حالت اول برگردان
            if not self.editor_mode:
                self._enable_move_only()
                self.belief = set(free_cells)
                self.belief_after_move.clear()
                self.belief_step_index = 0
        self.draw()

    def _biased_move(self, r, c):
        if self.destination_pos is None:
            return move(r, c)
        dr, dc = self.destination_pos[0]-r, self.destination_pos[1]-c
        candidates, weights = [], []
        for dr2, dc2 in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr2, c+dc2
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                old = abs(dr)+abs(dc)
                new = abs(self.destination_pos[0]-nr)+abs(self.destination_pos[1]-nc)
                if new < old:
                    w = 5
                elif new == old:
                    w = 1
                else:
                    w = 0.1
                candidates.append((nr, nc))
                weights.append(w)
        if not candidates:
            return (r, c)
        total = sum(weights)
        rnd = random.random() * total
        cum = 0
        for i, w in enumerate(weights):
            cum += w
            if rnd <= cum:
                return candidates[i]
        return candidates[-1]

    def _greedy_move(self, r, c):
        if self.destination_pos is None:
            return move(r, c)
        dr, dc = self.destination_pos[0]-r, self.destination_pos[1]-c
        best = abs(dr)+abs(dc)
        neigh = []
        for dr2, dc2 in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr2, c+dc2
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                d = abs(self.destination_pos[0]-nr)+abs(self.destination_pos[1]-nc)
                if d < best:
                    best = d
                    neigh = [(nr, nc)]
                elif d == best:
                    neigh.append((nr, nc))
        return random.choice(neigh) if neigh else (r, c)

    def _sa_move(self, r, c):
        if self.destination_pos is None:
            return move(r, c)
        temp = self._sa_temp
        self._sa_temp *= 0.95
        if self._sa_temp < 0.01:
            self._sa_temp = 0.01
        cur = abs(self.destination_pos[0]-r)+abs(self.destination_pos[1]-c)
        cand = []
        for dr2, dc2 in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr2, c+dc2
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                cand.append((nr, nc))
        if not cand:
            return (r, c)
        nxt = random.choice(cand)
        nd = abs(self.destination_pos[0]-nxt[0])+abs(self.destination_pos[1]-nxt[1])
        delta = nd - cur
        if delta <= 0 or random.random() < math.exp(-delta/temp):
            return nxt
        return (r, c)

    def _local_beam_move(self, r, c):
        if self.destination_pos is None:
            return move(r, c)
        neigh = []
        for dr2, dc2 in [(-1,0),(1,0),(0,1),(0,-1)]:
            nr, nc = r+dr2, c+dc2
            if 0 <= nr < map_rows and 0 <= nc < map_cols and (nr, nc) not in obstacles:
                neigh.append((nr, nc, abs(self.destination_pos[0]-nr)+abs(self.destination_pos[1]-nc)))
        if not neigh:
            return (r, c)
        neigh.sort(key=lambda x: x[2])
        k = min(3, len(neigh))
        return random.choice(neigh[:k])[:2]

    def _algo_step(self, r, c):
        algo = self._get_algo_original()
        if self.destination_pos is None:
            return move(r, c)
        if algo in ("BFS", "DFS", "IDDFS", "UCS", "A*", "Genetic Algorithm"):
            if self.current_path is None or self.path_index >= len(self.current_path)-1:
                if (r,c) == self.destination_pos:
                    return (r,c)
                path = None
                if algo == "BFS":
                    path = bfs_path((r,c), self.destination_pos)
                elif algo == "DFS":
                    path = dfs_path((r,c), self.destination_pos)
                elif algo == "IDDFS":
                    path = iddfs_path((r,c), self.destination_pos)
                elif algo == "UCS":
                    path = bfs_path((r,c), self.destination_pos)
                elif algo == "A*":
                    path = astar_path((r,c), self.destination_pos)
                elif algo == "Genetic Algorithm":
                    pop, mut, gen = self._get_ga_params()
                    path = genetic_algorithm_path((r,c), self.destination_pos, pop, mut, gen)
                if path is None or len(path) < 2:
                    self.current_path = None
                    self.path_index = 0
                    return (r,c)
                self.current_path = path
                self.path_index = 0
            if self.path_index < len(self.current_path)-1:
                self.path_index += 1
                return self.current_path[self.path_index]
            return (r,c)
        else:
            if algo == "Random":
                return move(r,c)
            elif algo == "Biased Random":
                return self._biased_move(r,c)
            elif algo == "Greedy":
                return self._greedy_move(r,c)
            elif algo == "Simulated Annealing":
                return self._sa_move(r,c)
            elif algo == "Local Beam":
                return self._local_beam_move(r,c)
            else:
                return move(r,c)

    def toggle_destination(self):
        if self.editor_mode:
            return
        if self.destination_pos is not None:
            self.destination_pos = None
            self.destination_mode = False
            self.reached_destination = False
            self.current_path = None
            self.belief = set(free_cells)
            self.belief_after_move = set()
            self.belief_step_index = 0
            self._enable_move_only()
            self.btn_destination.config(text=_("📍 Set Destination"), style="Cyan.TButton")
            self.formula_label.config(text=_("b⁰ = all free cells"))
            self.step_desc_label.config(text=_("Destination cleared. You can move."))
            self.draw()
            return
        if self.destination_mode:
            self.destination_mode = False
            self.btn_destination.config(text=_("📍 Set Destination"), style="Cyan.TButton")
        else:
            self.destination_mode = True
            self.btn_destination.config(text=_("🖱️ Click on map to place"), style="Yellow.TButton")
        self.draw()

    def toggle_editor(self):
        if self.editor_mode:
            self.exit_editor()
        else:
            self.enter_editor()

    def enter_editor(self):
        self.stop_auto()
        self.editor_mode = True
        if self.destination_mode or self.destination_pos is not None:
            self.destination_mode = False
            self.destination_pos = None
            self.reached_destination = False
            self.current_path = None
            self.btn_destination.config(text=_("📍 Set Destination"), style="Cyan.TButton")
        self.btn_edit_toggle.config(text=_("✎ Edit Map"))
        self.formula_label.pack_forget()
        self.step_desc_label.pack_forget()
        self.ga_params_frame.pack_forget()
        self.editor_frame.pack(fill=tk.BOTH, expand=True, before=self.canvas)
        self.root.update_idletasks()
        self._set_sim_buttons_state(tk.DISABLED)
        self.btn_destination.config(state=tk.DISABLED)
        self.algo_combo.config(state=tk.DISABLED)
        self.map_combo.config(state=tk.DISABLED)
        self.editor_grid = [row[:] for row in world_map]
        self.edit_rows.set(str(map_rows))
        self.edit_cols.set(str(map_cols))
        self.draw_editor()
        self.update_matrix_display()

    def exit_editor(self):
        self.editor_mode = False
        self.btn_edit_toggle.config(text=_("✎ Edit Map"))
        self.editor_frame.pack_forget()
        # برگرداندن لیبل‌ها به جای اصلی قبل از canvas
        self.step_desc_label.pack(before=self.canvas)
        self.formula_label.pack(pady=5, before=self.step_desc_label)
        self._set_sim_buttons_state(tk.NORMAL)
        self.btn_destination.config(state=tk.NORMAL)
        self.algo_combo.config(state="readonly")
        self.map_combo.config(state="readonly")
        self._on_algo_change()
        self.draw()

    def use_editor_map(self):
        rows, cols = 6, 6
        try:
            rows = int(self.edit_rows.get())
        except:
            rows = len(self.editor_grid) if self.editor_grid else 6
        try:
            cols = int(self.edit_cols.get())
        except:
            cols = len(self.editor_grid[0]) if (self.editor_grid and self.editor_grid[0]) else 6
        if rows < 1 or cols < 1:
            return
        if len(self.editor_grid) != rows or any(len(r) != cols for r in self.editor_grid):
            self.resize_editor_grid()
        load_map_from_matrix("Custom", rows, cols, self.editor_grid)
        self.destination_pos = None
        self.destination_mode = False
        self.reached_destination = False
        self.current_path = None
        self.btn_destination.config(text=_("📍 Set Destination"), style="Cyan.TButton")
        self.exit_editor()
        self.reset_simulation()

    def resize_editor_grid(self):
        new_rows, new_cols = 6, 6
        try:
            new_rows = int(self.edit_rows.get())
        except:
            new_rows = len(self.editor_grid) if self.editor_grid else 6
        try:
            new_cols = int(self.edit_cols.get())
        except:
            new_cols = len(self.editor_grid[0]) if (self.editor_grid and self.editor_grid[0]) else 6
        if new_rows < 1 or new_cols < 1:
            return
        old_grid = self.editor_grid
        new_grid = [[0] * new_cols for _ in range(new_rows)]
        for r in range(min(new_rows, len(old_grid))):
            for c in range(min(new_cols, len(old_grid[0]))):
                new_grid[r][c] = old_grid[r][c]
        self.editor_grid = new_grid
        self.draw_editor()
        self.update_matrix_display()

    def clear_editor(self):
        rows, cols = 6, 6
        try:
            rows = int(self.edit_rows.get())
        except:
            rows = len(self.editor_grid) if self.editor_grid else 6
        try:
            cols = int(self.edit_cols.get())
        except:
            cols = len(self.editor_grid[0]) if (self.editor_grid and self.editor_grid[0]) else 6
        self.editor_grid = [[0] * cols for _ in range(rows)]
        self.draw_editor()
        self.update_matrix_display()

    def update_matrix_display(self):
        self.matrix_text.config(state=tk.NORMAL)
        self.matrix_text.delete("1.0", tk.END)
        if not self.editor_grid:
            self.matrix_text.insert("1.0", _("No grid"))
        else:
            self.matrix_text.insert("1.0", "\n".join(" ".join(str(c) for c in r) for r in self.editor_grid))
        # اعمال مجدد تگ راست‌چین در صورت فارسی بودن
        if self.current_lang == 'fa':
            self.matrix_text.tag_add("right", "1.0", "end")
        self.matrix_text.config(state=tk.DISABLED)

    def draw_editor(self):
        if not hasattr(self, 'canvas') or not self.canvas.winfo_exists():
            return
        self.canvas.delete("all")
        if not self.editor_grid:
            return
        rows, cols = len(self.editor_grid), len(self.editor_grid[0])
        for r in range(rows):
            for c in range(cols):
                x1, y1 = c*cell_size, r*cell_size
                x2, y2 = x1+cell_size, y1+cell_size
                fill = "#555555" if self.editor_grid[r][c]==1 else "#2b2b2b"
                self.canvas.create_rectangle(x1,y1,x2,y2, fill=fill, outline="#4a4a4a", width=1)
        for i in range(rows+1):
            self.canvas.create_line(0, i*cell_size, cols*cell_size, i*cell_size, fill="#4a4a4a")
        for j in range(cols+1):
            self.canvas.create_line(j*cell_size, 0, j*cell_size, rows*cell_size, fill="#4a4a4a")
        self.canvas.create_text(10,10, anchor="nw", text=_("Editor: click to toggle obstacle"), fill="#aaaaaa", font=("Segoe UI",9))

    def draw(self):
        if not hasattr(self, 'canvas') or not self.canvas.winfo_exists():
            return
        if self.editor_mode:
            self.draw_editor()
            return
        self.canvas.delete("all")
        if not free_cells:
            return

        # دایره‌های باور فقط در حالت غیرمسیریابی رسم می‌شوند
        if not self._is_pathfinding_mode():
            disp = self.belief_after_move if self.belief_after_move and self.belief_step_index in (1,3) else self.belief
            for (r,c) in disp:
                x = c*cell_size + cell_size/2
                y = r*cell_size + cell_size/2
                r_c = cell_size/2 - 4
                self.canvas.create_oval(x-r_c, y-r_c, x+r_c, y+r_c, outline="red", width=2, dash=(3,3))
        else:
            # در حالت مسیریابی، پیامی روی کانواس نمایش بده (اختیاری)
            self.canvas.create_text(10, 10, anchor="nw",
                                    text=_("Pathfinding mode: localization circles disabled"),
                                    fill="#FFD966", font=("Segoe UI", 9, "italic"))

        for (r,c) in obstacles:
            x1, y1 = c*cell_size, r*cell_size
            x2, y2 = x1+cell_size, y1+cell_size
            self.canvas.create_rectangle(x1,y1,x2,y2, fill="#111111", outline="#333333")
        r, c = self.true_pos
        x1, y1 = c*cell_size+8, r*cell_size+8
        x2, y2 = c*cell_size+cell_size-8, r*cell_size+cell_size-8
        self.canvas.create_oval(x1,y1,x2,y2, fill="#FF6F61", outline="#FFD966", width=2)
        self.canvas.create_text(c*cell_size+cell_size/2, r*cell_size+cell_size/2, text="R", fill="white", font=("Segoe UI",12,"bold"))
        if self.destination_pos:
            dr, dc = self.destination_pos
            if (dr, dc) not in obstacles and 0<=dr<map_rows and 0<=dc<map_cols:
                cx = dc*cell_size + cell_size/2
                cy = dr*cell_size + cell_size/2
                if self.true_pos == self.destination_pos:
                    self.canvas.create_oval(cx-cell_size/2+2, cy-cell_size/2+2, cx+cell_size/2-2, cy+cell_size/2-2, fill="#00AA00", stipple="gray50", outline="#00FF00", width=2)
                    self.canvas.create_text(cx, cy, text="✓", font=("Segoe UI",14,"bold"), fill="#ffffff")
                else:
                    self.canvas.create_text(cx, cy, text="🏁", font=("Segoe UI", int(cell_size*0.6)), anchor="center")
        if self.destination_mode:
            self.canvas.create_text(10,30, anchor="nw", text=_("Click on a free cell to set destination"), fill="#00FFFF", font=("Segoe UI",9,"bold"))
        for i in range(map_rows+1):
            self.canvas.create_line(0, i*cell_size, map_cols*cell_size, i*cell_size, fill="#4a4a4a")
        for j in range(map_cols+1):
            self.canvas.create_line(j*cell_size, 0, j*cell_size, map_rows*cell_size, fill="#4a4a4a")

    def on_resize(self, e):
        self.draw()

    def on_canvas_click(self, event):
        if self.editor_mode:
            rows, cols = len(self.editor_grid), len(self.editor_grid[0]) if self.editor_grid else 0
            col = event.x // cell_size
            row = event.y // cell_size
            if 0 <= row < rows and 0 <= col < cols:
                self.editor_grid[row][col] = 1 - self.editor_grid[row][col]
                self.draw_editor()
                self.update_matrix_display()
            return
        if self.destination_mode:
            col = event.x // cell_size
            row = event.y // cell_size
            if 0 <= row < map_rows and 0 <= col < map_cols and (row, col) not in obstacles:
                self.destination_pos = (row, col)
                self.destination_mode = False
                self.reached_destination = False
                self.current_path = None
                if self._is_pathfinding_mode():
                    self.belief = set()
                    self.belief_after_move = set()
                    self.belief_step_index = 0
                else:
                    self.belief = set(free_cells)
                    self.belief_after_move = set()
                    self.belief_step_index = 0
                self._enable_move_only()
                if self.true_pos == self.destination_pos:
                    self.reached_destination = True
                    self.btn_move.config(state=tk.DISABLED)
                    self.formula_label.config(text=_("Destination reached!"))
                    self.step_desc_label.config(text=_("Robot already at destination. Clear destination to move."))
                    if self.auto_playing:
                        self.stop_auto()
                self.btn_destination.config(text=_("❌ Clear Destination"), style="Red.TButton")
                self.draw()

    def _set_sim_buttons_state(self, state):
        self.btn_move.config(state=state)
        self.btn_predict.config(state=tk.DISABLED)
        self.btn_update.config(state=tk.DISABLED)

    def _enable_move_only(self):
        if self.editor_mode:
            return
        self.btn_move.config(state=tk.NORMAL if not self.reached_destination else tk.DISABLED)
        self.btn_predict.config(state=tk.DISABLED)
        self.btn_update.config(state=tk.DISABLED)

    def _enable_predict_only(self):
        self.btn_move.config(state=tk.DISABLED)
        self.btn_predict.config(state=tk.NORMAL)
        self.btn_update.config(state=tk.DISABLED)

    def _enable_update_only(self):
        self.btn_move.config(state=tk.DISABLED)
        self.btn_predict.config(state=tk.DISABLED)
        self.btn_update.config(state=tk.NORMAL)

    def reset_simulation(self):
        self.stop_auto()
        if not free_cells:
            self.true_pos = (0,0)
            self.belief = set()
        else:
            self.true_pos = random.choice(free_cells)
            self.belief = set(free_cells)
        self.belief_after_move = set()
        self.belief_step_index = 0
        self.last_percept = None
        self.current_path = None
        self.path_index = 0
        self._sa_temp = 10.0
        if self.destination_pos is not None and self.true_pos == self.destination_pos:
            self.reached_destination = True
            self.btn_move.config(state=tk.DISABLED)
            self.formula_label.config(text=_("Destination reached!"))
            self.step_desc_label.config(text=_("Robot randomly placed at destination. Clear destination to move."))
        else:
            self.reached_destination = False
            self._enable_move_only()
            if not self.editor_mode:
                self.formula_label.config(text=_("b⁰ = all free cells"))
                self.step_desc_label.config(text=_("Initial belief is all free cells. Press Move."))
        self.draw()

    def step_move(self):
        if self.editor_mode:
            return
        if self.reached_destination:
            self.formula_label.config(text=_("Destination already reached!"))
            self.step_desc_label.config(text=_("Robot is at destination. Clear destination to move."))
            if self.auto_playing:
                self.stop_auto()
            return
        old = self.true_pos
        new = self._algo_step(*self.true_pos)
        if self._is_pathfinding_mode():
            if new == old and self.destination_pos is not None:
                algo_name = self._get_algo_original()
                self.formula_label.config(text=_("No path to destination!"))
                self.step_desc_label.config(text=_(f"{algo_name} found no path. Robot cannot move."))
                if self.auto_playing:
                    self.stop_auto()
                return
            self.true_pos = new
            if self.destination_pos is not None and self.true_pos == self.destination_pos:
                self.reached_destination = True
                self.btn_move.config(state=tk.DISABLED)
                self.formula_label.config(text=_("🏁 Destination reached! 🏁"))
                self.step_desc_label.config(text=_("Robot reached destination. Clear destination to continue."))
                if self.auto_playing:
                    self.stop_auto()
            self.draw()
            return
        self.true_pos = new
        if self.destination_pos is not None and self.true_pos == self.destination_pos:
            self.reached_destination = True
            self.btn_move.config(state=tk.DISABLED)
            self.formula_label.config(text=_("🏁 Destination reached! 🏁"))
            self.step_desc_label.config(text=_("Robot reached destination. Clear destination to continue."))
            if self.auto_playing:
                self.stop_auto()
            self.draw()
            return
        self.last_percept = None
        self.belief_after_move = set()
        self._enable_predict_only()
        self.formula_label.config(text=_("After move: ready for PREDICT"))
        self.step_desc_label.config(text=_("Move done. Now press PREDICT to predict belief."))
        self.draw()

    def step_predict(self):
        if self.editor_mode or self._is_pathfinding_mode():
            return
        if self.belief_step_index == 0:
            self.belief_after_move = predict(self.belief)
            self.belief_step_index = 1
            self.formula_label.config(text=_("bₐ¹ = PREDICT(b⁰, Move) (red circles)"))
            self.step_desc_label.config(text=_("Belief after prediction. Now press Update."))
        elif self.belief_step_index == 2:
            self.belief_after_move = predict(self.belief)
            self.belief_step_index = 3
            self.formula_label.config(text=_("bₐ² = PREDICT(b¹, Move)"))
            self.step_desc_label.config(text=_("Prediction done. Press Update."))
        self._enable_update_only()
        self.draw()

    def step_update(self):
        if self.editor_mode or self._is_pathfinding_mode():
            return
        percept = get_percept(*self.true_pos)
        if self.belief_step_index == 1:
            self.belief = update(self.belief_after_move, percept)
            self.belief_step_index = 2
            self.formula_label.config(text=_("b¹ = UPDATE(bₐ¹, {})").format(percept))
            self.step_desc_label.config(text=_("New belief after sensor: {}").format(percept))
        elif self.belief_step_index == 3:
            self.belief = update(self.belief_after_move, percept)
            self.belief_step_index = 2
            self.formula_label.config(text=_("b² = UPDATE(bₐ², {})").format(percept))
            self.step_desc_label.config(text=_("New belief after sensor: {}").format(percept))
        if not self.belief and free_cells:
            self.belief = set(free_cells)
            self.formula_label.config(text=_("b = all free cells (empty belief reset)"))
        self._enable_move_only()
        self.draw()

    def toggle_auto(self):
        if self.editor_mode:
            return
        if self.auto_playing:
            self.stop_auto()
        else:
            if self.reached_destination:
                self.step_desc_label.config(text=_("Cannot start Auto Play; robot at destination."))
                return
            self.start_auto()

    def start_auto(self):
        if not free_cells or self.editor_mode:
            return
        self.auto_playing = True
        self.btn_auto.config(text=_("⏸ Stop Cycle"))
        self.btn_reset.config(state=tk.DISABLED)
        self.map_combo.config(state=tk.DISABLED)
        self.btn_edit_toggle.config(state=tk.DISABLED)
        self.btn_destination.config(state=tk.DISABLED)
        self.algo_combo.config(state=tk.DISABLED)
        if self._is_pathfinding_mode():
            self._enable_move_only()
        else:
            if self.belief_step_index in (0,2):
                self._enable_move_only()
            elif self.belief_step_index in (1,3):
                self._enable_update_only()
        self._auto_advance()

    def stop_auto(self):
        if self.auto_timer_id:
            self.root.after_cancel(self.auto_timer_id)
            self.auto_timer_id = None
        self.auto_playing = False
        self.btn_auto.config(text=_("▶ Auto Cycle"))
        self.btn_reset.config(state=tk.NORMAL)
        self.map_combo.config(state="readonly")
        self.btn_edit_toggle.config(state=tk.NORMAL)
        self.btn_destination.config(state=tk.NORMAL)
        self.algo_combo.config(state="readonly")
        if not self.editor_mode:
            if self._is_pathfinding_mode():
                self._enable_move_only()
            else:
                if self.belief_step_index in (0,2):
                    self._enable_move_only()
                elif self.belief_step_index in (1,3):
                    self._enable_update_only()

    def _auto_advance(self):
        if not self.auto_playing or self.editor_mode:
            return
        if self._is_pathfinding_mode():
            self.step_move()
        else:
            if self.btn_move['state'] != tk.DISABLED:
                self.step_move()
            elif self.btn_predict['state'] != tk.DISABLED:
                self.step_predict()
            elif self.btn_update['state'] != tk.DISABLED:
                self.step_update()
        # اجباری کردن بازنقاشی بوم برای نمایش دایره‌های پیش‌بینی و به‌روزرسانی
        self.draw()
        self.canvas.update_idletasks()
        self.auto_timer_id = self.root.after(self._get_speed(), self._auto_advance)

    def _on_map_combo(self, event=None):
        selected = self.map_var.get()
        if selected == _("Custom (edit)"):
            if not self.editor_mode:
                self.enter_editor()
            return
        if self.editor_mode:
            self.exit_editor()
        try:
            idx = self.map_display_names.index(selected)
            if idx < len(self.map_names_original):
                load_map(idx)
        except ValueError:
            pass
        self.destination_pos = None
        self.destination_mode = False
        self.reached_destination = False
        self.current_path = None
        self.btn_destination.config(text=_("📍 Set Destination"), style="Cyan.TButton")
        self.reset_simulation()

    def show_about(self):
        about = tk.Toplevel(self.root)
        about.title(_("About"))
        about.configure(bg="#2b2b2b")
        if self.current_lang == 'fa':
            try:
                about.tk.call('set', 'tk::dialog::useRTL', 1)
            except:
                pass
        try:
            # آیکن پنجره About هم می‌تواند از logo.png استفاده کند
            if self.icon_img:
                about.iconphoto(False, self.icon_img)
        except:
            pass
        # اصلاح : جدا کردن \n اضافه از داخل _() برای تطبیق با فایل PO
        info = (
            _("Developer: Alireza Ghavami\n")
            + _("University: Shamsipour National Skills College\n")
            + _("Supervisor: Mr. Seyed Ruhollah Mirhoseini\n")
            + _("Course: Artificial Intelligence\n") + "\n"
            + _("This application simulates robot localization using predict-update cycle.\n")
            + _("Multiple pathfinding algorithms are available to navigate the robot.\n") + "\n"
            + _("For more projects, visit the GitHub repository.")
        )
        justify_dir = tk.RIGHT if self.current_lang == 'fa' else tk.LEFT
        lbl = tk.Label(about, text=info, justify=justify_dir, bg="#2b2b2b", fg="#ffffff", font=("Segoe UI",10), padx=20, pady=20)
        lbl.pack()

        license_text = (
            "MIT License\n\n"
            "Copyright (c) 2025 Alireza Ghavami\n\n"
            "Permission is hereby granted, free of charge, to any person obtaining a copy\n"
            "of this software and associated documentation files (the \"Software\"), to deal\n"
            "in the Software without restriction, including without limitation the rights\n"
            "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell\n"
            "copies of the Software, and to permit persons to whom the Software is\n"
            "furnished to do so, subject to the following conditions:\n\n"
            "The above copyright notice and this permission notice shall be included in all\n"
            "copies or substantial portions of the Software.\n\n"
            "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\n"
            "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\n"
            "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\n"
            "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\n"
            "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\n"
            "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\n"
            "SOFTWARE."
        )
        lic_box = tk.Text(about, height=12, width=70, bg="#2d2d2d", fg="#ffffff",
                          font=("Consolas", 9), wrap=tk.WORD, relief=tk.FLAT, borderwidth=2)
        lic_box.insert("1.0", license_text)
        lic_box.config(state=tk.DISABLED)
        lic_box.pack(padx=20, pady=(5,10), fill=tk.BOTH, expand=True)

        close_btn = ttk.Button(about, text=_("Close"), command=about.destroy)
        close_btn.pack(pady=(0,10))

if __name__ == "__main__":
    root = tk.Tk()
    app = LocalizationApp(root)
    root.mainloop()