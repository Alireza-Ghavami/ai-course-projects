# Made by Alireza Ghavami
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import colorsys
import random
import math
import heapq
import webbrowser
import gettext
import os
from collections import deque
from typing import Dict, List, Tuple, Optional, Set, Deque, Literal

# ---------- Internationalization ----------
def setup_i18n(lang='en'):
    try:
        localedir = os.path.join(os.path.dirname(__file__), 'locale')
        t = gettext.translation('nqueens', localedir=localedir, languages=[lang], fallback=True)
        t.install()
        return t.gettext
    except Exception:
        return gettext.gettext

_ = setup_i18n()

def set_language(lang):
    global _
    _ = setup_i18n(lang)
    if hasattr(NQueensApp, 'instance') and NQueensApp.instance:
        NQueensApp.instance.rebuild_ui()

# ---------- Algorithm descriptions ----------
def get_algo_descriptions():
    return {
        "DFS": _("DFS (Depth-First Search): Uses a stack to explore board states. Returns the FIRST valid solution found. Deterministic."),
        "Backtracking": _("Backtracking (Exhaustive): Systematically tries all placements, backtracks on conflicts. Finds ALL solutions. Deterministic."),
        "BFS": _("BFS (Breadth-First Search): Explores board states level by level. Finds the shallowest solution. Deterministic."),
        "IDDFS": _("IDDFS (Iterative Deepening DFS): Depth-limited DFS with increasing limits. Memory-efficient and complete. Deterministic."),
        "UCS": _("UCS (Uniform Cost Search): Priority queue with uniform cost. Equivalent to BFS in this setting. Deterministic."),
        "A*": _("A* Search: Uses heuristic (remaining rows). f = g + h. Deterministic."),
        "HILL": _("Hill Climbing: Random restart + steepest-ascent on swap neighbourhood. Stochastic (success rate varies)."),
        "SA": _("Simulated Annealing: Permits worse moves probabilistically, cooling over time. Stochastic."),
        "BEAM": _("Local Beam Search: Maintains k best states, expands all swaps, keeps best k. Stochastic."),
        "GA": _("Genetic Algorithm: Population-based, uses PMX crossover and swap mutation. Stochastic.")
    }

# ---------- Helper functions ----------
def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    hex_color = hex_color.lstrip('#')
    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))

def relative_luminance(r: int, g: int, b: int) -> float:
    return 0.299 * r + 0.587 * g + 0.114 * b

def is_light(hex_color: str) -> bool:
    r, g, b = hex_to_rgb(hex_color)
    return relative_luminance(r, g, b) > 150

def distinct_colors(n: int) -> List[str]:
    colors: List[str] = []
    for i in range(n):
        hue = i / n
        r, g, b = colorsys.hsv_to_rgb(hue, 0.85, 0.9)
        r, g, b = int(r*255), int(g*255), int(b*255)
        colors.append(f'#{r:02x}{g:02x}{b:02x}')
    return colors

# ---------- Distinct button colours ----------
ALGO_COLORS: Dict[str, str] = {
    "DFS":          "#2D6A4F",
    "Backtracking": "#6A4C2D",
    "BFS":          "#2D5A6A",
    "IDDFS":        "#4A2D6A",
    "UCS":          "#6A2D4A",
    "A*":           "#5A6A2D",
    "HILL":         "#6A5A2D",
    "SA":           "#2D6A5A",
    "BEAM":         "#4A4A6A",
    "GA":           "#3A6A6A"
}

