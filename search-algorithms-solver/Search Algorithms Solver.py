# Made by Alireza Ghavami
import tkinter as tk
from tkinter import scrolledtext, messagebox
from collections import deque
import heapq
import re
import random
import math
import gettext
import os
import webbrowser
from typing import Dict, List, Optional, Set, Tuple

# ------------------------------------------------------------
# Internationalisation (i18n)
# ------------------------------------------------------------
def setup_i18n(lang='en'):
    try:
        localedir = os.path.join(os.path.dirname(__file__), 'locale')
        t = gettext.translation('graphsearch', localedir=localedir, languages=[lang], fallback=True)
        t.install()
        return t.gettext
    except Exception:
        return gettext.gettext

_ = setup_i18n()

def set_language(lang):
    global _
    _ = setup_i18n(lang)
    if hasattr(TreeSearchApp, 'instance') and TreeSearchApp.instance:
        TreeSearchApp.instance.rebuild_ui()

# ------------------------------------------------------------
# Graph / Tree Representation
# ------------------------------------------------------------
class Tree:
    def __init__(self) -> None:
        self.adj: Dict[str, List[Tuple[str, float]]] = {}
        self.nodes: Set[str] = set()

    def add_edge(self, u: str, v: str, weight: float = 1.0) -> None:
        self.nodes.add(u)
        self.nodes.add(v)
        self.adj.setdefault(u, []).append((v, weight))
        self.adj.setdefault(v, []).append((u, weight))

    def get_neighbors(self, node: str) -> List[Tuple[str, float]]:
        return self.adj.get(node, [])

    def is_tree(self) -> bool:
        if not self.nodes:
            return True
        visited: Set[str] = set()
        start = next(iter(self.nodes))
        stack = [start]
        while stack:
            node = stack.pop()
            if node not in visited:
                visited.add(node)
                for nb, _w in self.adj.get(node, []):
                    if nb not in visited:
                        stack.append(nb)
        if len(visited) != len(self.nodes):
            return False
        edge_count = sum(len(neighbors) for neighbors in self.adj.values()) // 2
        return edge_count == len(self.nodes) - 1

    def find_root(self) -> Optional[str]:
        if not self.nodes:
            return None
        return min(sorted(self.nodes, key=str), key=lambda n: len(self.adj.get(n, [])))

# ------------------------------------------------------------
# Search Algorithms (deterministic ones)
# ------------------------------------------------------------
def dfs(tree: Tree, start: str, goal: str) -> Tuple[Optional[List[str]], Optional[float]]:
    stack: List[Tuple[str, List[str]]] = [(start, [start])]
    visited: Set[str] = set()
    while stack:
        node, path = stack.pop()
        if node == goal:
            return path, None
        if node not in visited:
            visited.add(node)
            for nb, _w in tree.get_neighbors(node):
                if nb not in visited:
                    stack.append((nb, path + [nb]))
    return None, None

def bfs(tree: Tree, start: str, goal: str) -> Tuple[Optional[List[str]], Optional[float]]:
    queue: deque[Tuple[str, List[str]]] = deque([(start, [start])])
    visited: Set[str] = {start}
    while queue:
        node, path = queue.popleft()
        if node == goal:
            return path, None
        for nb, _w in tree.get_neighbors(node):
            if nb not in visited:
                visited.add(nb)
                queue.append((nb, path + [nb]))
    return None, None

def iddfs(tree: Tree, start: str, goal: str, max_depth: int = 100) -> Tuple[Optional[List[str]], Optional[float]]:
    def dls(node: str, goal: str, depth: int, path: List[str], visited: Set[str]) -> Optional[List[str]]:
        if depth == 0:
            return None
        if node == goal:
            return path
        for nb, _w in tree.get_neighbors(node):
            if nb not in visited:
                visited.add(nb)
                res = dls(nb, goal, depth - 1, path + [nb], visited)
                if res:
                    return res
                visited.remove(nb)
        return None

    for depth in range(1, max_depth + 1):
        visited: Set[str] = {start}
        result = dls(start, goal, depth, [start], visited)
        if result:
            return result, None
    return None, None

def ucs(tree: Tree, start: str, goal: str) -> Tuple[Optional[List[str]], Optional[float]]:
    pq: List[Tuple[float, str, List[str]]] = [(0.0, start, [start])]
    visited: Set[str] = set()
    while pq:
        cost, node, path = heapq.heappop(pq)
        if node == goal:
            return path, cost
        if node in visited:
            continue
        visited.add(node)
        for nb, weight in tree.get_neighbors(node):
            if nb not in visited:
                heapq.heappush(pq, (cost + weight, nb, path + [nb]))
    return None, None

