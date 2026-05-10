# Made by Alireza Ghavami
import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import heapq
import os
import gettext
from typing import Optional, List, Literal

# ------------------------------
#  Internationalization
# ------------------------------
def setup_i18n(lang='en'):
    try:
        localedir = os.path.join(os.path.dirname(__file__), 'locale')
        t = gettext.translation('8puzzle', localedir=localedir, languages=[lang], fallback=True)
        t.install()
        return t.gettext
    except Exception:
        return gettext.gettext

_ = setup_i18n()

def set_language(lang):
    global _
    _ = setup_i18n(lang)
    if hasattr(EightPuzzleApp, 'instance') and EightPuzzleApp.instance:
        EightPuzzleApp.instance.rebuild_ui()

# ------------------------------
#  Puzzle logic (state, moves)
# ------------------------------
class PuzzleState:
    def __init__(self, board: List[int], parent: Optional['PuzzleState'] = None,
                 move: str = "", cost: int = 0) -> None:
        self.board: List[int] = list(board)
        self.parent: Optional['PuzzleState'] = parent
        self.move: str = move
        self.cost: int = cost

    def __lt__(self, other: 'PuzzleState') -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PuzzleState):
            return NotImplemented
        return self.board == other.board

    def __hash__(self) -> int:
        return hash(tuple(self.board))

    def get_blank(self) -> int:
        return self.board.index(0)

    def get_neighbors(self) -> List[tuple[List[int], str]]:
        blank = self.get_blank()
        row, col = blank // 3, blank % 3
        moves: List[tuple[List[int], str]] = []
        if row > 0:
            new_board = self.board[:]
            new_board[blank], new_board[blank - 3] = new_board[blank - 3], new_board[blank]
            moves.append((new_board, "Up"))
        if row < 2:
            new_board = self.board[:]
            new_board[blank], new_board[blank + 3] = new_board[blank + 3], new_board[blank]
            moves.append((new_board, "Down"))
        if col > 0:
            new_board = self.board[:]
            new_board[blank], new_board[blank - 1] = new_board[blank - 1], new_board[blank]
            moves.append((new_board, "Left"))
        if col < 2:
            new_board = self.board[:]
            new_board[blank], new_board[blank + 1] = new_board[blank + 1], new_board[blank]
            moves.append((new_board, "Right"))
        return moves


# ------------------------------
#  Solvability check
# ------------------------------
def is_solvable(board: List[int]) -> bool:
    inv_count = 0
    arr = [x for x in board if x != 0]
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            if arr[i] > arr[j]:
                inv_count += 1
    return inv_count % 2 == 0


# ------------------------------
#  Heuristic & A* Solver
# ------------------------------
GOAL: List[int] = [1, 2, 3, 4, 5, 6, 7, 8, 0]

def manhattan(board: List[int]) -> int:
    dist = 0
    for idx, val in enumerate(board):
        if val != 0:
            goal_idx: int = GOAL.index(val)
            r1, c1 = idx // 3, idx % 3
            r2, c2 = goal_idx // 3, goal_idx % 3
            dist += abs(r1 - r2) + abs(c1 - c2)
    return dist

def solve_astar(start_board: List[int]) -> List[str]:
    start_state = PuzzleState(start_board, cost=0)
    frontier: List[tuple[int, PuzzleState]] = []
    heapq.heappush(frontier, (manhattan(start_board), start_state))
    explored: set[tuple[int, ...]] = set()
    g_score: dict[tuple[int, ...], int] = {tuple(start_board): 0}

    while frontier:
        _, current = heapq.heappop(frontier)
        if current.board == GOAL:
            moves: List[str] = []
            state: Optional[PuzzleState] = current
            while state and state.parent:
                moves.append(state.move)
                state = state.parent
            moves.reverse()
            return moves

        explored.add(tuple(current.board))
        for neighbor_board, move in current.get_neighbors():
            if tuple(neighbor_board) in explored:
                continue
            tentative_g: int = current.cost + 1
            if tuple(neighbor_board) not in g_score or tentative_g < g_score[tuple(neighbor_board)]:
                g_score[tuple(neighbor_board)] = tentative_g
                neighbor_state = PuzzleState(neighbor_board, current, move, tentative_g)
                f = tentative_g + manhattan(neighbor_board)
                heapq.heappush(frontier, (f, neighbor_state))
    return []


