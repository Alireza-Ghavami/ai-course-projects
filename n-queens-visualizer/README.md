<img src="logo.png" width="150" alt="N-Queens Logo" />

# ♛ N‑Queens Solver with Multiple Algorithms

[**فارسی (Persian)**](./README_fa.md)

An interactive N‑Queens solver supporting **10 algorithms** (DFS,
Backtracking, BFS, IDDFS, UCS, A\*, Hill Climbing, Simulated Annealing,
Local Beam Search, Genetic Algorithm).  
View all solutions, unique solutions, or a single result. Animated
board, dark mode, and fully bilingual (English & Persian) — **zero
external dependencies**.

## 📥 Download Executable (Windows)

Ready‑to‑run `.exe` from the latest release:  
[🔽 Download
N Queens Visualizer.exe](https://github.com/alireza-ghavami/ai-course-projects/tree/main/n-queens-visualizer/releases/latest/download/N%20Queens%20Visualizer.exe)

## ✨ Features

- Solve N‑Queens for any **N ≥ 4** (up to 14‑15 for practical use)
- **10 algorithms** – deterministic and stochastic
- Find a single solution or **all solutions**
- Filter to **unique solutions** (symmetry‑reduced)
- Animated chessboard with **distinct queen colours** option
- Performance metrics (time, error rate for stochastic methods)
- Algorithm explanation panel
- Dark mode GUI, bilingual (English / Persian)
- Zoomable board, auto‑play slideshow

## 🚀 How to Run from Source

1.  **Clone the repository**:

        git clone https://github.com/alireza-ghavami/ai-course-projects/tree/main/n-queens-visualizer.git
        cd n-queens-visualizer

2.  **Run the script** (Python 3.7+ required):

        python "N Queens Visualizer.py"

No extra packages required — everything is in the Python standard
library.

## 🔨 Build Your Own Executable (PyInstaller)

    pip install pyinstaller
    pyinstaller --onedir --windowed --noupx --icon="logo.png" --add-data "locale;locale" --add-data "logo.png;." "N Queens Visualizer.py"

- On **Linux/macOS** replace `;` with `:` in `--add-data`.
- The output will be inside the `dist/` folder.

## 🌐 Language Switching

Press the `FA | EN` button in the top bar to toggle between English and
Persian.

## 📄 License

MIT License — see the `LICENSE` file or the **About** window inside the
application.

------------------------------------------------------------------------

**Made with ❤️ by Alireza Ghavami**