def a_star(tree: Tree, start: str, goal: str, heuristic: Dict[str, float]) -> Tuple[Optional[List[str]], Optional[float]]:
    pq: List[Tuple[float, float, str, List[str]]] = [(heuristic.get(start, 0.0), 0.0, start, [start])]
    visited: Set[str] = set()
    while pq:
        f, g, node, path = heapq.heappop(pq)
        if node == goal:
            return path, g
        if node in visited:
            continue
        visited.add(node)
        for nb, weight in tree.get_neighbors(node):
            if nb not in visited:
                new_g = g + weight
                new_f = new_g + heuristic.get(nb, 0.0)
                heapq.heappush(pq, (new_f, new_g, nb, path + [nb]))
    return None, None

def sap(tree: Tree, node1: str, node2: str) -> Tuple[Optional[List[str]], Optional[float]]:
    if node1 == node2:
        return [node1], 0.0
    parent1: Dict[str, Optional[str]] = {node1: None}
    q1: deque[str] = deque([node1])
    parent2: Dict[str, Optional[str]] = {node2: None}
    q2: deque[str] = deque([node2])
    intersection: Optional[str] = None
    while q1 or q2:
        if q1:
            cur = q1.popleft()
            for nb, _w in tree.get_neighbors(cur):
                if nb not in parent1:
                    parent1[nb] = cur
                    q1.append(nb)
                if nb in parent2:
                    intersection = nb
                    break
        if intersection:
            break
        if q2:
            cur = q2.popleft()
            for nb, _w in tree.get_neighbors(cur):
                if nb not in parent2:
                    parent2[nb] = cur
                    q2.append(nb)
                if nb in parent1:
                    intersection = nb
                    break
        if intersection:
            break
    if not intersection:
        return None, None
    path1: List[str] = []
    cur: Optional[str] = intersection
    while cur is not None:
        path1.append(cur)
        cur = parent1[cur]
    path1.reverse()
    path2: List[str] = []
    cur = parent2[intersection]
    while cur is not None:
        path2.append(cur)
        cur = parent2[cur]
    full_path = path1 + path2
    cost = 0.0
    for i in range(len(full_path) - 1):
        u, v = full_path[i], full_path[i + 1]
        for nb, w in tree.get_neighbors(u):
            if nb == v:
                cost += w
                break
    return full_path, cost

# ------------------------------------------------------------
# Stochastic / Metaheuristic Path‑Finding Algorithms
# ------------------------------------------------------------

def _random_path(tree: Tree, start: str, goal: str, max_steps: int = 200) -> Optional[List[str]]:
    path = [start]
    current = start
    visited = {start}
    for __ in range(max_steps):
        if current == goal:
            return path
        neighbors = [n for n, _w in tree.get_neighbors(current) if n not in visited]
        if not neighbors:
            break
        nxt = random.choice(neighbors)
        visited.add(nxt)
        path.append(nxt)
        current = nxt
    return path if current == goal else None

def _path_cost(tree: Tree, path: List[str]) -> float:
    cost = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i+1]
        for nb, w in tree.get_neighbors(u):
            if nb == v:
                cost += w
                break
    return cost

def hill_climbing_path(tree: Tree, start: str, goal: str, max_restarts: int = 100) -> Tuple[Optional[List[str]], Optional[float]]:
    best_path = None
    best_cost = float('inf')
    for __ in range(max_restarts):
        current = _random_path(tree, start, goal)
        if current is None:
            continue
        current_cost = _path_cost(tree, current)
        while True:
            improved = False
            for i in range(1, len(current)-1):
                prev = current[i-1]
                nxt = current[i+1]
                for nb, w in tree.get_neighbors(prev):
                    if nb == nxt:
                        new_path = current[:i] + current[i+1:]
                        new_cost = _path_cost(tree, new_path)
                        if new_cost < current_cost:
                            current = new_path
                            current_cost = new_cost
                            improved = True
                            break
                if improved:
                    break
            if not improved:
                break
        if current_cost < best_cost:
            best_path = current
            best_cost = current_cost
    return (best_path, best_cost) if best_path else (None, None)

def simulated_annealing_path(tree: Tree, start: str, goal: str,
                             start_temp: float = 1000.0, end_temp: float = 0.01,
                             cooling: float = 0.998, max_restarts: int = 5) -> Tuple[Optional[List[str]], Optional[float]]:
    best_path = None
    best_cost = float('inf')
    for __ in range(max_restarts):
        current = _random_path(tree, start, goal)
        if current is None:
            continue
        current_cost = _path_cost(tree, current)
        temp = start_temp
        while temp > end_temp:
            i = random.randrange(1, len(current)-1)
            prev = current[i-1]
            nxt = current[i+1]
            for nb, w in tree.get_neighbors(prev):
                if nb == nxt:
                    new_path = current[:i] + current[i+1:]
                    new_cost = _path_cost(tree, new_path)
                    delta = new_cost - current_cost
                    if delta < 0 or random.random() < math.exp(-delta / temp):
                        current = new_path
                        current_cost = new_cost
                    break
            temp *= cooling
        if current_cost < best_cost:
            best_path = current
            best_cost = current_cost
    return (best_path, best_cost) if best_path else (None, None)

