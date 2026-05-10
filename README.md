# 🧠 AI & Algorithms Toolkit

[**فارسی (Persian)**](./README_fa.md)

> **🚧 Work in Progress** – This repository is being actively developed.
> More projects and documentation will be added soon.

A collection of four interactive Python/Tkinter applications covering
graph search, robot localization, N‑Queens, and 8‑Puzzle.  
All applications are fully bilingual (English & Persian) and use **only
the Python standard library** — zero external dependencies.

## 📦 Applications

| \#  | Application                          | Description                                                                                                             |
|-----|--------------------------------------|-------------------------------------------------------------------------------------------------------------------------|
| 1   | **Graph Search Algorithms**          | Visualises tree/graph traversal using DFS, BFS, ID, UCS, A\*, plus stochastic methods (Hill Climbing, SA, Beam, GA).    |
| 2   | **Robot Localization + Pathfinding** | Simulates a robot that localises itself using predict‑update cycles and navigates with multiple pathfinding algorithms. |
| 3   | **N-Queens Solver**                  | Solves the N‑Queens problem with deterministic and stochastic algorithms; displays all/unique solutions, supports N≥4.  |
| 4   | **8-Puzzle Game**                    | Playable 8‑puzzle with A\* solver using Manhattan heuristic; supports custom boards.                                    |

## 🔗 Download Each Project

| Application        | GitHub Link                                                                             |
|--------------------|-----------------------------------------------------------------------------------------|
| Graph Search       | [graph-search](https://github.com/alireza-ghavami/ai-course-projects/tree/main/search-algorithms-solver)             |
| Robot Localization | [robot-localization](https://github.com/alireza-ghavami/ai-course-projects/tree/main/robot-localization-simulator)   |
| N-Queens           | [nqueens](https://github.com/alireza-ghavami/ai-course-projects/tree/main/n-queens-visualizer)                       |
| 8-Puzzle           | [8puzzle](https://github.com/alireza-ghavami/ai-course-projects/tree/main/eight-puzzle-solver)                       |

## 🚀 How to Run

1.  **Clone the repository** (or download the ZIP):

        git clone https://github.com/alireza-ghavami/ai-course-projects.git
        cd ai-course-projects

2.  **Navigate to the desired application folder**:

        cd search-algorithms-solver     # or robot-localization-simulator / n-queens-visualizer / eight-puzzle-solver

3.  **Run with Python** (3.7+ required):

        python "Search Algorithms Solver.py"

    No additional packages are needed — everything is in the standard
    library.

## 🔨 Building Standalone Executables (PyInstaller)

You can create a single executable (`.exe` on Windows, binary on
Linux/macOS) using PyInstaller:

    pip install pyinstaller
    pyinstaller --onedir --windowed --noupx --icon="logo.png" --add-data "locale;locale" --add-data "logo.png;." "Search Algorithms Solver.py"

- On **Linux/macOS** replace `;` with `:` in `--add-data`.
- If a `.spec` file is provided, use `pyinstaller app.spec`.
- The output will be inside the `dist/` folder.

## 🌐 Language Switching

Click the `FA | EN` button on the top bar to switch between English and
Persian.  
Translation files (`.po`/`.mo`) reside in the `locale/` folder. To
compile updated `.po` files, use:

    msgfmt locale/fa/LC_MESSAGES/NameOfTheApp.po -o locale/fa/LC_MESSAGES/NameOfTheApp.mo

## 📄 License

MIT License — see the `LICENSE` file or the **About** window inside each
application.

------------------------------------------------------------------------

**Made with ❤️ by Alireza Ghavami**