# ------------------------------
#  GUI Application
# ------------------------------
class EightPuzzleApp:
    instance = None

    def __init__(self, root: tk.Tk) -> None:
        EightPuzzleApp.instance = self
        self.root: tk.Tk = root
        self.current_lang = 'en'
        self.root.title(_("8-Puzzle Solver & Game - Ghavami"))
        self.root.configure(bg='#1e1e1e')
        self.root.resizable(False, False)

        # ---------- Load application icon ----------
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, 'logo.png')
            icon_img = tk.PhotoImage(file=logo_path)
            self.root.iconphoto(True, icon_img)
        except tk.TclError:
            pass

        self.initial_board: Optional[List[int]] = None
        self.current_board: List[int] = list(GOAL)
        self.user_move_count: int = 0
        self.ai_move_count: int = 0
        self.solving: bool = False

        self.buttons: List[tk.Button] = []
        self.move_label_user: Optional[tk.Label] = None
        self.move_label_ai: Optional[tk.Label] = None
        self.status_label: Optional[tk.Label] = None
        self.action_btn: Optional[tk.Button] = None

        self.pre_ai_board: Optional[List[int]] = None
        self.pre_ai_user_moves: int = 0
        self.pre_ai_ai_moves: int = 0

        self.build_ui()
        self.new_random_puzzle()

    def _rtl_text(self, text: str) -> str:
        """Add Unicode RTL markers for Persian (use only where safe)."""
        if self.current_lang == 'fa':
            return '\u202B' + text + '\u202C'
        return text

    def _pack_side(self, default_side: Literal['left', 'right'] = 'left') -> Literal['left', 'right']:
        """Return pack side based on language (RTL mirror)."""
        return 'right' if self.current_lang == 'fa' else default_side

    def rebuild_ui(self) -> None:
        """Reconstruct the entire UI (called after language change)."""
        if self.solving:
            self.stop_ai()
        for widget in self.root.winfo_children():
            widget.destroy()
        self.buttons.clear()
        self.move_label_user = None
        self.move_label_ai = None
        self.status_label = None
        self.action_btn = None
        self.build_ui()
        self.update_ui()
        if self.solving:
            self.set_action_button_to_stop()
        else:
            self.set_action_button_to_solve()

    def build_ui(self) -> None:
        # ---------- Top bar: language toggle & About ----------
        top_bar = tk.Frame(self.root, bg='#1e1e1e')
        top_bar.pack(fill=tk.X, padx=10, pady=(10, 0))

        btn_side = 'left' if self.current_lang == 'fa' else 'right'

        lang_btn = tk.Button(top_bar, text="FA | EN", command=self.toggle_language,
                             font='Arial 10 bold', bg='#3c3c3c', fg='white',
                             activebackground='#505050', activeforeground='white',
                             relief=tk.FLAT, bd=1, padx=10, pady=4)
        lang_btn.pack(side=btn_side, padx=5)

        about_btn = tk.Button(top_bar, text=_("About"), command=self.show_about_window,
                              font='Arial 10 bold', bg='#3c3c3c', fg='white',
                              activebackground='#505050', activeforeground='white',
                              relief=tk.FLAT, bd=1, padx=10, pady=4)
        about_btn.pack(side=btn_side, padx=5)

        # ---------- Main frame ----------
        main_frame = tk.Frame(self.root, bg='#1e1e1e')
        main_frame.pack(padx=20, pady=10)

        # Puzzle grid
        grid_frame = tk.Frame(main_frame, bg='#1e1e1e')
        grid_frame.pack()
        for i in range(9):
            btn = tk.Button(grid_frame, text='', font='Arial 24 bold',
                            width=4, height=2,
                            bg='#2d2d2d', fg='#ffffff',
                            activebackground='#3e3e3e', activeforeground='#ffffff',
                            relief=tk.RAISED, bd=2,
                            command=lambda idx=i: self.tile_click(idx))
            btn.grid(row=i//3, column=i%3, padx=3, pady=3)
            self.buttons.append(btn)

        # Info bar
        info_frame = tk.Frame(main_frame, bg='#1e1e1e')
        info_frame.pack(pady=(15, 5))

        anchor = 'e' if self.current_lang == 'fa' else 'w'

        self.move_label_user = tk.Label(info_frame,
                                        text=_("Your moves: {}").format(0),
                                        font='Arial 12', bg='#1e1e1e', fg='#aaaaaa',
                                        anchor=anchor)
        self.move_label_ai = tk.Label(info_frame,
                                      text=_("AI moves: {}").format(0),
                                      font='Arial 12', bg='#1e1e1e', fg='#aaaaaa',
                                      anchor=anchor)

        pack_side = self._pack_side('left')
        if self.current_lang == 'fa':
            self.move_label_ai.pack(side=pack_side, padx=10)
            self.move_label_user.pack(side=pack_side, padx=10)
        else:
            self.move_label_user.pack(side=pack_side, padx=10)
            self.move_label_ai.pack(side=pack_side, padx=10)

        # Control buttons row
        btn_frame = tk.Frame(main_frame, bg='#1e1e1e')
        btn_frame.pack(pady=10)

        pack_side = self._pack_side('left')

        tk.Button(btn_frame, text=_("New Random"), command=self.new_random_puzzle,
                  font='Arial 11 bold', bg='#3c3c3c', fg='white',
                  activebackground='#505050', activeforeground='white',
                  relief=tk.FLAT, bd=1, padx=15, pady=6
                  ).pack(side=pack_side, padx=5)

        tk.Button(btn_frame, text=_("Custom..."), command=self.custom_puzzle,
                  font='Arial 11 bold', bg='#3c3c3c', fg='white',
                  activebackground='#505050', activeforeground='white',
                  relief=tk.FLAT, bd=1, padx=15, pady=6
                  ).pack(side=pack_side, padx=5)

        tk.Button(btn_frame, text=_("Reset"), command=self.reset_puzzle,
                  font='Arial 11 bold', bg='#3c3c3c', fg='white',
                  activebackground='#505050', activeforeground='white',
                  relief=tk.FLAT, bd=1, padx=15, pady=6
                  ).pack(side=pack_side, padx=5)

        # Solve / Stop button
        self.action_btn = tk.Button(btn_frame, text=_("Solve (AI)"), command=self.solve_with_ai,
                                    font='Arial 11 bold', bg='#3c3c3c', fg='white',
                                    activebackground='#505050', activeforeground='white',
                                    relief=tk.FLAT, bd=1, padx=15, pady=6,
                                    width=12)
        self.action_btn.pack(side=pack_side, padx=5)

        # Status label
        status_anchor = 'e' if self.current_lang == 'fa' else 'center'
        self.status_label = tk.Label(main_frame, text="", font='Arial 10',
                                     bg='#1e1e1e', fg='#bbbbbb',
                                     anchor=status_anchor)
        self.status_label.pack(pady=(5, 0))

        # ---------- Credit line ----------
        credit_frame = tk.Frame(main_frame, bg='#1e1e1e')
        credit_frame.pack(pady=(15, 0))

        if self.current_lang == 'fa':
            tk.Label(credit_frame, text=self._rtl_text(_(" by Alireza Ghavami")),
                     font='Arial 9 italic', bg='#1e1e1e', fg='#888888').pack(side='left')
            tk.Label(credit_frame, text="❤️", font='Arial 9 italic',
                     bg='#1e1e1e', fg='#ff3333').pack(side='left')
            tk.Label(credit_frame, text=self._rtl_text(_("Made with ")),
                     font='Arial 9 italic', bg='#1e1e1e', fg='#888888').pack(side='left')
        else:
            tk.Label(credit_frame, text=_("Made with "),
                     font='Arial 9 italic', bg='#1e1e1e', fg='#888888').pack(side='left')
            tk.Label(credit_frame, text="❤️", font='Arial 9 italic',
                     bg='#1e1e1e', fg='#ff3333').pack(side='left')
            tk.Label(credit_frame, text=_(" by Alireza Ghavami"),
                     font='Arial 9 italic', bg='#1e1e1e', fg='#888888').pack(side='left')

    def set_action_button_to_solve(self) -> None:
        if self.action_btn:
            self.action_btn.config(text=_("Solve (AI)"), command=self.solve_with_ai,
                                   bg='#3c3c3c', activebackground='#505050')

    def set_action_button_to_stop(self) -> None:
        if self.action_btn:
            self.action_btn.config(text=_("⏹ Stop AI"), command=self.stop_ai,
                                   bg='#8b0000', activebackground='#a00000')

    def update_ui(self) -> None:
        """Refresh the board appearance and the move counters."""
        for i, val in enumerate(self.current_board):
            if val == 0:
                self.buttons[i].config(text='', bg='#1a1a1a', state=tk.NORMAL)
            else:
                self.buttons[i].config(text=str(val), bg='#2d2d2d', state=tk.NORMAL)
        if self.move_label_user:
            self.move_label_user.config(
                text=_("Your moves: {}").format(self.user_move_count)
            )
        if self.move_label_ai:
            self.move_label_ai.config(
                text=_("AI moves: {}").format(self.ai_move_count)
            )

    def tile_click(self, idx: int) -> None:
        """Handle a user click on a tile (only allowed when AI is not running)."""
        if self.solving:
            return
        blank = self.current_board.index(0)
        r1, c1 = idx // 3, idx % 3
        r2, c2 = blank // 3, blank % 3
        if (abs(r1 - r2) + abs(c1 - c2)) == 1:
            self.current_board[idx], self.current_board[blank] = self.current_board[blank], self.current_board[idx]
            self.user_move_count += 1
            self.update_ui()
            if self.current_board == GOAL:
                total = self.user_move_count + self.ai_move_count
                messagebox.showinfo(
                    _("Congratulations!"),
                    _("You solved the puzzle!\nTotal moves: {}\n(You: {}, AI: {})").format(
                        total, self.user_move_count, self.ai_move_count)
                )
                if self.status_label:
                    self.status_label.config(text=_("Solved! 🎉"))

    def new_random_puzzle(self) -> None:
        """Generate a new random (solvable) puzzle and reset all counters."""
        if self.solving:
            self.stop_ai()
        while True:
            board = random.sample(range(9), 9)
            if is_solvable(board):
                break
        self.initial_board = list(board)
        self.current_board = list(board)
        self.user_move_count = 0
        self.ai_move_count = 0
        self.update_ui()
        if self.status_label:
            self.status_label.config(text=_("New random puzzle. Good luck!"))

    def custom_puzzle(self) -> None:
        """Let the user input a custom board configuration."""
        if self.solving:
            self.stop_ai()
        s = simpledialog.askstring(_("Custom Puzzle"),
                                   _("Enter 9 digits (0 = blank) e.g., 123456780:\n(Use 0-8, each exactly once)"),
                                   parent=self.root)
        if s is None:
            return
        s = s.strip().replace(' ', '')
        if len(s) != 9 or not s.isdigit():
            messagebox.showerror(_("Invalid Input"), _("Please enter exactly 9 digits (0-8)."))
            return
        board = [int(ch) for ch in s]
        if sorted(board) != list(range(9)):
            messagebox.showerror(_("Invalid Puzzle"), _("Each digit 0-8 must appear exactly once."))
            return
        if not is_solvable(board):
            messagebox.showwarning(_("Unsolvable"),
                                   _("This puzzle configuration is not solvable.\nTry a different one."))
            return
        self.initial_board = list(board)
        self.current_board = list(board)
        self.user_move_count = 0
        self.ai_move_count = 0
        self.update_ui()
        if self.status_label:
            self.status_label.config(text=_("Custom puzzle loaded."))

    def reset_puzzle(self) -> None:
        """Reset to the initial board and clear both move counters."""
        if self.solving:
            self.stop_ai()
        if self.initial_board:
            self.current_board = list(self.initial_board)
            self.user_move_count = 0
            self.ai_move_count = 0
            self.update_ui()
            if self.status_label:
                self.status_label.config(text=_("Puzzle reset."))

    def solve_with_ai(self) -> None:
        """Start the AI solver (A*), remember user moves, and animate the solution."""
        if self.solving:
            return
        if not is_solvable(self.current_board):
            messagebox.showwarning(_("Unsolvable"), _("Current puzzle is unsolvable!"))
            return

        self.pre_ai_board = list(self.current_board)
        self.pre_ai_user_moves = self.user_move_count
        self.pre_ai_ai_moves = self.ai_move_count

        if self.status_label:
            self.status_label.config(text=_("Solving with A* ..."))
        self.root.update()
        solution_moves: List[str] = solve_astar(self.current_board)
        if not solution_moves:
            messagebox.showinfo(_("Already Solved"), _("Puzzle is already in goal state."))
            if self.status_label:
                self.status_label.config(text=_("Already solved."))
            return

        self.solving = True
        for btn in self.buttons:
            btn.config(state=tk.DISABLED)
        self.set_action_button_to_stop()
        if self.status_label:
            self.status_label.config(text=_("Solution found! ({} moves) Animating...").format(len(solution_moves)))

        self.animate_solution(solution_moves, 0)

    def stop_ai(self) -> None:
        """Stop the AI animation and restore the board and move counts to before solving."""
        if not self.solving:
            return
        self.solving = False

        if self.pre_ai_board is not None:
            self.current_board = list(self.pre_ai_board)
            self.user_move_count = self.pre_ai_user_moves
            self.ai_move_count = self.pre_ai_ai_moves
            self.update_ui()
            if self.status_label:
                self.status_label.config(text=_("AI stopped. Puzzle restored."))

        for btn in self.buttons:
            btn.config(state=tk.NORMAL)
        self.set_action_button_to_solve()

    def animate_solution(self, moves: List[str], step: int) -> None:
        """Perform one AI move at a time, stop immediately if self.solving becomes False."""
        if not self.solving:
            return

        if step >= len(moves):
            self.solving = False
            for btn in self.buttons:
                btn.config(state=tk.NORMAL)
            if self.current_board == GOAL and self.status_label:
                self.status_label.config(text=_("AI solved it! ✓"))
            self.set_action_button_to_solve()
            self.update_ui()
            return

        move = moves[step]
        blank = self.current_board.index(0)
        if move == "Up":
            swap_idx = blank - 3
        elif move == "Down":
            swap_idx = blank + 3
        elif move == "Left":
            swap_idx = blank - 1
        elif move == "Right":
            swap_idx = blank + 1
        else:
            swap_idx = blank

        self.current_board[blank], self.current_board[swap_idx] = self.current_board[swap_idx], self.current_board[blank]
        self.ai_move_count += 1
        self.update_ui()
        self.root.after(400, lambda: self.animate_solution(moves, step + 1))

    def toggle_language(self) -> None:
        """Switch between English and Persian, then rebuild UI."""
        new_lang = 'fa' if self.current_lang == 'en' else 'en'
        self.current_lang = new_lang
        set_language(new_lang)

    def show_about_window(self) -> None:
        """Display the About window"""
        about_win = tk.Toplevel(self.root)
        about_win.title(_("About This Application"))
        about_win.configure(bg="#2b2b2b")
        about_win.resizable(False, False)

        justify = tk.RIGHT if self.current_lang == 'fa' else tk.LEFT
        anchor = 'e' if self.current_lang == 'fa' else 'w'

        info = (
            _("Developer: Alireza Ghavami\n")
            + _("University: Shamsipour National Skills College\n")
            + _("Supervisor: Mr. Seyed Ruhollah Mirhoseini\n")
            + _("Course: Artificial Intelligence\n") + "\n"
            + _("This application solves the 8-Puzzle game\n")
            + _("using the A* algorithm with Manhattan heuristic.\n")
            + _("For more projects, visit the GitHub repository.")
        )

        lbl = tk.Label(about_win, text=info, justify=justify, anchor=anchor,
                       bg="#2b2b2b", fg="#ffffff", font=("Segoe UI", 10), padx=20, pady=20)
        lbl.pack()

        def open_github():
            import webbrowser
            webbrowser.open_new("https://github.com/alirezaghavami")

        gh_btn = tk.Button(about_win, text=_("Open GitHub Repository"), command=open_github,
                           font='Arial 10', bg='#3c3c3c', fg='white',
                           activebackground='#505050', activeforeground='white',
                           relief=tk.FLAT, bd=1, padx=10, pady=4)
        gh_btn.pack(pady=(0, 10))

        license_label = tk.Label(about_win, text=_("License:"), bg="#2b2b2b", fg="#ffffff",
                                 font=("Segoe UI", 10, "bold"),
                                 anchor=anchor)
        license_label.pack(pady=(10, 0), anchor=anchor)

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
                              font='Arial 10', bg='#3c3c3c', fg='white',
                              activebackground='#505050', activeforeground='white',
                              relief=tk.FLAT, bd=1, padx=10, pady=4)
        close_btn.pack(pady=(0, 10))


# ------------------------------
#  Run the application
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = EightPuzzleApp(root)
    root.mainloop()