def beam_search_path(tree: Tree, start: str, goal: str, k: int = 5, max_steps: int = 100) -> Tuple[Optional[List[str]], Optional[float]]:
    beam: List[Tuple[List[str], float]] = [([start], 0.0)]
    for __ in range(max_steps):
        next_beam: List[Tuple[List[str], float]] = []
        for path, cost in beam:
            last = path[-1]
            if last == goal:
                return path, cost
            for nb, w in tree.get_neighbors(last):
                if nb not in path:
                    new_path = path + [nb]
                    new_cost = cost + w
                    next_beam.append((new_path, new_cost))
        if not next_beam:
            break
        next_beam.sort(key=lambda x: x[1])
        beam = next_beam[:k]
    return None, None

def genetic_algorithm_path(tree: Tree, start: str, goal: str,
                           pop_size: int = 50, generations: int = 100,
                           mutation_rate: float = 0.2) -> Tuple[Optional[List[str]], Optional[float]]:
    def fitness(ind: List[str]) -> float:
        return _path_cost(tree, ind) if ind[-1] == goal else float('inf')
    pop = []
    attempts = 0
    while len(pop) < pop_size and attempts < pop_size * 10:
        p = _random_path(tree, start, goal)
        if p is not None:
            pop.append(p)
        attempts += 1
    if not pop:
        return None, None
    for __ in range(generations):
        fits = [fitness(ind) for ind in pop]
        best_idx = min(range(len(fits)), key=lambda i: fits[i])
        if fits[best_idx] == 0:
            return pop[best_idx], 0.0
        new_pop = [pop[best_idx]]
        while len(new_pop) < pop_size:
            t1 = random.choices(pop, weights=[1/(f+1) for f in fits], k=1)[0] if any(f < float('inf') for f in fits) else random.choice(pop)
            t2 = random.choices(pop, weights=[1/(f+1) for f in fits], k=1)[0] if any(f < float('inf') for f in fits) else random.choice(pop)
            common = [n for n in t1 if n in t2 and n != start and n != goal]
            if common:
                cross_node = random.choice(common)
                idx1 = t1.index(cross_node)
                idx2 = t2.index(cross_node)
                child = t1[:idx1] + t2[idx2:]
            else:
                child = t1.copy()
            if random.random() < mutation_rate and len(child) > 2:
                i = random.randrange(1, len(child)-1)
                prev = child[i-1]
                nxt = child[i+1]
                for nb, _w in tree.get_neighbors(prev):
                    if nb == nxt:
                        child = child[:i] + child[i+1:]
                        break
            if child[0] != start:
                child.insert(0, start)
            if child[-1] != goal:
                pass
            if child[0] == start and child[-1] == goal:
                new_pop.append(child)
        pop = new_pop[:pop_size]
    best = min(pop, key=fitness)
    best_cost = fitness(best)
    return (best, best_cost) if best_cost < float('inf') else (None, None)