# ================================================================
#   ALGORITHMS
# ================================================================
def dfs_nqueens(n: int, cancel_event: threading.Event) -> Optional[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    stack: List[List[int]] = [[]]
    while stack and not cancel_event.is_set():
        queens = stack.pop()
        row = len(queens)
        if row == n:
            return queens
        for col in range(n-1, -1, -1):
            if is_safe(queens, col):
                stack.append(queens + [col])
    return None

class NQueensSolver:
    def __init__(self, n: int, cancel_event: Optional[threading.Event] = None) -> None:
        self.n: int = n
        self.all_solutions: List[List[int]] = []
        self.unique_solutions: List[List[int]] = []
        self.board: List[int] = [-1] * n
        self.cancel_event = cancel_event or threading.Event()

    def solve_all(self) -> None:
        self.all_solutions.clear()
        self.unique_solutions.clear()
        self._backtrack(0)
        if not self.cancel_event.is_set() and self.all_solutions:
            self._find_unique_solutions()

    def _backtrack(self, row: int) -> None:
        if self.cancel_event.is_set():
            return
        if row == self.n:
            self.all_solutions.append(self.board.copy())
            return
        for col in range(self.n):
            if self._is_safe(row, col):
                self.board[row] = col
                self._backtrack(row + 1)
                if self.cancel_event.is_set():
                    return
                self.board[row] = -1

    def _is_safe(self, row: int, col: int) -> bool:
        for prev_row in range(row):
            prev_col = self.board[prev_row]
            if prev_col == col or abs(prev_col - col) == abs(prev_row - row):
                return False
        return True

    def _find_unique_solutions(self) -> None:
        seen: Set[Tuple[int, ...]] = set()
        for sol in self.all_solutions:
            canonical = self._canonical_form(sol)
            if canonical not in seen:
                seen.add(canonical)
                self.unique_solutions.append(sol)

    def _canonical_form(self, solution: List[int]) -> Tuple[int, ...]:
        n = self.n
        transforms: List[Tuple[int, ...]] = []
        transforms.append(tuple(solution))
        transforms.append(tuple(n - 1 - x for x in solution))
        for _ in range(3):
            last = transforms[-2]
            new_sol = [0] * n
            for r, c in enumerate(last):
                new_sol[c] = n - 1 - r
            transforms.append(tuple(new_sol))
            transforms.append(tuple(n - 1 - x for x in new_sol))
        return min(transforms)

def bfs_nqueens(n: int, cancel_event: threading.Event) -> Optional[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    queue: Deque[List[int]] = deque()
    queue.append([])
    while queue and not cancel_event.is_set():
        queens = queue.popleft()
        row = len(queens)
        if row == n:
            return queens
        for col in range(n):
            if is_safe(queens, col):
                queue.append(queens + [col])
    return None

def iddfs_nqueens(n: int, cancel_event: threading.Event) -> Optional[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    def dls(queens: List[int], limit: int) -> Tuple[Optional[List[int]], bool]:
        if cancel_event.is_set():
            return None, False
        row = len(queens)
        if row == n:
            return queens, True
        if row == limit:
            return None, False
        for col in range(n):
            if is_safe(queens, col):
                result, found = dls(queens + [col], limit)
                if found:
                    return result, True
        return None, False
    for depth in range(n + 1):
        if cancel_event.is_set():
            return None
        result, found = dls([], depth)
        if found:
            return result
    return None

def ucs_nqueens(n: int, cancel_event: threading.Event) -> Optional[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    counter = 0
    pq: List[Tuple[int, int, List[int]]] = []
    heapq.heappush(pq, (0, counter, []))
    while pq and not cancel_event.is_set():
        _, _, queens = heapq.heappop(pq)
        row = len(queens)
        if row == n:
            return queens
        for col in range(n):
            if is_safe(queens, col):
                new_queens = queens + [col]
                counter += 1
                heapq.heappush(pq, (row + 1, counter, new_queens))
    return None

def astar_nqueens(n: int, cancel_event: threading.Event) -> Optional[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    counter = 0
    pq: List[Tuple[int, int, int, List[int]]] = []
    heapq.heappush(pq, (n, 0, counter, []))
    while pq and not cancel_event.is_set():
        _, g, _, queens = heapq.heappop(pq)
        row = len(queens)
        if row == n:
            return queens
        for col in range(n):
            if is_safe(queens, col):
                new_queens = queens + [col]
                new_g = g + 1
                new_f = new_g + (n - len(new_queens))
                counter += 1
                heapq.heappush(pq, (new_f, new_g, counter, new_queens))
    return None

def dfs_all_nqueens(n: int, cancel_event: threading.Event) -> List[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    all_sols: List[List[int]] = []
    stack: List[List[int]] = [[]]
    while stack and not cancel_event.is_set():
        queens = stack.pop()
        row = len(queens)
        if row == n:
            all_sols.append(queens)
            continue
        for col in range(n-1, -1, -1):
            if is_safe(queens, col):
                stack.append(queens + [col])
    return all_sols

def bfs_all_nqueens(n: int, cancel_event: threading.Event) -> List[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    all_sols: List[List[int]] = []
    queue: Deque[List[int]] = deque()
    queue.append([])
    while queue and not cancel_event.is_set():
        queens = queue.popleft()
        row = len(queens)
        if row == n:
            all_sols.append(queens)
            continue
        for col in range(n):
            if is_safe(queens, col):
                queue.append(queens + [col])
    return all_sols

def iddfs_all_nqueens(n: int, cancel_event: threading.Event) -> List[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    all_sols: List[List[int]] = []
    def dls_collect(queens: List[int], limit: int) -> None:
        if cancel_event.is_set():
            return
        row = len(queens)
        if row == n:
            all_sols.append(queens)
            return
        if row == limit:
            return
        for col in range(n):
            if is_safe(queens, col):
                dls_collect(queens + [col], limit)
    dls_collect([], n)
    return all_sols

def ucs_all_nqueens(n: int, cancel_event: threading.Event) -> List[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    all_sols: List[List[int]] = []
    counter = 0
    pq: List[Tuple[int, int, List[int]]] = []
    heapq.heappush(pq, (0, counter, []))
    while pq and not cancel_event.is_set():
        _, _, queens = heapq.heappop(pq)
        row = len(queens)
        if row == n:
            all_sols.append(queens)
            continue
        for col in range(n):
            if is_safe(queens, col):
                new_queens = queens + [col]
                counter += 1
                heapq.heappush(pq, (row + 1, counter, new_queens))
    return all_sols

def astar_all_nqueens(n: int, cancel_event: threading.Event) -> List[List[int]]:
    def is_safe(queens: List[int], col: int) -> bool:
        row = len(queens)
        for r, c in enumerate(queens):
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True
    all_sols: List[List[int]] = []
    counter = 0
    pq: List[Tuple[int, int, int, List[int]]] = []
    heapq.heappush(pq, (n, 0, counter, []))
    while pq and not cancel_event.is_set():
        _, g, _, queens = heapq.heappop(pq)
        row = len(queens)
        if row == n:
            all_sols.append(queens)
            continue
        for col in range(n):
            if is_safe(queens, col):
                new_queens = queens + [col]
                new_g = g + 1
                new_f = new_g + (n - len(new_queens))
                counter += 1
                heapq.heappush(pq, (new_f, new_g, counter, new_queens))
    return all_sols

# ---------- Stochastic algorithms ----------
def hill_climbing_nqueens(n: int, cancel_event: threading.Event,
                          max_restarts: int = 2000) -> Optional[List[int]]:
    def conflicts(state: List[int]) -> int:
        cnt = 0
        for i in range(n):
            for j in range(i + 1, n):
                if abs(state[i] - state[j]) == j - i:
                    cnt += 1
        return cnt
    for _ in range(max_restarts):
        if cancel_event.is_set():
            return None
        current = list(range(n))
        random.shuffle(current)
        current_conf = conflicts(current)
        while current_conf > 0:
            if cancel_event.is_set():
                return None
            best_swap = None
            best_conf = current_conf
            for i in range(n):
                for j in range(i + 1, n):
                    current[i], current[j] = current[j], current[i]
                    new_conf = conflicts(current)
                    if new_conf < best_conf:
                        best_conf = new_conf
                        best_swap = (i, j)
                    current[i], current[j] = current[j], current[i]
            if best_swap is None:
                break
            i, j = best_swap
            current[i], current[j] = current[j], current[i]
            current_conf = best_conf
        if current_conf == 0:
            return current
    return None

def simulated_annealing_nqueens(n: int, cancel_event: threading.Event,
                                start_temp: float = 1000.0,
                                end_temp: float = 0.01,
                                cooling: float = 0.998) -> Optional[List[int]]:
    def conflicts(state: List[int]) -> int:
        cnt = 0
        for i in range(n):
            for j in range(i + 1, n):
                if abs(state[i] - state[j]) == j - i:
                    cnt += 1
        return cnt
    current = list(range(n))
    random.shuffle(current)
    current_conf = conflicts(current)
    temp = start_temp
    while temp > end_temp and not cancel_event.is_set():
        if current_conf == 0:
            return current
        i, j = random.sample(range(n), 2)
        current[i], current[j] = current[j], current[i]
        new_conf = conflicts(current)
        delta = new_conf - current_conf
        if delta < 0 or random.random() < math.exp(-delta / temp):
            current_conf = new_conf
        else:
            current[i], current[j] = current[j], current[i]
        temp *= cooling
    return current if current_conf == 0 else None

def local_beam_search_nqueens(n: int, k: int, cancel_event: threading.Event,
                              max_iter: int = 5000) -> Optional[List[int]]:
    def conflicts(state: List[int]) -> int:
        cnt = 0
        for i in range(n):
            for j in range(i + 1, n):
                if abs(state[i] - state[j]) == j - i:
                    cnt += 1
        return cnt
    states: List[List[int]] = []
    for _ in range(k):
        s = list(range(n))
        random.shuffle(s)
        states.append(s)
    for _ in range(max_iter):
        if cancel_event.is_set():
            return None
        for s in states:
            if conflicts(s) == 0:
                return s
        all_successors: List[List[int]] = []
        for s in states:
            for i in range(n):
                for j in range(i + 1, n):
                    child = s.copy()
                    child[i], child[j] = child[j], child[i]
                    all_successors.append(child)
        all_successors.sort(key=conflicts)
        best: List[List[int]] = []
        seen: Set[Tuple[int, ...]] = set()
        for child in all_successors:
            tup = tuple(child)
            if tup not in seen:
                seen.add(tup)
                best.append(child)
            if len(best) == k:
                break
        states = best
    return None

# ---------- Genetic Algorithm ----------
def genetic_algorithm_nqueens(n: int, cancel_event: threading.Event,
                              pop_size: int = 20, mutation_rate: float = 0.20,
                              max_generations: int = 100) -> Optional[List[int]]:
    def fitness(state: List[int]) -> int:
        col_counts: Dict[int, int] = {}
        for col in state:
            col_counts[col] = col_counts.get(col, 0) + 1
        col_penalty = sum(cnt - 1 for cnt in col_counts.values() if cnt > 1)
        diag = 0
        for i in range(n):
            for j in range(i + 1, n):
                if abs(state[i] - state[j]) == j - i:
                    diag += 1
        return diag + col_penalty * n * n
    def tournament_select(population, fitness_list, k=3):
        best_idx = 0
        best_fit = fitness_list[0]
        for idx in random.sample(range(len(population)), k):
            if fitness_list[idx] < best_fit:
                best_fit = fitness_list[idx]
                best_idx = idx
        return population[best_idx].copy()
    def pmx_crossover(parent1, parent2):
        size = len(parent1)
        cx1, cx2 = sorted(random.sample(range(size), 2))
        child1 = [-1] * size
        child2 = [-1] * size
        child1[cx1:cx2+1] = parent1[cx1:cx2+1]
        child2[cx1:cx2+1] = parent2[cx1:cx2+1]
        for idx in list(range(cx1)) + list(range(cx2+1, size)):
            val = parent2[idx]
            while val in child1:
                if cancel_event.is_set():
                    return None, None
                pos = parent1.index(val)
                val = parent2[pos]
            child1[idx] = val
            val = parent1[idx]
            while val in child2:
                if cancel_event.is_set():
                    return None, None
                pos = parent2.index(val)
                val = parent1[pos]
            child2[idx] = val
        return child1, child2
    def swap_mutation(individual):
        i, j = random.sample(range(len(individual)), 2)
        individual[i], individual[j] = individual[j], individual[i]
    population = [list(range(n)) for _ in range(pop_size)]
    for ind in population:
        random.shuffle(ind)
    best_solution = None
    best_fitness = n * n * n
    for generation in range(max_generations):
        if cancel_event.is_set():
            return None
        fitness_values = []
        for ind in population:
            if cancel_event.is_set():
                return None
            fitness_values.append(fitness(ind))
        for idx, fit_val in enumerate(fitness_values):
            if fit_val < best_fitness:
                best_fitness = fit_val
                best_solution = population[idx].copy()
            if fit_val == 0:
                return population[idx]
        sorted_pop = [ind for _, ind in sorted(zip(fitness_values, population), key=lambda x: x[0])]
        new_pop = sorted_pop[:2]
        while len(new_pop) < pop_size:
            if cancel_event.is_set():
                return None
            p1 = tournament_select(population, fitness_values)
            p2 = tournament_select(population, fitness_values)
            c1, c2 = pmx_crossover(p1, p2)
            if c1 is None or c2 is None:
                return None
            if random.random() < mutation_rate:
                swap_mutation(c1)
            if random.random() < mutation_rate:
                swap_mutation(c2)
            new_pop.append(c1)
            if len(new_pop) < pop_size:
                new_pop.append(c2)
        population = new_pop[:pop_size]
    return best_solution if best_fitness == 0 else None

# ---------- Helper: unique solutions ----------
def compute_unique(solutions: List[List[int]], n: int) -> List[List[int]]:
    unique: List[List[int]] = []
    seen: Set[Tuple[int, ...]] = set()
    for sol in solutions:
        transforms: List[Tuple[int, ...]] = []
        transforms.append(tuple(sol))
        transforms.append(tuple(n - 1 - x for x in sol))
        for _ in range(3):
            last = transforms[-2]
            new_sol = [0] * n
            for r, c in enumerate(last):
                new_sol[c] = n - 1 - r
            transforms.append(tuple(new_sol))
            transforms.append(tuple(n - 1 - x for x in new_sol))
        canonical = min(transforms)
        if canonical not in seen:
            seen.add(canonical)
            unique.append(sol)
    return unique

# ================================================================
#   GUI Application
# ================================================================
class NQueensApp:
    instance = None

    def __init__(self, root: tk.Tk) -> None:
        NQueensApp.instance = self
        self.root = root
        self.current_lang = 'en'

        self.solver: Optional[NQueensSolver] = None
        self.all_solutions_raw: List[List[int]] = []
        self.unique_solutions_list: List[List[int]] = []
        self.current_solution_index: int = 0
        self.solutions: List[List[int]] = []
        self.show_unique: tk.BooleanVar = tk.BooleanVar(value=False)
        self.distinct_queens: tk.BooleanVar = tk.BooleanVar(value=False)
        self.find_all_var: tk.BooleanVar = tk.BooleanVar(value=False)
        self.cancel_event: threading.Event = threading.Event()
        self.calculation_thread: Optional[threading.Thread] = None
        self.is_calculating: bool = False

        self.last_run_algo: Optional[str] = None
        self.last_run_n: Optional[int] = None

        self.auto_playing: bool = False
        self.auto_play_timer_id: Optional[str] = None

        self.zoomed: bool = False
        self.canvas_tooltip: Optional[tk.Toplevel] = None
        self.tooltip_label: Optional[tk.Label] = None

        self.board_size: int = 8
        self.tooltip_window: Optional[tk.Toplevel] = None

        self.root.title(_("N-Queens Solver With Multiple Algorithms - Ghavami"))
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(True, True)

        # ---------- Set application icon from logo.png (pure tk) ----------
        self.icon_img = None
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, 'logo.png')
            self.icon_img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, self.icon_img)
        except tk.TclError:
            print("Could not load logo.png for icon using tk.PhotoImage")

        self.build_ui()

    def _rtl_text(self, text: str) -> str:
        if self.current_lang == 'fa':
            return '\u202B' + text + '\u202C'
        return text

    def _pack_side(self, default_side: Literal['left', 'right'] = 'left') -> Literal['left', 'right']:
        return 'right' if self.current_lang == 'fa' else default_side

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        try:
            self.root.tk.eval('namespace eval ::tk::dialog {}')
            self.root.tk.call('set', 'tk::dialog::useRTL', 1 if self.current_lang == 'fa' else 0)
        except tk.TclError:
            pass

        self.root.title(_("N-Queens Solver With Multiple Algorithms - Ghavami"))
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(True, True)

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#1e1e1e")
        lbl_anchor = 'e' if self.current_lang == 'fa' else 'w'
        self.style.configure("TLabel", background="#1e1e1e", foreground="#ffffff",
                             font=("Segoe UI", 10), anchor=lbl_anchor)
        self.style.configure("TButton", background="#3a3a3a", foreground="#ffffff",
                             borderwidth=1, focusthickness=3, font=("Segoe UI", 10))
        self.style.map("TButton", background=[("active", "#505050")])
        self.style.configure("TEntry", fieldbackground="#2d2d2d", foreground="#ffffff",
                             insertcolor="#ffffff")
        self.style.configure("TCheckbutton", background="#1e1e1e", foreground="#ffffff")
        self.style.map("TCheckbutton",
                       background=[("active", "#1e1e1e"), ("!active", "#1e1e1e")],
                       foreground=[("active", "#ffffff"), ("!active", "#ffffff")])
        for code, color in ALGO_COLORS.items():
            style_name = f"Algo_{code}.TButton"
            self.style.configure(style_name, background=color, foreground="#ffffff",
                                 borderwidth=1, font=("Segoe UI", 9, "bold"), padding=5)
            self.style.map(style_name, background=[("active", self._lighten(color))])

        self.top_bar = ttk.Frame(self.root, padding="10 5")
        self.top_bar.pack(fill=tk.X)

        btn_side_about = 'left' if self.current_lang == 'fa' else 'right'
        self.lang_btn = ttk.Button(self.top_bar, text="FA | EN", command=self.toggle_language)
        self.lang_btn.pack(side=btn_side_about, padx=10)

        self.about_btn = ttk.Button(self.top_bar, text=_("About"), command=self.show_about_window)
        self.about_btn.pack(side=btn_side_about, padx=10)

        info_side = 'left' if self.current_lang == 'en' else 'right'
        ttk.Label(self.top_bar, text=_("Board size (N)")).pack(side=info_side, padx=(0, 2))
        self.n_var = tk.StringVar(value="8")
        vcmd = (self.root.register(self._validate_n), '%P')
        self.n_entry = ttk.Entry(self.top_bar, textvariable=self.n_var, width=5,
                                 font=("Segoe UI", 11), validate='key',
                                 validatecommand=vcmd)
        self.n_entry.pack(side=info_side, padx=2)
        self._trace_id = self.n_var.trace_add("write", self._on_n_changed)

        self.stop_btn = ttk.Button(self.top_bar, text=_("Stop"), command=self.stop_solving,
                                   state=tk.DISABLED)
        self.stop_btn.pack(side=info_side, padx=10)
        self.status_label = ttk.Label(self.top_bar, text=_("Ready"), foreground="#aaaaaa")
        self.status_label.pack(side=info_side, padx=10)

        # ---------- Algorithm Buttons ----------
        self.algo_frame = ttk.Frame(self.root, padding="5 2")
        self.algo_frame.pack(fill=tk.X)
        self.algo_buttons: Dict[str, ttk.Button] = {}
        algos = [
            (_("DFS"), "DFS"),
            (_("Backtracking"), "Backtracking"),
            (_("BFS"), "BFS"),
            (_("IDDFS"), "IDDFS"),
            (_("UCS"), "UCS"),
            (_("A*"), "A*"),
            (_("Hill Climbing"), "HILL"),
            (_("Simulated Annealing"), "SA"),
            (_("Local Beam Search"), "BEAM"),
            (_("Genetic Algorithm"), "GA")
        ]
        btn_pack_side = self._pack_side('left')
        for label, code in algos:
            b = ttk.Button(self.algo_frame, text=label,
                           command=lambda c=code: self.start_solving_algorithm(c),
                           style=f"Algo_{code}.TButton")
            b.pack(side=btn_pack_side, padx=2, pady=2)
            self.algo_buttons[code] = b

        # ---------- Parameter Frames ----------
        par_side = self._pack_side('left')
        self.beam_trials_frame = ttk.Frame(self.root, padding="5 2")
        self.beam_trials_frame.pack(fill=tk.X)
        ttk.Label(self.beam_trials_frame, text=_("Beam width")).pack(side=par_side, padx=(0, 2))
        self.beam_entry = ttk.Entry(self.beam_trials_frame, width=4, font=("Segoe UI", 10))
        self.beam_entry.pack(side=par_side, padx=2)
        self.beam_entry.insert(0, "20")

        ttk.Label(self.beam_trials_frame, text=_("Single trials")).pack(side=par_side, padx=(15, 2))
        self.single_trials_var = tk.StringVar(value="50")
        single_trial_e = ttk.Entry(self.beam_trials_frame, textvariable=self.single_trials_var,
                                   width=5, font=("Segoe UI", 10), validate='key',
                                   validatecommand=vcmd)
        single_trial_e.pack(side=par_side, padx=2)

        ttk.Label(self.beam_trials_frame, text=_("All trials")).pack(side=par_side, padx=(10, 2))
        self.all_trials_var = tk.StringVar(value="500")
        all_trial_e = ttk.Entry(self.beam_trials_frame, textvariable=self.all_trials_var,
                                width=5, font=("Segoe UI", 10), validate='key',
                                validatecommand=vcmd)
        all_trial_e.pack(side=par_side, padx=2)

        self.ga_frame = ttk.Frame(self.root, padding="5 2")
        self.ga_frame.pack(fill=tk.X)
        ttk.Label(self.ga_frame, text=_("GA Pop")).pack(side=par_side, padx=(0, 2))
        self.ga_pop_entry = ttk.Entry(self.ga_frame, width=5, font=("Segoe UI", 10))
        self.ga_pop_entry.pack(side=par_side, padx=2)
        self.ga_pop_entry.insert(0, "20")

        ttk.Label(self.ga_frame, text=_("Mut Rate")).pack(side=par_side, padx=(10, 2))
        self.ga_mut_entry = ttk.Entry(self.ga_frame, width=5, font=("Segoe UI", 10))
        self.ga_mut_entry.pack(side=par_side, padx=2)
        self.ga_mut_entry.insert(0, "0.20")

        ttk.Label(self.ga_frame, text=_("Max Gen")).pack(side=par_side, padx=(10, 2))
        self.ga_max_gen_entry = ttk.Entry(self.ga_frame, width=6, font=("Segoe UI", 10))
        self.ga_max_gen_entry.pack(side=par_side, padx=2)
        self.ga_max_gen_entry.insert(0, "100")

        if self.current_lang == 'fa':
            for e in [self.n_entry, self.beam_entry, single_trial_e, all_trial_e,
                      self.ga_pop_entry, self.ga_mut_entry, self.ga_max_gen_entry]:
                e.config(justify='right')

        # ---------- Stats & Options ----------
        self.stats_frame = ttk.Frame(self.root, padding="5 5")
        self.stats_frame.pack(fill=tk.X)
        stats_inner = ttk.Frame(self.stats_frame)
        stats_inner.pack(side=self._pack_side('right'), fill=tk.X, expand=True)
        chk_side = self._pack_side('left')

        self.unique_check = ttk.Checkbutton(stats_inner,
                                            text=_("Unique only"),
                                            variable=self.show_unique,
                                            command=self.on_toggle_unique,
                                            state=tk.DISABLED)
        self.distinct_check = ttk.Checkbutton(stats_inner,
                                              text=_("Distinct queen colors"),
                                              variable=self.distinct_queens,
                                              command=self.on_toggle_distinct)
        self.find_all_check = ttk.Checkbutton(stats_inner,
                                              text=_("Find all solutions"),
                                              variable=self.find_all_var,
                                              command=self.on_toggle_find_all)
        self.unique_count_label = ttk.Label(stats_inner, text=_("Unique 0"),
                                            font=("Segoe UI", 10, "bold"))
        self.all_count_label = ttk.Label(stats_inner, text=_("Solutions 0"),
                                         font=("Segoe UI", 10, "bold"))

        if self.current_lang == 'fa':
            self.all_count_label.pack(side=chk_side, padx=10)
            self.unique_count_label.pack(side=chk_side, padx=10)
            self.unique_check.pack(side=chk_side, padx=5)
            self.distinct_check.pack(side=chk_side, padx=5)
            self.find_all_check.pack(side=chk_side, padx=5)
        else:
            self.all_count_label.pack(side=chk_side, padx=10)
            self.unique_count_label.pack(side=chk_side, padx=10)
            self.unique_check.pack(side=chk_side, padx=5)
            self.distinct_check.pack(side=chk_side, padx=5)
            self.find_all_check.pack(side=chk_side, padx=5)

        # ---------- Performance ----------
        self.perf_frame = ttk.Frame(self.root, padding="5 5")
        self.perf_frame.pack(anchor='e' if self.current_lang == 'fa' else 'w', fill=tk.X)
        bold_font = ("Segoe UI", 9, "bold")
        perf_fg = "#ffd966"

        if self.current_lang == 'fa':
            perf_container = ttk.Frame(self.perf_frame)
            perf_container.pack(anchor='e', fill=tk.X)

            algo_frame = ttk.Frame(perf_container)
            algo_frame.pack(side=tk.RIGHT, padx=5)
            ttk.Label(algo_frame, text=_("Algorithm"), font=bold_font).pack(side=tk.RIGHT)
            self.perf_algo_label = ttk.Label(algo_frame, text="--", foreground=perf_fg)
            self.perf_algo_label.pack(side=tk.RIGHT, padx=(0, 5))

            time_frame = ttk.Frame(perf_container)
            time_frame.pack(side=tk.RIGHT, padx=5)
            ttk.Label(time_frame, text=_("Time"), font=bold_font).pack(side=tk.RIGHT)
            self.perf_time_label = ttk.Label(time_frame, text="--", foreground=perf_fg)
            self.perf_time_label.pack(side=tk.RIGHT, padx=(0, 5))

            err_frame = ttk.Frame(perf_container)
            err_frame.pack(side=tk.RIGHT, padx=5)
            ttk.Label(err_frame, text=_("Error rate"), font=bold_font).pack(side=tk.RIGHT)
            self.perf_error_label = ttk.Label(err_frame, text="--", foreground=perf_fg)
            self.perf_error_label.pack(side=tk.RIGHT, padx=(0, 5))
        else:
            perf_grid = ttk.Frame(self.perf_frame)
            perf_grid.pack(anchor='w')
            ttk.Label(perf_grid, text=_("Algorithm"), font=bold_font).grid(row=0, column=0, sticky='w', padx=3)
            self.perf_algo_label = ttk.Label(perf_grid, text="--", foreground=perf_fg)
            self.perf_algo_label.grid(row=0, column=1, sticky='e', padx=3)

            ttk.Label(perf_grid, text=_("Time"), font=bold_font).grid(row=0, column=2, sticky='w', padx=3)
            self.perf_time_label = ttk.Label(perf_grid, text="--", foreground=perf_fg)
            self.perf_time_label.grid(row=0, column=3, sticky='e', padx=3)

            ttk.Label(perf_grid, text=_("Error rate"), font=bold_font).grid(row=0, column=4, sticky='w', padx=3)
            self.perf_error_label = ttk.Label(perf_grid, text="--", foreground=perf_fg)
            self.perf_error_label.grid(row=0, column=5, sticky='e', padx=3)

        explain_header = ttk.Frame(self.perf_frame)
        explain_header.pack(fill=tk.X, pady=(5, 0))
        explain_side = self._pack_side('left')
        ttk.Label(explain_header, text=_("Explanation"),
                  font=("Segoe UI", 9, "bold")).pack(side=explain_side)
        self.help_label = ttk.Label(explain_header, text=" ? ", foreground="#ffd966",
                                    font=("Segoe UI", 10, "bold"), cursor="hand2")
        self.help_label.pack(side=explain_side, padx=5)
        self.help_label.bind("<Enter>", self.show_help_tooltip)
        self.help_label.bind("<Leave>", self.hide_help_tooltip)

        self.explanation_text = tk.Text(self.perf_frame, height=2, width=80,
                                        bg="#2d2d2d", fg="#ffffff",
                                        font=("Segoe UI", 9), wrap=tk.WORD,
                                        state=tk.DISABLED,
                                        takefocus=False,
                                        insertwidth=0,
                                        highlightthickness=0)
        self.explanation_text.pack(fill=tk.X, padx=3, pady=3)
        self.explanation_text.bind("<Button-1>", lambda e: "break")
        self.explanation_text.bind("<B1-Motion>", lambda e: "break")
        self.explanation_text.bind("<ButtonRelease-1>", lambda e: "break")
        if self.current_lang == 'fa':
            self.explanation_text.tag_configure('rtl', justify='right')
            self.explanation_text.tag_add('rtl', '1.0', 'end')

        rec_text = _("Recommended N ≤ 12 (laptop). Max N=14. Computing may take time.")
        rec_label = ttk.Label(self.perf_frame,
                              text=rec_text,
                              foreground="#888888", font=("Segoe UI", 9))
        rec_label.pack(pady=(2, 0))
        if self.current_lang == 'fa':
            rec_label.configure(anchor='e')
            rec_label.configure(text='\u202B' + rec_text + '\u202C')

        # ---------- Navigation ----------
        self.nav_frame = ttk.Frame(self.root, padding="5 5")
        self.nav_frame.pack(fill=tk.X)
        if self.current_lang == 'fa':
            self.next_btn = ttk.Button(self.nav_frame, text=_("Next ▶"),
                                       command=self.show_next, state=tk.DISABLED)
            self.next_btn.pack(side=tk.RIGHT, padx=2)
            self.solution_info = ttk.Label(self.nav_frame, text=_("Solution {} / {}"),
                                           font=("Segoe UI", 11))
            self.solution_info.pack(side=tk.RIGHT, padx=10)
            self.prev_btn = ttk.Button(self.nav_frame, text=_("◀ Previous"),
                                       command=self.show_previous, state=tk.DISABLED)
            self.prev_btn.pack(side=tk.RIGHT, padx=2)
            self.auto_play_btn = ttk.Button(self.nav_frame, text=_("▶ Auto Play"),
                                            command=self.toggle_auto_play, state=tk.DISABLED)
            self.auto_play_btn.pack(side=tk.RIGHT, padx=10)
            ttk.Label(self.nav_frame, text=_("Speed (ms)")).pack(side=tk.RIGHT, padx=(20, 2))
            self.speed_var = tk.StringVar(value="1000")
            speed_e = ttk.Entry(self.nav_frame, textvariable=self.speed_var,
                                width=6, font=("Segoe UI", 10), validate='key',
                                validatecommand=vcmd)
            speed_e.pack(side=tk.RIGHT)
            speed_e.config(justify='right')
        else:
            self.prev_btn = ttk.Button(self.nav_frame, text=_("◀ Previous"),
                                       command=self.show_previous, state=tk.DISABLED)
            self.prev_btn.pack(side=tk.LEFT, padx=2)
            self.solution_info = ttk.Label(self.nav_frame, text=_("Solution {} / {}"),
                                           font=("Segoe UI", 11))
            self.solution_info.pack(side=tk.LEFT, padx=10)
            self.next_btn = ttk.Button(self.nav_frame, text=_("Next ▶"),
                                       command=self.show_next, state=tk.DISABLED)
            self.next_btn.pack(side=tk.LEFT, padx=2)
            self.auto_play_btn = ttk.Button(self.nav_frame, text=_("▶ Auto Play"),
                                            command=self.toggle_auto_play, state=tk.DISABLED)
            self.auto_play_btn.pack(side=tk.LEFT, padx=10)
            ttk.Label(self.nav_frame, text=_("Speed (ms)")).pack(side=tk.LEFT, padx=(20, 2))
            self.speed_var = tk.StringVar(value="1000")
            speed_e = ttk.Entry(self.nav_frame, textvariable=self.speed_var,
                                width=6, font=("Segoe UI", 10), validate='key',
                                validatecommand=vcmd)
            speed_e.pack(side=tk.LEFT)

        self.entries = [
            self.n_entry, self.beam_entry, single_trial_e, all_trial_e,
            self.ga_pop_entry, self.ga_mut_entry, self.ga_max_gen_entry, speed_e
        ]

        # ---------- Credit ----------
        credit_frame = ttk.Frame(self.root)
        credit_frame.pack(side=tk.BOTTOM, pady=(5, 0))

        if self.current_lang == 'fa':
            ttk.Label(credit_frame, text=_(" by Alireza Ghavami"),
                      font=("Segoe UI", 9), foreground="#ffffff",
                      background="#1e1e1e").pack(side=tk.LEFT)
            ttk.Label(credit_frame, text="❤️",
                      font=("Segoe UI", 9), foreground="#ff4444",
                      background="#1e1e1e").pack(side=tk.LEFT)
            ttk.Label(credit_frame, text=_("Made with "),
                      font=("Segoe UI", 9), foreground="#ffffff",
                      background="#1e1e1e").pack(side=tk.LEFT)
        else:
            ttk.Label(credit_frame, text=_("Made with "),
                      font=("Segoe UI", 9), foreground="#ffffff",
                      background="#1e1e1e").pack(side=tk.LEFT)
            ttk.Label(credit_frame, text="❤️",
                      font=("Segoe UI", 9), foreground="#ff4444",
                      background="#1e1e1e").pack(side=tk.LEFT)
            ttk.Label(credit_frame, text=_(" by Alireza Ghavami"),
                      font=("Segoe UI", 9), foreground="#ffffff",
                      background="#1e1e1e").pack(side=tk.LEFT)

        # ---------- Canvas ----------
        self.canvas_frame = ttk.Frame(self.root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        zoom_bar = ttk.Frame(self.canvas_frame)
        zoom_bar.pack(side=tk.TOP, fill=tk.X, pady=(0, 2))
        zoom_side = tk.LEFT if self.current_lang == 'fa' else tk.RIGHT
        self.zoom_btn = ttk.Button(zoom_bar, text=_("🔍 Zoom"),
                                   command=self.toggle_zoom, width=12)
        self.zoom_btn.pack(side=zoom_side)
        self.canvas = tk.Canvas(self.canvas_frame, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self._bind_canvas_zoom_and_tooltip()

        if self.solutions:
            self.show_current_solution()
        else:
            self.draw_empty_board(self.board_size)

    # ---------- Language Toggle ----------
    def toggle_language(self):
        new_lang = 'fa' if self.current_lang == 'en' else 'en'
        self.current_lang = new_lang
        set_language(new_lang)

    def rebuild_ui(self):
        self.build_ui()

    @staticmethod
    def _validate_n(new_value: str) -> bool:
        if new_value == "":
            return True
        return new_value.isdigit()

    @staticmethod
    def _lighten(hex_color: str) -> str:
        r, g, b = hex_to_rgb(hex_color)
        r = min(255, r + 40)
        g = min(255, g + 40)
        b = min(255, b + 40)
        return f'#{r:02x}{g:02x}{b:02x}'

    def _get_trial_counts(self) -> Tuple[int, int]:
        try:
            single = int(self.single_trials_var.get())
            if single <= 0:
                single = 50
        except:
            single = 50
        try:
            all_trials = int(self.all_trials_var.get())
            if all_trials <= 0:
                all_trials = 500
        except:
            all_trials = 500
        return single, all_trials

    def _get_ga_params(self) -> Tuple[int, float, int]:
        try:
            pop = int(self.ga_pop_entry.get().strip())
            if pop < 2:
                pop = 20
        except:
            pop = 20
        try:
            mut = float(self.ga_mut_entry.get().strip())
            if not (0 <= mut <= 1):
                mut = 0.20
        except:
            mut = 0.20
        try:
            max_gen = int(self.ga_max_gen_entry.get().strip())
            if max_gen < 1:
                max_gen = 100
        except:
            max_gen = 100
        return pop, mut, max_gen

    def _get_speed(self) -> int:
        try:
            ms = int(self.speed_var.get())
            if ms <= 0:
                ms = 1000
        except:
            ms = 1000
        return ms

    def _bind_canvas_zoom_and_tooltip(self):
        self.canvas.bind("<Enter>", self.show_canvas_tooltip)
        self.canvas.bind("<Leave>", self.hide_canvas_tooltip)
        self.canvas.bind("<Motion>", self.move_canvas_tooltip)
        self.canvas.bind("<Button-1>", lambda e: self.toggle_zoom())

    def show_help_tooltip(self, _event: tk.Event):
        if self.tooltip_window: return
        tw = tk.Toplevel(self.root)
        tw.wm_overrideredirect(True)
        msg = _(
            "First solutions may differ between algorithms.\n"
            "DFS (stack), BFS, UCS, A* often yield different orders.\n"
            "Backtracking/IDDFS can also differ from the others.\n"
            "Stochastic algorithms (Hill, SA, Beam, GA) are non‑deterministic."
        )
        justify_style = tk.RIGHT if self.current_lang == 'fa' else tk.LEFT
        label = tk.Label(tw, text=msg, background="#2d2d2d", foreground="#ffffff",
                         font=("Segoe UI", 9), justify=justify_style,
                         relief=tk.SOLID, borderwidth=1, padx=5, pady=5)
        label.pack()
        tw.update_idletasks()
        w = tw.winfo_reqwidth()
        final_x = _event.x_root - w - 15 if self.current_lang == 'fa' else _event.x_root + 15
        tw.wm_geometry(f"+{final_x}+{_event.y_root}")
        self.tooltip_window = tw

    def hide_help_tooltip(self, _event: tk.Event):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None

    def show_canvas_tooltip(self, event: tk.Event):
        if self.canvas_tooltip: return
        msg = _("Click to zoom out") if self.zoomed else _("Click to zoom in")
        self.canvas_tooltip = tw = tk.Toplevel(self.root)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{event.x_root+15}+{event.y_root+15}")
        self.tooltip_label = tk.Label(tw, text=msg, background="#2d2d2d",
                                      foreground="#ffffff", font=("Segoe UI", 9),
                                      relief=tk.SOLID, borderwidth=1, padx=5, pady=2)
        self.tooltip_label.pack()

    def hide_canvas_tooltip(self, _event: tk.Event):
        if self.canvas_tooltip:
            self.canvas_tooltip.destroy()
            self.canvas_tooltip = None
            self.tooltip_label = None

    def move_canvas_tooltip(self, event: tk.Event):
        if self.canvas_tooltip:
            self.canvas_tooltip.geometry(f"+{event.x_root+15}+{event.y_root+15}")

    def toggle_zoom(self):
        self.zoomed = not self.zoomed
        if self.zoomed:
            self.zoom_btn.config(text=_("🔍 Zoomout"))
            for frame in [self.algo_frame, self.beam_trials_frame,
                          self.ga_frame,
                          self.stats_frame, self.perf_frame]:
                frame.pack_forget()
            self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        else:
            self.zoom_btn.config(text=_("🔍 Zoom"))
            for frame in [self.algo_frame, self.beam_trials_frame,
                          self.ga_frame,
                          self.stats_frame, self.nav_frame, self.perf_frame,
                          self.canvas_frame]:
                frame.pack_forget()
            self.algo_frame.pack(fill=tk.X)
            self.beam_trials_frame.pack(fill=tk.X)
            self.ga_frame.pack(fill=tk.X)
            self.stats_frame.pack(fill=tk.X)
            self.nav_frame.pack(fill=tk.X)
            self.perf_frame.pack(anchor='e' if self.current_lang == 'fa' else 'w', fill=tk.X)
            self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.canvas.event_generate("<Configure>")

    def _on_n_changed(self, *_args: object) -> None:
        self.last_run_algo = None
        self.last_run_n = None
        if not self.is_calculating:
            try:
                n = int(self.n_var.get().strip())
                if n >= 4:
                    self.board_size = n
                    self.draw_empty_board(n)
            except:
                pass

    def on_toggle_find_all(self) -> None:
        if self.is_calculating:
            return
        if self.last_run_algo and self.last_run_algo != "Backtracking":
            algo = self.last_run_algo
            self.last_run_algo = None
            self.last_run_n = None
            self.start_solving_algorithm(algo)

    def start_solving_algorithm(self, algo_code: str) -> None:
        if self.is_calculating:
            return
        try:
            n = int(self.n_var.get().strip())
        except ValueError:
            messagebox.showerror(_("Invalid Input"), _("Please enter a valid integer for N."))
            return
        if n < 4:
            messagebox.showinfo(_("No Solutions"), _("No solutions exist for N={}. Please enter N ≥ 4.").format(n))
            return
        if n > 14:
            messagebox.showwarning(_("Large N"), _("N > 14 may freeze the application or take too long."))
            return

        if algo_code == "Backtracking":
            self.find_all_check.config(state=tk.DISABLED)
            find_all = True
        else:
            self.find_all_check.config(state=tk.NORMAL)
            find_all = self.find_all_var.get()

        effective_algo = algo_code
        if algo_code == "DFS" and find_all:
            effective_algo = "Backtracking"

        self._show_algorithm_description(effective_algo)
        self.cancel_event.clear()
        self.is_calculating = True
        self.stop_auto_play()

        for btn in self.algo_buttons.values():
            btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.n_entry.config(state=tk.DISABLED)
        self.prev_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.DISABLED)
        self.auto_play_btn.config(state=tk.DISABLED)

        self.status_label.config(text=self._rtl_text(_("Calculating with {} for N={}...").format(effective_algo, n)))
        self.solutions = []
        self.all_solutions_raw = []
        self.unique_solutions_list = []
        self.current_solution_index = 0
        self.all_count_label.config(text=self._rtl_text(_("Solutions ...")))
        self.unique_count_label.config(text=self._rtl_text(_("Unique ...")))
        self.perf_algo_label.config(text=self._rtl_text(effective_algo))
        self.perf_time_label.config(text="...")
        self.perf_error_label.config(text="...")

        self.calculation_thread = threading.Thread(
            target=self._solve_in_thread, args=(n, effective_algo, find_all, algo_code), daemon=True)
        self.calculation_thread.start()

    def stop_solving(self) -> None:
        if self.is_calculating:
            self.cancel_event.set()
            self.status_label.config(text=self._rtl_text(_("Stopping... Please wait.")))
            self.stop_btn.config(state=tk.DISABLED)

    def _show_algorithm_description(self, code: str) -> None:
        desc = get_algo_descriptions().get(code, "")
        self.explanation_text.config(state=tk.NORMAL)
        self.explanation_text.delete("1.0", tk.END)
        self.explanation_text.insert("1.0", self._rtl_text(desc))
        if self.current_lang == 'fa':
            self.explanation_text.tag_add('rtl', '1.0', 'end')
        self.explanation_text.config(state=tk.DISABLED)

    def show_about_window(self):
        about_win = tk.Toplevel(self.root)
        about_win.title(_("About This Application"))
        about_win.configure(bg="#2b2b2b")
        about_win.resizable(False, False)

        info = (
            _("Developer: Alireza Ghavami\n")
            + _("University: Shamsipour National Skills College\n")
            + _("Supervisor: Mr. Seyed Ruhollah Mirhoseini\n")
            + _("Course: Artificial Intelligence\n\n")
            + _("This application solves the N-Queens problem using\n")
            + _("multiple deterministic and stochastic algorithms.\n")
            + _("For more projects, visit the GitHub repository.")
        )

        lbl = tk.Label(about_win, text=info, justify=tk.LEFT,
                       bg="#2b2b2b", fg="#ffffff", font=("Segoe UI", 10), padx=20, pady=20)
        if self.current_lang == 'fa':
            lbl.config(justify=tk.RIGHT, anchor='e')
        lbl.pack()

        def open_github():
            webbrowser.open_new("https://github.com/alirezaghavami")

        gh_btn = ttk.Button(about_win, text=_("Open GitHub Repository"), command=open_github)
        gh_btn.pack(pady=(0, 10))

        license_label = ttk.Label(about_win, text=_("License:"),
                                  background="#2b2b2b", foreground="#ffffff",
                                  font=("Segoe UI", 10, "bold"))
        license_label.pack(pady=(10, 0), anchor='w' if self.current_lang == 'en' else 'e')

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
        license_box = tk.Text(about_win, height=12, width=70, bg="#2d2d2d", fg="#ffffff",
                              font=("Consolas", 9), wrap=tk.WORD, relief=tk.FLAT, borderwidth=2)
        license_box.insert("1.0", license_text)
        license_box.config(state=tk.DISABLED)
        license_box.pack(padx=20, pady=(5, 10), fill=tk.BOTH, expand=True)

        close_btn = ttk.Button(about_win, text=_("Close"), command=about_win.destroy)
        close_btn.pack(pady=(0, 10))

    # ---------- Stochastic solving ----------
    def _solve_stochastic(self, n: int, algo: str) -> None:
        single_trials, _ = self._get_trial_counts()
        successes = 0
        first_solution = None
        total_time = 0.0
        completed = 0

        for _ in range(single_trials):
            if self.cancel_event.is_set():
                break
            t0 = time.time()
            sol = None
            if algo == "HILL":
                sol = hill_climbing_nqueens(n, self.cancel_event)
            elif algo == "SA":
                sol = simulated_annealing_nqueens(n, self.cancel_event)
            elif algo == "BEAM":
                try:
                    k = int(self.beam_entry.get().strip())
                except:
                    k = 20
                sol = local_beam_search_nqueens(n, k, self.cancel_event)
            elif algo == "GA":
                pop_size, mut_rate, max_gen = self._get_ga_params()
                sol = genetic_algorithm_nqueens(n, self.cancel_event,
                                                pop_size, mut_rate, max_gen)
            elapsed_trial = time.time() - t0
            total_time += elapsed_trial
            completed += 1
            if sol is not None:
                successes += 1
                if first_solution is None:
                    first_solution = sol
        cancelled = self.cancel_event.is_set()
        avg_time = total_time / max(1, completed) if completed > 0 else 0.0
        error_rate = 1.0 - (successes / completed) if completed > 0 else 1.0
        if not cancelled:
            self.root.after(0, self._on_stochastic_finished, algo, first_solution,
                            avg_time, error_rate, successes, completed)
        else:
            self.root.after(0, self._on_cancelled, total_time, algo)

    def _find_all_stochastic(self, n: int, algo: str, start_time: float) -> None:
        _, all_trials = self._get_trial_counts()
        unique_solutions_set: Set[Tuple[int, ...]] = set()
        successes = 0
        total_time = 0.0
        completed = 0

        for _ in range(all_trials):
            if self.cancel_event.is_set():
                break
            t0 = time.time()
            sol = None
            if algo == "HILL":
                sol = hill_climbing_nqueens(n, self.cancel_event)
            elif algo == "SA":
                sol = simulated_annealing_nqueens(n, self.cancel_event)
            elif algo == "BEAM":
                try:
                    k = int(self.beam_entry.get().strip())
                except:
                    k = 20
                sol = local_beam_search_nqueens(n, k, self.cancel_event)
            elif algo == "GA":
                pop_size, mut_rate, max_gen = self._get_ga_params()
                sol = genetic_algorithm_nqueens(n, self.cancel_event,
                                                pop_size, mut_rate, max_gen)
            elapsed_trial = time.time() - t0
            total_time += elapsed_trial
            completed += 1
            if sol is not None:
                successes += 1
                unique_solutions_set.add(tuple(sol))
        cancelled = self.cancel_event.is_set()
        avg_time = total_time / max(1, completed) if completed > 0 else 0.0
        error_rate = 1.0 - (successes / completed) if completed > 0 else 1.0
        all_solutions_list = [list(t) for t in unique_solutions_set]
        if not cancelled:
            self.root.after(0, self._on_all_stochastic_finished, algo, all_solutions_list,
                            avg_time, error_rate, successes, completed)
        else:
            self.root.after(0, self._on_cancelled, total_time, algo)

    def _solve_in_thread(self, n: int, algo: str, find_all: bool, original_algo: str) -> None:
        start = time.time()
        try:
            if find_all:
                if algo == "Backtracking":
                    solver = NQueensSolver(n, cancel_event=self.cancel_event)
                    solver.solve_all()
                    elapsed = time.time() - start
                    if not self.cancel_event.is_set():
                        self.root.after(0, self._on_backtracking_finished, solver, elapsed, original_algo)
                    else:
                        self.root.after(0, self._on_cancelled, elapsed, algo)
                elif algo in ("HILL", "SA", "BEAM", "GA"):
                    self._find_all_stochastic(n, algo, start)
                else:
                    all_solutions: List[List[int]] = []
                    if algo == "DFS":
                        all_solutions = dfs_all_nqueens(n, self.cancel_event)
                    elif algo == "BFS":
                        all_solutions = bfs_all_nqueens(n, self.cancel_event)
                    elif algo == "IDDFS":
                        all_solutions = iddfs_all_nqueens(n, self.cancel_event)
                    elif algo == "UCS":
                        all_solutions = ucs_all_nqueens(n, self.cancel_event)
                    elif algo == "A*":
                        all_solutions = astar_all_nqueens(n, self.cancel_event)
                    elapsed = time.time() - start
                    if not self.cancel_event.is_set():
                        self.root.after(0, self._on_all_deterministic_finished,
                                        algo, all_solutions, elapsed, original_algo)
                    else:
                        self.root.after(0, self._on_cancelled, elapsed, algo)
            else:
                if algo == "Backtracking":
                    solver = NQueensSolver(n, cancel_event=self.cancel_event)
                    solver.solve_all()
                    elapsed = time.time() - start
                    if not self.cancel_event.is_set():
                        self.root.after(0, self._on_backtracking_finished, solver, elapsed, original_algo)
                    else:
                        self.root.after(0, self._on_cancelled, elapsed, algo)
                elif algo in ("HILL", "SA", "BEAM", "GA"):
                    self._solve_stochastic(n, algo)
                else:
                    sol = None
                    if algo == "DFS":
                        sol = dfs_nqueens(n, self.cancel_event)
                    elif algo == "BFS":
                        sol = bfs_nqueens(n, self.cancel_event)
                    elif algo == "IDDFS":
                        sol = iddfs_nqueens(n, self.cancel_event)
                    elif algo == "UCS":
                        sol = ucs_nqueens(n, self.cancel_event)
                    elif algo == "A*":
                        sol = astar_nqueens(n, self.cancel_event)
                    elapsed = time.time() - start
                    if not self.cancel_event.is_set():
                        self.root.after(0, self._on_deterministic_finished,
                                        algo, sol, elapsed, 0.0, original_algo)
                    else:
                        self.root.after(0, self._on_cancelled, elapsed, algo)
        except Exception as e:
            elapsed = time.time() - start
            self.root.after(0, self._on_error, algo, str(e), elapsed)

    # ---------- Finish callbacks ----------
    def _on_all_deterministic_finished(self, algo: str, all_solutions: List[List[int]],
                                      elapsed: float, original_algo: str) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        self.all_solutions_raw = all_solutions
        self.board_size = len(all_solutions[0]) if all_solutions else 0
        n = self.board_size
        self.unique_solutions_list = compute_unique(all_solutions, n) if all_solutions else []
        self.solutions = all_solutions
        self.show_unique.set(False)
        self.current_solution_index = 0
        self.all_count_label.config(text=self._rtl_text(_("All solutions {}").format(len(all_solutions))))
        self.unique_count_label.config(text=self._rtl_text(_("Unique solutions {}").format(len(self.unique_solutions_list))))
        self.status_label.config(text=self._rtl_text(_(f"{algo} found all solutions in {elapsed:.2f}s.")))
        self.perf_time_label.config(text=self._rtl_text(f"{elapsed:.3f}s"))
        self.perf_error_label.config(text=self._rtl_text(_("0% (deterministic)")))
        self.last_run_algo = original_algo
        self.last_run_n = self.board_size
        self._finish_common()

    def _on_backtracking_finished(self, solver: NQueensSolver, elapsed: float, original_algo: str) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        self.board_size = solver.n
        self.all_solutions_raw = solver.all_solutions
        self.unique_solutions_list = solver.unique_solutions
        self.solutions = solver.all_solutions
        self.show_unique.set(False)
        self.current_solution_index = 0
        self.all_count_label.config(text=self._rtl_text(_("All solutions {}").format(len(solver.all_solutions))))
        self.unique_count_label.config(text=self._rtl_text(_("Unique solutions {}").format(len(solver.unique_solutions))))
        self.status_label.config(text=self._rtl_text(_(f"Backtracking finished in {elapsed:.2f}s.")))
        self.perf_time_label.config(text=self._rtl_text(f"{elapsed:.3f}s"))
        self.perf_error_label.config(text=self._rtl_text(_("0% (deterministic)")))
        self.last_run_algo = "Backtracking"
        self.last_run_n = solver.n
        self._finish_common()

    def _on_all_stochastic_finished(self, algo: str, solutions: List[List[int]],
                                   avg_time: float, error_rate: float,
                                   successes: int, total: int) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        self.all_solutions_raw = solutions
        self.board_size = len(solutions[0]) if solutions else 0
        n = self.board_size
        self.unique_solutions_list = compute_unique(solutions, n) if solutions else []
        self.solutions = solutions
        self.show_unique.set(False)
        self.current_solution_index = 0
        if solutions:
            self.all_count_label.config(text=self._rtl_text(_("Solutions found {}").format(len(solutions))))
            self.unique_count_label.config(text=self._rtl_text(_("Unique {}").format(len(self.unique_solutions_list))))
            self.status_label.config(text=self._rtl_text(_(f"{algo}: {len(solutions)} unique solutions in {successes}/{total} successes.")))
            self.perf_time_label.config(text=self._rtl_text(f"avg {avg_time:.3f}s"))
            self.perf_error_label.config(text=self._rtl_text(f"{error_rate*100:.1f}% failed"))
        else:
            self.all_count_label.config(text=self._rtl_text(_("No solutions found")))
            self.unique_count_label.config(text=self._rtl_text(_("Unique 0")))
            self.status_label.config(text=self._rtl_text(_(f"{algo}: no solutions found in {total} trials.")))
            self.perf_time_label.config(text=self._rtl_text(f"avg {avg_time:.3f}s"))
            self.perf_error_label.config(text=self._rtl_text(_("100% failed")))
            try:
                n = int(self.n_var.get())
            except:
                n = "?"
            messagebox.showinfo(_("No Solution"),
                                self._rtl_text(_(f"{algo} could not find any solution after {total} trials for N={n}.")))
        self.last_run_algo = algo
        self.last_run_n = self.board_size
        self._finish_common()

    def _on_deterministic_finished(self, algo: str, sol: Optional[List[int]],
                                  elapsed: float, error_rate: float,
                                  original_algo: str) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        if sol is not None:
            self.solutions = [sol]
            self.board_size = len(sol)
            self.current_solution_index = 0
            self.all_count_label.config(text=self._rtl_text(_("Solution found 1")))
            self.unique_count_label.config(text=self._rtl_text(_("Unique 1")))
            self.status_label.config(text=self._rtl_text(_(f"{algo} found a solution in {elapsed:.2f}s.")))
            self.perf_time_label.config(text=self._rtl_text(f"{elapsed:.3f}s"))
            self.perf_error_label.config(text=self._rtl_text(_("0% (deterministic)")))
        else:
            self.solutions = []
            self.all_count_label.config(text=self._rtl_text(_("No solution found")))
            self.unique_count_label.config(text=self._rtl_text(_("Unique 0")))
            self.status_label.config(text=self._rtl_text(_(f"{algo} did not find a solution in {elapsed:.2f}s.")))
            self.perf_time_label.config(text=self._rtl_text(f"{elapsed:.3f}s"))
            self.perf_error_label.config(text="N/A")
            try:
                n = int(self.n_var.get())
            except:
                n = "?"
            messagebox.showinfo(_("No Solution"),
                                self._rtl_text(_(f"{algo} did not find any solution for N={n}.")))
        self.last_run_algo = original_algo
        self.last_run_n = len(sol) if sol else 0
        self._finish_common()

    def _on_stochastic_finished(self, algo: str, first_solution: Optional[List[int]],
                               avg_time: float, error_rate: float,
                               successes: int, total: int) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        if first_solution is not None:
            self.solutions = [first_solution]
            self.board_size = len(first_solution)
            self.current_solution_index = 0
            self.all_count_label.config(text=self._rtl_text(_("Solution found 1")))
            self.unique_count_label.config(text=self._rtl_text(_("Unique 1")))
            self.status_label.config(text=self._rtl_text(_(f"{algo}: {successes}/{total} runs successful.")))
            self.perf_time_label.config(text=self._rtl_text(f"avg {avg_time:.3f}s"))
            self.perf_error_label.config(text=self._rtl_text(f"{error_rate*100:.1f}% failed"))
        else:
            self.solutions = []
            self.all_count_label.config(text=self._rtl_text(_("No solution found")))
            self.unique_count_label.config(text=self._rtl_text(_("Unique 0")))
            self.status_label.config(text=self._rtl_text(_(f"{algo}: all {total} runs failed.")))
            self.perf_time_label.config(text=self._rtl_text(f"avg {avg_time:.3f}s"))
            self.perf_error_label.config(text=self._rtl_text(_("100% failed")))
            try:
                n = int(self.n_var.get())
            except:
                n = "?"
            messagebox.showinfo(_("No Solution"),
                                self._rtl_text(_(f"{algo} could not find any solution after {total} trials for N={n}.")))
        self.last_run_algo = algo
        self.last_run_n = len(first_solution) if first_solution else 0
        self._finish_common()

    def _on_cancelled(self, elapsed: float, algo: str) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        self.status_label.config(text=self._rtl_text(_(f"{algo} cancelled after {elapsed:.2f}s.")))
        self.all_count_label.config(text=self._rtl_text(_("Solutions --")))
        self.unique_count_label.config(text=self._rtl_text(_("Unique --")))
        self.perf_time_label.config(text="--")
        self.perf_error_label.config(text="--")
        self.solutions = []
        self.last_run_algo = None
        self.last_run_n = None
        self._finish_common()

    def _on_error(self, algo: str, err_msg: str, elapsed: float) -> None:
        self.is_calculating = False
        self.cancel_event.clear()
        messagebox.showerror(_("Algorithm Error"), f"{algo} failed:\n{err_msg}")
        self.status_label.config(text=self._rtl_text(_(f"{algo} error after {elapsed:.2f}s.")))
        self.all_count_label.config(text=self._rtl_text(_("Solutions --")))
        self.unique_count_label.config(text=self._rtl_text(_("Unique --")))
        self.perf_time_label.config(text="--")
        self.perf_error_label.config(text="--")
        self.solutions = []
        self._finish_common()

    def _update_nav_buttons(self) -> None:
        total = len(self.solutions)
        if total > 1:
            self.prev_btn.config(state=tk.NORMAL if self.current_solution_index > 0 else tk.DISABLED)
            self.next_btn.config(state=tk.NORMAL if self.current_solution_index < total - 1 else tk.DISABLED)
            self.auto_play_btn.config(state=tk.NORMAL)
        else:
            self.prev_btn.config(state=tk.DISABLED)
            self.next_btn.config(state=tk.DISABLED)
            self.auto_play_btn.config(state=tk.DISABLED)

    def _finish_common(self) -> None:
        for btn in self.algo_buttons.values():
            btn.config(state=tk.NORMAL)

        if self.all_solutions_raw:
            self.unique_check.config(state=tk.NORMAL)
        else:
            self.unique_check.config(state=tk.DISABLED)

        self.stop_btn.config(state=tk.DISABLED)
        self.n_entry.config(state=tk.NORMAL)
        self._update_nav_buttons()
        if not self.solutions:
            self.draw_empty_board(self.board_size)
        else:
            self.show_current_solution()

    def show_current_solution(self) -> None:
        if not self.solutions:
            self.draw_empty_board(self.board_size)
            self.solution_info.config(text=self._rtl_text(_("No solutions to display")))
            return
        sol = self.solutions[self.current_solution_index]
        self.draw_board(sol)
        self.solution_info.config(
            text=self._rtl_text(_("Solution {} / {}").format(self.current_solution_index + 1, len(self.solutions))))
        self._update_nav_buttons()

    def show_previous(self) -> None:
        if self.current_solution_index > 0:
            self.current_solution_index -= 1
            self.show_current_solution()

    def show_next(self) -> None:
        if self.current_solution_index < len(self.solutions) - 1:
            self.current_solution_index += 1
            self.show_current_solution()

    def on_toggle_unique(self) -> None:
        if not self.all_solutions_raw:
            return
        self.stop_auto_play()
        if self.show_unique.get():
            self.solutions = self.unique_solutions_list
        else:
            self.solutions = self.all_solutions_raw
        self.current_solution_index = 0
        self.show_current_solution()
        self._finish_common()

    def on_toggle_distinct(self) -> None:
        if self.solutions:
            self.show_current_solution()

    def toggle_auto_play(self) -> None:
        if self.auto_playing:
            self.stop_auto_play()
        else:
            self.start_auto_play()

    def start_auto_play(self) -> None:
        if len(self.solutions) <= 1:
            return
        self.current_solution_index = 0
        self.show_current_solution()
        self.auto_playing = True
        self.auto_play_btn.config(text=_("⏸ Stop Auto"))
        self.prev_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.DISABLED)
        self.n_entry.config(state=tk.DISABLED)
        for btn in self.algo_buttons.values():
            btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.DISABLED)
        delay = self._get_speed()
        self.auto_play_timer_id = self.root.after(delay, self._auto_advance)

    def stop_auto_play(self) -> None:
        if self.auto_play_timer_id is not None:
            self.root.after_cancel(self.auto_play_timer_id)
            self.auto_play_timer_id = None
        self.auto_playing = False
        self.auto_play_btn.config(text=_("▶ Auto Play"))
        self.n_entry.config(state=tk.NORMAL)
        self._finish_common()

    def _auto_advance(self) -> None:
        if not self.auto_playing:
            return
        if self.current_solution_index >= len(self.solutions) - 1:
            self.stop_auto_play()
            return
        self.current_solution_index += 1
        self.show_current_solution()
        delay = self._get_speed()
        self.auto_play_timer_id = self.root.after(delay, self._auto_advance)

    def draw_empty_board(self, n: int) -> None:
        self.canvas.delete("all")
        if n < 4:
            return
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1 or ch <= 1:
            cw, ch = 600, 600
        size = min(cw, ch) - 20
        cell = size // n
        ox = (cw - cell * n) // 2
        oy = (ch - cell * n) // 2
        light = "#d18b47"
        dark = "#5c3a21"
        for row in range(n):
            for col in range(n):
                x1 = ox + col * cell
                y1 = oy + row * cell
                fill = light if (row + col) % 2 == 0 else dark
                self.canvas.create_rectangle(
                    x1, y1, x1+cell, y1+cell, fill=fill, outline="#1e1e1e", width=1)

    def draw_board(self, solution: List[int]) -> None:
        self.canvas.delete("all")
        if not solution:
            return
        n = len(solution)
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1 or ch <= 1:
            cw, ch = 600, 600
        size = min(cw, ch) - 20
        cell = size // n
        ox = (cw - cell * n) // 2
        oy = (ch - cell * n) // 2
        light = "#d18b47"
        dark = "#5c3a21"
        for row in range(n):
            for col in range(n):
                x1 = ox + col * cell
                y1 = oy + row * cell
                fill = light if (row + col) % 2 == 0 else dark
                self.canvas.create_rectangle(
                    x1, y1, x1+cell, y1+cell, fill=fill, outline="#1e1e1e", width=1)

        use_distinct = self.distinct_queens.get()
        queen_colors = distinct_colors(n) if use_distinct else []
        for row, col in enumerate(solution):
            xc = ox + col * cell + cell//2
            yc = oy + row * cell + cell//2
            r = int(cell * 0.35)
            if use_distinct:
                fc = queen_colors[row]
                tc = "#000000" if is_light(fc) else "#ffffff"
                oc = "#ffd966"
            else:
                fc = "#b03060"
                tc = "#ffd966"
                oc = "#ffd966"
            self.canvas.create_oval(xc-r, yc-r, xc+r, yc+r,
                                    fill=fc, outline=oc, width=2)
            self.canvas.create_text(xc, yc, text="♕",
                                    font=("Segoe UI", int(cell*0.5)), fill=tc)

    def on_canvas_resize(self, event: tk.Event) -> None:
        if self.solutions and self.current_solution_index < len(self.solutions):
            self.draw_board(self.solutions[self.current_solution_index])
        else:
            self.draw_empty_board(self.board_size)

if __name__ == "__main__":
    root = tk.Tk()
    app = NQueensApp(root)
    root.mainloop()