# ------------------------------------------------------------
# Tree Drawing on Canvas
# ------------------------------------------------------------
class TreeDrawer:
    def __init__(self, canvas: tk.Canvas, graph: Tree, root: Optional[str] = None,
                 directed_edges: Optional[Set[Tuple[str, str]]] = None,
                 heuristics: Optional[Dict[str, float]] = None,
                 node_order: Optional[List[str]] = None) -> None:
        self.canvas = canvas
        self.graph = graph
        self.root = root if root else graph.find_root()
        self.node_pos: Dict[str, Tuple[float, float]] = {}
        self.level_height = 80
        self.node_radius = 20
        self.directed_edges = directed_edges if directed_edges else set()
        self.heuristics = heuristics if heuristics else {}
        self.total_height = 500
        self.node_order = node_order if node_order else list(graph.nodes)

    def layout(self) -> None:
        if not self.root:
            return
        parent: Dict[str, Optional[str]] = {}
        level: Dict[str, int] = {}
        visited: Set[str] = set()
        q: deque[Tuple[str, int]] = deque([(self.root, 0)])
        visited.add(self.root)
        while q:
            node, lvl = q.popleft()
            level[node] = lvl
            for nb, _w in self.graph.get_neighbors(node):
                if nb not in visited:
                    visited.add(nb)
                    parent[nb] = node
                    q.append((nb, lvl + 1))
        max_lvl = max(level.values()) if level else 0
        level_nodes: Dict[int, List[str]] = {d: [] for d in range(max_lvl + 1)}
        for node, lvl in level.items():
            level_nodes[lvl].append(node)
        order_map = {name: i for i, name in enumerate(self.node_order)}
        for d in level_nodes:
            level_nodes[d].sort(key=lambda n: order_map.get(n, float('inf')))
        for __ in range(3):
            for d in range(1, max_lvl + 1):
                def barycenter(node: str) -> float:
                    prev_neighbors = [nb for nb, _w in self.graph.get_neighbors(node) if level.get(nb) == d - 1]
                    if not prev_neighbors:
                        return float('inf')
                    positions = [level_nodes[d-1].index(nb) for nb in prev_neighbors if nb in level_nodes[d-1]]
                    return sum(positions) / len(positions) if positions else float('inf')
                level_nodes[d].sort(key=lambda n: (barycenter(n), order_map.get(n, float('inf'))))
            for d in range(max_lvl - 1, -1, -1):
                def barycenter_next(node: str) -> float:
                    next_neighbors = [nb for nb, _w in self.graph.get_neighbors(node) if level.get(nb) == d + 1]
                    if not next_neighbors:
                        return float('inf')
                    positions = [level_nodes[d+1].index(nb) for nb in next_neighbors if nb in level_nodes[d+1]]
                    return sum(positions) / len(positions) if positions else float('inf')
                level_nodes[d].sort(key=lambda n: (barycenter_next(n), order_map.get(n, float('inf'))))
        width = self.canvas.winfo_width()
        margin = 50
        usable_width = width - 2 * margin
        for d, nodes in level_nodes.items():
            n = len(nodes)
            if n == 0:
                continue
            step = usable_width / max(n + 1, 2)
            for i, node in enumerate(nodes):
                x = margin + (i + 1) * step
                y = 80 + d * self.level_height
                self.node_pos[node] = (x, y)
        self.total_height = 80 + max_lvl * self.level_height + 100

    def draw(self) -> None:
        # محافظت در برابر Canvas از بین رفته
        if not self.canvas.winfo_exists():
            return
        self.canvas.delete("all")
        if not self.graph.nodes:
            return
        self.layout()
        self.canvas.config(scrollregion=(0, 0, self.canvas.winfo_width(), self.total_height))
        for (u, v) in self.directed_edges:
            if u not in self.node_pos or v not in self.node_pos:
                continue
            x1, y1 = self.node_pos[u]
            x2, y2 = self.node_pos[v]
            weight = None
            for nb, w in self.graph.get_neighbors(u):
                if nb == v:
                    weight = w
                    break
            if weight is None:
                continue
            self.canvas.create_line(x1, y1, x2, y2, fill="#AAAAAA", width=2)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if abs(x2 - x1) < 15:
                text_x = mx + 18
                text_y = my
            else:
                text_x = mx
                text_y = my - 15
            text_id = self.canvas.create_text(text_x, text_y, text=str(weight),
                                              fill="#FFD966", font=("Arial", 10, "bold"))
            bbox = self.canvas.bbox(text_id)
            if bbox:
                self.canvas.create_rectangle(bbox, fill="#2B2B2B", outline="", stipple="gray50")
                self.canvas.tag_raise(text_id)
        for node, (x, y) in self.node_pos.items():
            self.canvas.create_oval(x - self.node_radius, y - self.node_radius,
                                    x + self.node_radius, y + self.node_radius,
                                    fill="#3C3F41", outline="#5E81AC", width=2)
            self.canvas.create_text(x, y, text=str(node), fill="white", font=("Arial", 12, "bold"))
            if node in self.heuristics:
                self.canvas.create_text(x, y - self.node_radius - 12,
                                        text=f"h={self.heuristics[node]}",
                                        fill="#00FFFF", font=("Arial", 9, "bold"))

# ------------------------------------------------------------
# Main Application
# ------------------------------------------------------------
class TreeSearchApp:
    FORMULAS = {
        "DFS":  "DFS: Stack-based, LIFO. Explores deep first.\nPath may not be shortest.",
        "BFS":  "BFS: Queue-based, FIFO. Guarantees shortest path (unweighted).",
        "ID":   "ID (Iterative Deepening): Depth-limited DFS; increases depth until goal found.\nMemory-efficient and complete.",
        "UCS":  "UCS: Priority queue by path cost g(n). Expands least cumulative cost.\nOptimal for any non‑negative edge weights.",
        "A*":   "A*: f(n) = g(n) + h(n). Expands node with lowest estimated total cost.\nOptimal if h(n) is admissible & consistent.",
        "SAP":  "SAP (Shortest Ancestral Path): Finds LCA via bidirectional BFS;\npath cost = sum of edge weights between two nodes.",
        "HILL": "Hill Climbing: Random restart + steepest-ascent on path shortening.\nStochastic, may get stuck in local optima.",
        "SA":   "Simulated Annealing: Probabilistically accepts worse moves, cooling schedule.\nStochastic, can escape local optima.",
        "BEAM": "Beam Search: Keeps k best partial paths at each step.\nGreedy, not guaranteed optimal.",
        "GA":   "Genetic Algorithm: Population of paths, crossover & mutation.\nStochastic, explores solution space."
    }

    instance = None

    def __init__(self, root: tk.Tk) -> None:
        TreeSearchApp.instance = self
        self.root = root
        self.current_lang = 'en'

        self.graph = Tree()
        self.drawer: Optional[TreeDrawer] = None
        self.heuristic: Dict[str, float] = {}
        self.directed_edges: Set[Tuple[str, str]] = set()
        self.node_order: List[str] = []

        # ---- Set icon from logo.png ----
        self.icon_img = None
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, 'logo.png')
            self.icon_img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, self.icon_img)
        except tk.TclError:
            print("Could not load logo.png")

        self.build_ui()

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title(_("Graph Search Algorithms (with Metaheuristics) - Ghavami"))
        self.root.configure(bg="#2B2B2B")

        # ---- Top bar: language & about ----
        top_bar = tk.Frame(self.root, bg="#2B2B2B")
        top_bar.pack(fill=tk.X, padx=10, pady=(5,0))

        self.lang_btn = tk.Button(top_bar, text="FA | EN", command=self.toggle_language,
                                  bg="#4C566A", fg="white")
        self.lang_btn.pack(side=tk.RIGHT, padx=5)

        self.about_btn = tk.Button(top_bar, text=_("About"), command=self.show_about_window,
                                   bg="#4C566A", fg="white")
        self.about_btn.pack(side=tk.RIGHT, padx=5)

        # ---- Output area ----
        output_frame = tk.Frame(self.root, bg="#2B2B2B")
        output_frame.pack(fill=tk.X, padx=10, pady=(5, 0))

        tk.Label(output_frame, text=_("Result:"), bg="#2B2B2B", fg="white").pack(anchor="w")
        self.output_text = tk.Text(output_frame, height=4, bg="#3C3F41", fg="white",
                                   insertbackground="white", state=tk.DISABLED)
        self.output_text.pack(fill=tk.X)

        # ---- Input Panels ----
        input_frame = tk.Frame(self.root, bg="#2B2B2B")
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        edge_frame = tk.LabelFrame(input_frame, text=_("Edges (u v weight)"), bg="#2B2B2B", fg="white")
        edge_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,5))
        self.edge_input = scrolledtext.ScrolledText(edge_frame, width=35, height=6,
                                                    bg="#3C3F41", fg="white", insertbackground="white")
        self.edge_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        heur_frame = tk.LabelFrame(input_frame, text=_("Heuristics (node value) [optional]"), bg="#2B2B2B", fg="white")
        heur_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5,0))
        self.heur_input = scrolledtext.ScrolledText(heur_frame, width=20, height=6,
                                                    bg="#3C3F41", fg="white", insertbackground="white")
        self.heur_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # ---- Control Panel ----
        ctrl_frame = tk.Frame(self.root, bg="#2B2B2B")
        ctrl_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(ctrl_frame, text=_("Start:"), bg="#2B2B2B", fg="white").grid(row=0, column=0, sticky="e")
        self.start_entry = tk.Entry(ctrl_frame, width=8, bg="#3C3F41", fg="white", insertbackground="white")
        self.start_entry.grid(row=0, column=1, padx=5)

        tk.Label(ctrl_frame, text=_("Goal:"), bg="#2B2B2B", fg="white").grid(row=0, column=2, sticky="e")
        self.goal_entry = tk.Entry(ctrl_frame, width=8, bg="#3C3F41", fg="white", insertbackground="white")
        self.goal_entry.grid(row=0, column=3, padx=5)

        tk.Label(ctrl_frame, text=_("SAP 1:"), bg="#2B2B2B", fg="white").grid(row=1, column=0, sticky="e")
        self.sap1_entry = tk.Entry(ctrl_frame, width=8, bg="#3C3F41", fg="white", insertbackground="white")
        self.sap1_entry.grid(row=1, column=1, padx=5)

        tk.Label(ctrl_frame, text=_("SAP 2:"), bg="#2B2B2B", fg="white").grid(row=1, column=2, sticky="e")
        self.sap2_entry = tk.Entry(ctrl_frame, width=8, bg="#3C3F41", fg="white", insertbackground="white")
        self.sap2_entry.grid(row=1, column=3, padx=5)

        tk.Button(ctrl_frame, text=_("Load & Draw"), command=self.load_and_draw,
                  bg="#4C566A", fg="white", width=12).grid(row=0, column=4, rowspan=2, padx=10)
        tk.Button(ctrl_frame, text=_("Clear Heuristics"), command=self.clear_heuristics,
                  bg="#BF616A", fg="white", width=14).grid(row=0, column=5, rowspan=2, padx=10)

        # ---- Algorithm Buttons ----
        algo_frame = tk.Frame(self.root, bg="#2B2B2B")
        algo_frame.pack(fill=tk.X, padx=10, pady=5)

        algo_color = "#5E81AC"
        tk.Button(algo_frame, text="DFS", command=lambda: self.run_search("DFS"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="BFS", command=lambda: self.run_search("BFS"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="ID", command=lambda: self.run_search("ID"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="UCS", command=lambda: self.run_search("UCS"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="SAP", command=self.run_sap,
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="A*", command=lambda: self.run_search("A*"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="Hill", command=lambda: self.run_search("HILL"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="SA", command=lambda: self.run_search("SA"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="Beam", command=lambda: self.run_search("BEAM"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(algo_frame, text="GA", command=lambda: self.run_search("GA"),
                  bg=algo_color, fg="white", width=8).pack(side=tk.LEFT, padx=3)

        # ---- Stochastic Parameters ----
        stoch_frame = tk.Frame(self.root, bg="#2B2B2B")
        stoch_frame.pack(fill=tk.X, padx=10, pady=2)

        tk.Label(stoch_frame, text=_("Beam k:"), bg="#2B2B2B", fg="white").pack(side=tk.LEFT)
        self.beam_k_entry = tk.Entry(stoch_frame, width=5, bg="#3C3F41", fg="white", insertbackground="white")
        self.beam_k_entry.pack(side=tk.LEFT, padx=5)
        self.beam_k_entry.insert(0, "5")

        tk.Label(stoch_frame, text=_("GA Pop:"), bg="#2B2B2B", fg="white").pack(side=tk.LEFT, padx=(10,0))
        self.ga_pop_entry = tk.Entry(stoch_frame, width=5, bg="#3C3F41", fg="white", insertbackground="white")
        self.ga_pop_entry.pack(side=tk.LEFT, padx=5)
        self.ga_pop_entry.insert(0, "50")

        tk.Label(stoch_frame, text=_("GA Gen:"), bg="#2B2B2B", fg="white").pack(side=tk.LEFT, padx=(10,0))
        self.ga_gen_entry = tk.Entry(stoch_frame, width=5, bg="#3C3F41", fg="white", insertbackground="white")
        self.ga_gen_entry.pack(side=tk.LEFT, padx=5)
        self.ga_gen_entry.insert(0, "100")

        # ---- Footer credit ----
        footer_frame = tk.Frame(algo_frame, bg="#2B2B2B")
        footer_frame.pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(footer_frame, text=_("Made with "), bg="#2B2B2B", fg="white",
                 font=("Arial", 10, "italic")).pack(side=tk.LEFT)
        tk.Label(footer_frame, text="❤️", bg="#2B2B2B", fg="red",
                 font=("Arial", 10, "italic")).pack(side=tk.LEFT)
        tk.Label(footer_frame, text=_(" By Alireza Ghavami"), bg="#2B2B2B", fg="white",
                 font=("Arial", 10, "italic")).pack(side=tk.LEFT)

        # ---- Formula display ----
        self.formula_label = tk.Label(self.root, text="", bg="#2B2B2B", fg="#EBCB8B",
                                      font=("Consolas", 10), justify=tk.LEFT,
                                      anchor="w", wraplength=780)
        self.formula_label.pack(fill=tk.X, padx=10, pady=(0, 5))

        # ---- Canvas with Scrollbar ----
        canvas_frame = tk.Frame(self.root, bg="#1E1E1E")
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.canvas = tk.Canvas(canvas_frame, bg="#1E1E1E", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)

        # ---- Default data ----
        self.edge_input.insert(tk.END, "S A 3\nS B 2\nS C 1\nA D 6\nD F 1\nF G 1\nB E 4\nE G 8\nC G 20")
        self.heur_input.insert(tk.END, "S 10\nA 9\nB 7\nC 8\nD 6\nE 5\nF 2\nG 0")
        self.start_entry.insert(0, "S")
        self.goal_entry.insert(0, "G")
        self.sap1_entry.insert(0, "D")
        self.sap2_entry.insert(0, "E")

        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.root.state('zoomed')

    # ---------- Language Toggle ----------
    def toggle_language(self):
        new_lang = 'fa' if self.current_lang == 'en' else 'en'
        self.current_lang = new_lang
        set_language(new_lang)

    def rebuild_ui(self):
        # store current values before destroying
        edge_text = self.edge_input.get("1.0", tk.END).strip()
        heur_text = self.heur_input.get("1.0", tk.END).strip()
        start = self.start_entry.get().strip()
        goal = self.goal_entry.get().strip()
        sap1 = self.sap1_entry.get().strip()
        sap2 = self.sap2_entry.get().strip()
        beam_k = self.beam_k_entry.get().strip()
        ga_pop = self.ga_pop_entry.get().strip()
        ga_gen = self.ga_gen_entry.get().strip()

        self.build_ui()

        self.edge_input.insert("1.0", edge_text)
        self.heur_input.insert("1.0", heur_text)
        self.start_entry.insert(0, start)
        self.goal_entry.insert(0, goal)
        self.sap1_entry.insert(0, sap1)
        self.sap2_entry.insert(0, sap2)
        self.beam_k_entry.insert(0, beam_k)
        self.ga_pop_entry.insert(0, ga_pop)
        self.ga_gen_entry.insert(0, ga_gen)

    # ---------- About window ----------
    def show_about_window(self):
        about_win = tk.Toplevel(self.root)
        about_win.title(_("About This Application"))
        about_win.configure(bg="#2B2B2B")
        about_win.resizable(False, False)

        info = (
            _("Developer: Alireza Ghavami\n")
            + _("University: Shamsipour National Skills College\n")
            + _("Supervisor: Mr. Seyed Ruhollah Mirhoseini\n")
            + _("Course: Artificial Intelligence\n") + "\n"
            + _("This application solves graph path finding problems using\n")
            + _("multiple deterministic and stochastic algorithms.\n")
            + _("For more projects, visit the GitHub repository.")
        )

        lbl = tk.Label(about_win, text=info, justify=tk.LEFT,
                       bg="#2B2B2B", fg="#ffffff", font=("Segoe UI", 10), padx=20, pady=20)
        if self.current_lang == 'fa':
            lbl.config(justify=tk.RIGHT, anchor='e')
        lbl.pack()

        def open_github():
            webbrowser.open_new("https://github.com/alirezaghavami")

        gh_btn = tk.Button(about_win, text=_("Open GitHub Repository"), command=open_github,
                           bg="#4C566A", fg="white")
        gh_btn.pack(pady=(0, 10))

        license_label = tk.Label(about_win, text=_("License:"), bg="#2B2B2B", fg="#ffffff",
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

        close_btn = tk.Button(about_win, text=_("Close"), command=about_win.destroy,
                              bg="#BF616A", fg="white")
        close_btn.pack(pady=(0, 10))

    # ---------- Mousewheel ----------
    def _on_mousewheel(self, event: tk.Event) -> None:
        if not self.canvas.winfo_exists():
            return
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def on_canvas_resize(self, event: tk.Event) -> None:
        if self.drawer and self.canvas.winfo_exists():
            self.drawer.draw()

    def show_formula(self, algo: str) -> None:
        text = self.FORMULAS.get(algo, "")
        self.formula_label.config(text=_(text))

    # ---------- Edge/heuristic parsing ----------
    def parse_edges(self) -> bool:
        text = self.edge_input.get("1.0", tk.END).strip()
        if not text:
            return False
        self.graph = Tree()
        self.directed_edges = set()
        self.node_order = []
        lines = text.splitlines()
        pattern = re.compile(r"(\S+)\s+(\S+)\s+(\d+\.?\d*)")
        for line in lines:
            line = line.strip()
            if not line:
                continue
            line = line.replace('-', ' ')
            m = pattern.match(line)
            if m:
                u, v, w = m.groups()
                try:
                    weight = float(w) if '.' in w else int(w)
                except:
                    weight = 1.0
                self.graph.add_edge(u, v, weight)
                self.directed_edges.add((u, v))
                if u not in self.node_order:
                    self.node_order.append(u)
                if v not in self.node_order:
                    self.node_order.append(v)
        if self.graph.nodes:
            start = next(iter(self.graph.nodes))
            visited: Set[str] = set()
            stack = [start]
            while stack:
                node = stack.pop()
                if node not in visited:
                    visited.add(node)
                    for nb, _w in self.graph.get_neighbors(node):
                        if nb not in visited:
                            stack.append(nb)
            if len(visited) != len(self.graph.nodes):
                messagebox.showwarning(_("Warning"), _("Graph is not fully connected."))
                return False
        return True

    def parse_heuristics(self) -> None:
        self.heuristic = {}
        text = self.heur_input.get("1.0", tk.END).strip()
        if not text:
            return
        pattern = re.compile(r"(\S+)\s+([-+]?\d*\.?\d+)")
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            m = pattern.match(line)
            if m:
                node, val = m.groups()
                try:
                    self.heuristic[node] = float(val) if '.' in val else int(val)
                except:
                    pass

    def _redraw_current(self) -> None:
        if not self.graph.nodes:
            return
        root_node = self.graph.find_root()
        self.drawer = TreeDrawer(self.canvas, self.graph, root_node,
                                 directed_edges=self.directed_edges,
                                 heuristics=self.heuristic,
                                 node_order=self.node_order)
        self.drawer.draw()

    def load_and_draw(self) -> None:
        if not self.parse_edges():
            return
        self.parse_heuristics()
        if not self.graph.is_tree():
            messagebox.showwarning(_("Note"), _("The graph contains cycles (not a strict tree).\n"
                                                "Drawing may have overlapping edges, but algorithms will work."))
        self._redraw_current()
        if self.heuristic:
            self.set_output(_("Graph loaded. Heuristics: ") + str(self.heuristic))
        else:
            self.set_output(_("Graph loaded."))

    def clear_heuristics(self) -> None:
        self.heur_input.delete("1.0", tk.END)
        self.heuristic = {}
        if not self.graph.nodes:
            messagebox.showinfo(_("Info"), _("No graph loaded yet. Please load a graph first."))
            return
        self._redraw_current()
        self.set_output(_("Heuristics cleared."))

    def set_output(self, text: str) -> None:
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, text)
        self.output_text.config(state=tk.DISABLED)

    def run_search(self, algo: str) -> None:
        self.show_formula(algo)
        if not self.graph.nodes:
            messagebox.showinfo(_("Info"), _("Please load a graph first."))
            return
        start = self.start_entry.get().strip()
        goal = self.goal_entry.get().strip()
        if not start or not goal:
            messagebox.showinfo(_("Info"), _("Enter start and goal nodes."))
            return
        if start not in self.graph.nodes or goal not in self.graph.nodes:
            messagebox.showerror(_("Error"), _("Start or goal node not in graph."))
            return

        if algo == "DFS":
            path, _cost = dfs(self.graph, start, goal)
            result = _("DFS Path: {}").format(' -> '.join(map(str, path))) if path else _("No path found.")
        elif algo == "BFS":
            path, _cost = bfs(self.graph, start, goal)
            result = _("BFS Path: {}").format(' -> '.join(map(str, path))) if path else _("No path found.")
        elif algo == "ID":
            path, _cost = iddfs(self.graph, start, goal)
            result = _("ID Path: {}").format(' -> '.join(map(str, path))) if path else _("No path found (or depth limit reached).")
        elif algo == "UCS":
            path, cost = ucs(self.graph, start, goal)
            result = _("UCS Path: {}\nTotal cost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        elif algo == "A*":
            if not self.heuristic:
                messagebox.showinfo(_("Heuristic Missing"), _("No heuristic values provided. A* will behave like UCS (h=0)."))
            path, cost = a_star(self.graph, start, goal, self.heuristic)
            result = _("A* Path: {}\nTotal cost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        elif algo == "HILL":
            path, cost = hill_climbing_path(self.graph, start, goal)
            result = _("Hill Climbing Path: {}\nCost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        elif algo == "SA":
            path, cost = simulated_annealing_path(self.graph, start, goal)
            result = _("Simulated Annealing Path: {}\nCost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        elif algo == "BEAM":
            try:
                k = int(self.beam_k_entry.get().strip())
            except:
                k = 5
            path, cost = beam_search_path(self.graph, start, goal, k)
            result = _("Beam Search (k={}) Path: {}\nCost: {}").format(k, ' -> '.join(map(str, path)), cost) if path else _("No path found.")
        elif algo == "GA":
            try:
                pop_size = int(self.ga_pop_entry.get().strip())
            except:
                pop_size = 50
            try:
                generations = int(self.ga_gen_entry.get().strip())
            except:
                generations = 100
            path, cost = genetic_algorithm_path(self.graph, start, goal, pop_size, generations)
            result = _("Genetic Algorithm Path: {}\nCost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        else:
            result = _("Unknown algorithm.")
        self.set_output(result)

    def run_sap(self) -> None:
        self.show_formula("SAP")
        if not self.graph.nodes:
            messagebox.showinfo(_("Info"), _("Please load a graph first."))
            return
        node1 = self.sap1_entry.get().strip()
        node2 = self.sap2_entry.get().strip()
        if not node1 or not node2:
            messagebox.showinfo(_("Info"), _("Enter two nodes for SAP."))
            return
        if node1 not in self.graph.nodes or node2 not in self.graph.nodes:
            messagebox.showerror(_("Error"), _("One or both nodes not in graph."))
            return
        path, cost = sap(self.graph, node1, node2)
        result = _("SAP Path: {}\nTotal cost: {}").format(' -> '.join(map(str, path)), cost) if path else _("No path found.")
        self.set_output(result)

# ------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = TreeSearchApp(root)
    root.mainloop()