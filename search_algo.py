import sys
import math
import time
import numpy as np
import pandas as pd

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTextEdit, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox,
    QFileDialog, QFrame, QHeaderView, QSplitter,
    QCheckBox, QScrollArea, QStatusBar, QGroupBox,
    QGridLayout, QProgressBar, QToolTip
)
from PyQt5.QtGui import QColor, QFont, QPalette, QIcon, QLinearGradient, QPainter
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


# =========================================================
# SEARCHING ALGORITHMS
# =========================================================

def linear_search(arr, key):
    for i, v in enumerate(arr):
        if v == key:
            return i
    return -1


def binary_search_sorted(arr, key):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == key:
            return mid
        elif arr[mid] < key:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def jump_search_sorted(arr, key):
    n = len(arr)
    if n == 0:
        return -1
    step = int(math.sqrt(n))
    prev = 0
    while prev < n and arr[min(step, n) - 1] < key:
        prev = step
        step += int(math.sqrt(n))
        if prev >= n:
            return -1
    for i in range(prev, min(step, n)):
        if arr[i] == key:
            return i
    return -1


def interpolation_search_sorted(arr, key):
    lo, hi = 0, len(arr) - 1
    while lo <= hi and arr[lo] != arr[hi] and key >= arr[lo] and key <= arr[hi]:
        if lo == hi:
            return lo if arr[lo] == key else -1
        pos = lo + int(((key - arr[lo]) * (hi - lo)) / (arr[hi] - arr[lo]))
        if pos < 0 or pos >= len(arr):
            break
        if arr[pos] == key:
            return pos
        elif arr[pos] < key:
            lo = pos + 1
        else:
            hi = pos - 1
    return lo if lo < len(arr) and arr[lo] == key else -1


def exponential_search_sorted(arr, key):
    n = len(arr)
    if n == 0:
        return -1
    if arr[0] == key:
        return 0
    i = 1
    while i < n and arr[i] <= key:
        i *= 2
    lo = i // 2
    hi = min(i, n - 1)
    idx = binary_search_sorted(arr[lo:hi + 1], key)
    return idx + lo if idx != -1 else -1


def ternary_search_sorted(arr, key):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        third = (hi - lo) // 3
        mid1, mid2 = lo + third, hi - third
        if arr[mid1] == key:
            return mid1
        if arr[mid2] == key:
            return mid2
        if key < arr[mid1]:
            hi = mid1 - 1
        elif key > arr[mid2]:
            lo = mid2 + 1
        else:
            lo = mid1 + 1
            hi = mid2 - 1
    return -1


def fibonacci_search_sorted(arr, key):
    n = len(arr)
    fibMMm2, fibMMm1 = 0, 1
    fibM = fibMMm2 + fibMMm1
    while fibM < n:
        fibMMm2 = fibMMm1
        fibMMm1 = fibM
        fibM = fibMMm2 + fibMMm1
    offset = -1
    while fibM > 1:
        i = min(offset + fibMMm2, n - 1)
        if arr[i] < key:
            fibM = fibMMm1
            fibMMm1 = fibMMm2
            fibMMm2 = fibM - fibMMm1
            offset = i
        elif arr[i] > key:
            fibM = fibMMm2
            fibMMm1 = fibMMm1 - fibMMm2
            fibMMm2 = fibM - fibMMm1
        else:
            return i
    if fibMMm1 and offset + 1 < n and arr[offset + 1] == key:
        return offset + 1
    return -1


def hash_search(hash_table, key):
    return hash_table.get(key, -1)


# =========================================================
# ALGORITHM METADATA
# =========================================================

ALGORITHMS = [
    {
        "name": "Linear Search",
        "func": linear_search,
        "needs_sorted": False,
        "complexity": "O(n)",
        "description": "Iterates through each element sequentially. Simple but slow for large datasets.",
        "best": "O(1)", "average": "O(n)", "worst": "O(n)"
    },
    {
        "name": "Binary Search",
        "func": binary_search_sorted,
        "needs_sorted": True,
        "complexity": "O(log n)",
        "description": "Divides sorted array in half each step. Very efficient for sorted data.",
        "best": "O(1)", "average": "O(log n)", "worst": "O(log n)"
    },
    {
        "name": "Jump Search",
        "func": jump_search_sorted,
        "needs_sorted": True,
        "complexity": "O(√n)",
        "description": "Jumps ahead by fixed steps, then performs linear search in block.",
        "best": "O(1)", "average": "O(√n)", "worst": "O(√n)"
    },
    {
        "name": "Interpolation Search",
        "func": interpolation_search_sorted,
        "needs_sorted": True,
        "complexity": "O(log log n)",
        "description": "Estimates position based on value distribution. Great for uniformly distributed data.",
        "best": "O(1)", "average": "O(log log n)", "worst": "O(n)"
    },
    {
        "name": "Exponential Search",
        "func": exponential_search_sorted,
        "needs_sorted": True,
        "complexity": "O(log n)",
        "description": "Finds range with exponential jumps, then binary searches within it.",
        "best": "O(1)", "average": "O(log n)", "worst": "O(log n)"
    },
    {
        "name": "Ternary Search",
        "func": ternary_search_sorted,
        "needs_sorted": True,
        "complexity": "O(log₃ n)",
        "description": "Divides array into three parts. Similar to binary but with three-way splits.",
        "best": "O(1)", "average": "O(log₃ n)", "worst": "O(log₃ n)"
    },
    {
        "name": "Fibonacci Search",
        "func": fibonacci_search_sorted,
        "needs_sorted": True,
        "complexity": "O(log n)",
        "description": "Uses Fibonacci numbers to divide array. Efficient for sorted data.",
        "best": "O(1)", "average": "O(log n)", "worst": "O(log n)"
    },
    {
        "name": "Hash Search",
        "func": hash_search,
        "needs_sorted": False,
        "complexity": "O(1)",
        "description": "Direct lookup via hash table. Fastest but requires extra memory.",
        "best": "O(1)", "average": "O(1)", "worst": "O(n)"
    }
]


# =========================================================
# COLOR PALETTE
# =========================================================

COLORS = {
    "bg_dark": "#0a0e1a",
    "bg_card": "#111827",
    "bg_input": "#1e293b",
    "bg_hover": "#1e3a5f",
    "border": "#1e3a5f",
    "border_focus": "#3b82f6",
    "accent": "#3b82f6",
    "accent_hover": "#2563eb",
    "accent_green": "#10b981",
    "accent_green_hover": "#059669",
    "accent_red": "#ef4444",
    "accent_purple": "#8b5cf6",
    "accent_cyan": "#06b6d4",
    "accent_amber": "#f59e0b",
    "text": "#f1f5f9",
    "text_dim": "#94a3b8",
    "text_muted": "#64748b",
    "table_header": "#1e293b",
    "table_row_even": "#111827",
    "table_row_odd": "#0f172a",
    "table_selected": "#1e3a5f",
    "fastest_row": "#064e3b",
}


# =========================================================
# MAIN GUI
# =========================================================

class SearchComparatorGUI(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Search Algorithm Comparator")
        self.setMinimumSize(880, 580)
        self.resize(880, 580)
        self.last_results = []
        self.setup_ui()
        self.apply_styles()
        self.statusBar.showMessage("Ready  |  Enter numbers and a search key to begin")

    # =====================================================
    # UI SETUP
    # =====================================================

    def setup_ui(self):
        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 0)
        root.setSpacing(10)

        # TITLE
        title_frame = QFrame()
        title_frame.setObjectName("titleFrame")
        title_layout = QHBoxLayout(title_frame)
        title_layout.setContentsMargins(16, 8, 16, 8)

        title = QLabel("SEARCH ALGORITHM COMPARATOR")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(title)
        root.addWidget(title_frame)

        # MAIN SPLITTER
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(3)

        # ---- LEFT PANEL (Input) ----
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 6, 0)
        left_layout.setSpacing(8)

        # Input Group
        input_group = QGroupBox("  INPUT DATA  ")
        input_group.setObjectName("group")
        ig_layout = QVBoxLayout(input_group)
        ig_layout.setSpacing(8)

        ig_layout.addWidget(QLabel("Numbers (space or comma separated):"))
        self.text_numbers = QTextEdit()
        self.text_numbers.setPlaceholderText("Example:\n42 17 93 8 56 101 7 33 88 25")
        self.text_numbers.setMinimumHeight(80)
        ig_layout.addWidget(self.text_numbers)

        btn_row = QHBoxLayout()
        self.random_btn = QPushButton("  Random 100K")
        self.random_btn.setIcon(QIcon.fromTheme("view-refresh"))
        self.random_btn.clicked.connect(self.generate_random)
        self.random_btn.setToolTip("Generate 100,000 random integers (0–999,999)")

        self.load_btn = QPushButton("  Load CSV")
        self.load_btn.setIcon(QIcon.fromTheme("document-open"))
        self.load_btn.clicked.connect(self.load_csv)
        self.load_btn.setToolTip("Load numbers from a CSV file")

        self.clear_btn = QPushButton("  Clear All")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.clicked.connect(self.clear_all)
        self.clear_btn.setToolTip("Clear all inputs and results")

        btn_row.addWidget(self.random_btn)
        btn_row.addWidget(self.load_btn)
        btn_row.addWidget(self.clear_btn)
        ig_layout.addLayout(btn_row)

        left_layout.addWidget(input_group)

        # Key + Run Group
        key_group = QGroupBox("  SEARCH KEY  ")
        key_group.setObjectName("group")
        kg_layout = QVBoxLayout(key_group)

        self.input_key = QLineEdit()
        self.input_key.setPlaceholderText("Enter the value to search for...")
        self.input_key.setMinimumHeight(36)
        self.input_key.returnPressed.connect(self.run_all)
        self.input_key.setToolTip("Press Enter or click RUN to search")
        kg_layout.addWidget(self.input_key)

        left_layout.addWidget(key_group)

        # Algorithm Selection Group
        algo_group = QGroupBox("  ALGORITHMS  ")
        algo_group.setObjectName("group")
        ag_layout = QVBoxLayout(algo_group)

        self.checkboxes = []
        self.algo_labels = []
        for algo in ALGORITHMS:
            row = QHBoxLayout()
            cb = QCheckBox(algo["name"])
            cb.setChecked(True)
            cb.setToolTip(algo["description"])
            self.checkboxes.append(cb)
            row.addWidget(cb)

            complexity_label = QLabel(algo["complexity"])
            complexity_label.setObjectName("complexityLabel")
            complexity_label.setFixedWidth(80)
            complexity_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            complexity_label.setToolTip(f"Best: {algo['best']}  |  Avg: {algo['average']}  |  Worst: {algo['worst']}")
            self.algo_labels.append(complexity_label)
            row.addWidget(complexity_label)
            ag_layout.addLayout(row)

        select_row = QHBoxLayout()
        self.select_all_cb = QCheckBox("Select All")
        self.select_all_cb.setChecked(True)
        self.select_all_cb.stateChanged.connect(self.toggle_all)
        select_row.addWidget(self.select_all_cb)
        select_row.addStretch()
        ag_layout.addLayout(select_row)

        left_layout.addWidget(algo_group)

        # Run Button
        self.run_btn = QPushButton("  RUN COMPARISON")
        self.run_btn.setObjectName("runBtn")
        self.run_btn.setMinimumHeight(38)
        self.run_btn.clicked.connect(self.run_all)
        self.run_btn.setToolTip("Run all selected algorithms and compare results")
        left_layout.addWidget(self.run_btn)

        left_layout.addStretch()
        splitter.addWidget(left_panel)

        # ---- RIGHT PANEL (Results) ----
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 0, 0, 0)
        right_layout.setSpacing(8)

        # Progress
        self.progress = QProgressBar()
        self.progress.setObjectName("progressBar")
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        right_layout.addWidget(self.progress)

        # Table Group
        table_group = QGroupBox("  RESULTS  ")
        table_group.setObjectName("group")
        tg_layout = QVBoxLayout(table_group)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Algorithm", "Complexity", "Case", "Found", "Index", "Time (s)", "Speedup"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setToolTip("Click column headers to sort results")
        tg_layout.addWidget(self.table)

        right_layout.addWidget(table_group, 3)

        # Graph Group
        graph_group = QGroupBox("  PERFORMANCE GRAPH  ")
        graph_group.setObjectName("group")
        gg_layout = QVBoxLayout(graph_group)

        self.fig = Figure(figsize=(6, 3), dpi=100)
        self.fig.patch.set_facecolor(COLORS["bg_card"])
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setMinimumHeight(150)
        gg_layout.addWidget(self.canvas)

        right_layout.addWidget(graph_group, 2)

        # Export Row
        export_row = QHBoxLayout()
        self.export_btn = QPushButton("  Export CSV")
        self.export_btn.setObjectName("exportBtn")
        self.export_btn.clicked.connect(self.export_csv)
        self.export_btn.setToolTip("Save results to a CSV file")
        export_row.addStretch()
        export_row.addWidget(self.export_btn)
        right_layout.addLayout(export_row)

        right_layout.addWidget(graph_group)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 5)

        root.addWidget(splitter, 1)

        # STATUS BAR
        self.statusBar = QStatusBar()
        self.statusBar.setObjectName("statusBar")
        root.addWidget(self.statusBar)

        self.setLayout(root)

    # =====================================================
    # STYLES
    # =====================================================

    def apply_styles(self):
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COLORS["bg_dark"]};
                color: {COLORS["text"]};
                font-family: 'Segoe UI', 'Inter', sans-serif;
                font-size: 13px;
            }}

            QGroupBox {{
                background-color: {COLORS["bg_card"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 10px;
                margin-top: 14px;
                padding: 16px 12px 12px 12px;
                font-weight: bold;
                font-size: 13px;
                color: {COLORS["accent_cyan"]};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 6px;
            }}

            #titleFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS["accent"]}, stop:0.5 {COLORS["accent_purple"]}, stop:1 {COLORS["accent_cyan"]});
                border-radius: 10px;
            }}
            #title {{
                font-size: 16px;
                font-weight: bold;
                color: white;
                letter-spacing: 2px;
            }}

            QTextEdit, QLineEdit {{
                background-color: {COLORS["bg_input"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                padding: 10px;
                color: {COLORS["text"]};
                selection-background-color: {COLORS["accent"]};
            }}
            QTextEdit:focus, QLineEdit:focus {{
                border: 1px solid {COLORS["border_focus"]};
            }}

            QPushButton {{
                background-color: {COLORS["bg_input"]};
                border: 1px solid {COLORS["border"]};
                padding: 10px 16px;
                border-radius: 8px;
                color: {COLORS["text"]};
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {COLORS["bg_hover"]};
                border-color: {COLORS["accent"]};
            }}
            QPushButton:pressed {{
                background-color: {COLORS["accent"]};
            }}

            #runBtn {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS["accent_green"]}, stop:1 {COLORS["accent_cyan"]});
                color: white;
                font-weight: bold;
                font-size: 15px;
                border: none;
                border-radius: 10px;
            }}
            #runBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS["accent_green_hover"]}, stop:1 #0891b2);
            }}

            #clearBtn {{
                color: {COLORS["accent_red"]};
                border-color: #7f1d1d;
            }}
            #clearBtn:hover {{
                background-color: #7f1d1d;
                color: white;
            }}

            #exportBtn {{
                background-color: {COLORS["accent_purple"]};
                color: white;
                border: none;
                font-weight: bold;
                padding: 10px 28px;
                border-radius: 8px;
            }}
            #exportBtn:hover {{
                background-color: #7c3aed;
            }}

            #complexityLabel {{
                background-color: {COLORS["bg_input"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 4px;
                padding: 2px 6px;
                font-size: 11px;
                color: {COLORS["accent_cyan"]};
                font-family: 'Consolas', 'Courier New', monospace;
            }}

            QCheckBox {{
                spacing: 8px;
                font-size: 13px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 2px solid {COLORS["border"]};
                background-color: {COLORS["bg_input"]};
            }}
            QCheckBox::indicator:checked {{
                background-color: {COLORS["accent"]};
                border-color: {COLORS["accent"]};
            }}
            QCheckBox::indicator:hover {{
                border-color: {COLORS["accent_cyan"]};
            }}

            QTableWidget {{
                background-color: {COLORS["table_row_odd"]};
                alternate-background-color: {COLORS["table_row_even"]};
                border: 1px solid {COLORS["border"]};
                border-radius: 8px;
                gridline-color: {COLORS["border"]};
                selection-background-color: {COLORS["table_selected"]};
                font-size: 12px;
            }}
            QTableWidget::item {{
                padding: 6px 8px;
                border-bottom: 1px solid #1a2744;
            }}
            QHeaderView::section {{
                background-color: {COLORS["table_header"]};
                border: none;
                border-bottom: 2px solid {COLORS["accent"]};
                border-right: 1px solid {COLORS["border"]};
                padding: 8px 6px;
                font-weight: bold;
                font-size: 12px;
                color: {COLORS["accent_cyan"]};
                text-transform: uppercase;
            }}

            QProgressBar#progressBar {{
                border: none;
                background-color: {COLORS["bg_input"]};
                border-radius: 2px;
            }}
            QProgressBar#progressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {COLORS["accent"]}, stop:0.5 {COLORS["accent_purple"]}, stop:1 {COLORS["accent_cyan"]});
                border-radius: 2px;
            }}

            QStatusBar {{
                background-color: {COLORS["bg_card"]};
                border-top: 1px solid {COLORS["border"]};
                color: {COLORS["text_dim"]};
                font-size: 12px;
                padding: 4px 12px;
            }}

            QToolTip {{
                background-color: {COLORS["bg_card"]};
                color: {COLORS["text"]};
                border: 1px solid {COLORS["accent"]};
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 12px;
            }}

            QSplitter::handle {{
                background-color: {COLORS["border"]};
                width: 2px;
            }}

            QScrollArea {{
                border: none;
                background-color: transparent;
            }}

            QLabel {{
                color: {COLORS["text_dim"]};
                font-size: 12px;
            }}
        """)

    # =====================================================
    # ACTIONS
    # =====================================================

    def toggle_all(self, state):
        for cb in self.checkboxes:
            cb.setChecked(state == Qt.Checked)

    def generate_random(self):
        arr = np.random.randint(0, 1000000, size=100000).tolist()
        self.text_numbers.setPlainText(" ".join(map(str, arr)))
        self.statusBar.showMessage(f"Generated 100,000 random numbers  |  Range: 0 – 999,999")

    def load_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if not path:
            return
        try:
            df = pd.read_csv(path, header=None)
            flat = df.values.flatten().tolist()
            self.text_numbers.setPlainText(" ".join(map(str, flat)))
            self.statusBar.showMessage(f"Loaded {len(flat)} numbers from {path.split('/')[-1].split(chr(92))[-1]}")
        except FileNotFoundError:
            QMessageBox.critical(self, "File Not Found", f"Could not find file:\n{path}")
        except pd.errors.EmptyDataError:
            QMessageBox.critical(self, "Empty File", "The selected CSV file is empty.")
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Failed to load CSV:\n{str(e)}")

    def clear_all(self):
        self.text_numbers.clear()
        self.input_key.clear()
        self.table.setRowCount(0)
        self.fig.clear()
        self.canvas.draw()
        self.last_results = []
        self.progress.setValue(0)
        self.statusBar.showMessage("Cleared all inputs and results")

    def determine_case(self, found, index):
        if not found:
            return "Worst"
        if index == 0:
            return "Best"
        return "Average"

    # =====================================================
    # RUN ALGORITHMS
    # =====================================================

    def run_all(self):
        raw = self.text_numbers.toPlainText().strip()
        key_raw = self.input_key.text().strip()

        if not raw:
            QMessageBox.warning(self, "Missing Input", "Please enter a list of numbers.")
            self.statusBar.showMessage("Error: No numbers provided")
            return

        if not key_raw:
            QMessageBox.warning(self, "Missing Key", "Please enter a search key.")
            self.statusBar.showMessage("Error: No search key provided")
            return

        # Parse numbers
        parts = raw.replace(",", " ").split()
        original = []
        parse_errors = 0
        for p in parts:
            try:
                original.append(int(p))
            except ValueError:
                parse_errors += 1

        if parse_errors > 0:
            QMessageBox.warning(
                self, "Parse Warning",
                f"Skipped {parse_errors} non-numeric value(s)."
            )

        if not original:
            QMessageBox.warning(self, "No Valid Numbers", "No valid integers found in input.")
            return

        # Parse key
        try:
            key = int(key_raw)
        except ValueError:
            QMessageBox.warning(self, "Invalid Key", "Search key must be a valid integer.")
            return

        sorted_arr = sorted(original)

        # FIX: Build original-index map to avoid O(n) .index() lookups
        value_to_original_index = {}
        for i, val in enumerate(original):
            if val not in value_to_original_index:
                value_to_original_index[val] = i

        # Pre-build hash table
        hash_table = {}
        for i, val in enumerate(original):
            hash_table[val] = i

        selected = [
            ALGORITHMS[i]
            for i, cb in enumerate(self.checkboxes)
            if cb.isChecked()
        ]

        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select at least one algorithm.")
            return

        # Animate progress bar
        self.progress.setValue(0)
        self.statusBar.showMessage(f"Running {len(selected)} algorithm(s)...")
        QApplication.processEvents()

        results = []
        total = len(selected)

        for idx, algo in enumerate(selected):
            name = algo["name"]
            func = algo["func"]
            needs_sorted = algo["needs_sorted"]
            complexity = algo["complexity"]

            # Update progress
            progress_pct = int(((idx + 1) / total) * 100)
            self.progress.setValue(progress_pct)
            self.statusBar.showMessage(f"Running: {name}... ({idx + 1}/{total})")
            QApplication.processEvents()

            runs = 200
            start = time.perf_counter()

            orig_idx = -1
            for _ in range(runs):
                if name == "Hash Search":
                    orig_idx = func(hash_table, key)
                elif needs_sorted:
                    sorted_idx = func(sorted_arr, key)
                    if sorted_idx != -1:
                        val = sorted_arr[sorted_idx]
                        orig_idx = value_to_original_index.get(val, -1)
                    else:
                        orig_idx = -1
                else:
                    orig_idx = func(original, key)

            elapsed = (time.perf_counter() - start) / runs
            found = orig_idx != -1
            case = self.determine_case(found, orig_idx)

            results.append({
                "algorithm": name,
                "complexity": complexity,
                "case": case,
                "found": found,
                "index": orig_idx,
                "time": elapsed
            })

        # Calculate speedups
        times = [r["time"] for r in results]
        min_time = min(t for t in times if t > 0) if any(t > 0 for t in times) else 1e-12
        for r in results:
            r["speedup"] = r["time"] / min_time if r["time"] > 0 else 0

        self.last_results = results
        self.populate_table(results)
        self.plot_results(results)
        self.progress.setValue(100)

        fastest = min(results, key=lambda x: x["time"])
        self.statusBar.showMessage(
            f"Done  |  Fastest: {fastest['algorithm']} at {fastest['time']:.10f}s"
        )

        QMessageBox.information(
            self, "Comparison Complete",
            f"Fastest: {fastest['algorithm']}\n"
            f"Time: {fastest['time']:.10f} sec\n"
            f"Case: {fastest['case']}"
        )

    # =====================================================
    # TABLE
    # =====================================================

    def populate_table(self, results):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)

        fastest_time = min(r["time"] for r in results)

        for r in results:
            row = self.table.rowCount()
            self.table.insertRow(row)

            speedup_str = f"{r['speedup']:.1f}x" if r["speedup"] > 0 else "-"

            items = [
                QTableWidgetItem(r["algorithm"]),
                QTableWidgetItem(r["complexity"]),
                QTableWidgetItem(r["case"]),
                QTableWidgetItem("Yes" if r["found"] else "No"),
                QTableWidgetItem(str(r["index"]) if r["found"] else "-"),
                QTableWidgetItem(f"{r['time']:.10f}"),
                QTableWidgetItem(speedup_str)
            ]

            for i, item in enumerate(items):
                item.setTextAlignment(Qt.AlignCenter)
                if i == 0:
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            # Highlight fastest row
            if r["time"] == fastest_time:
                for item in items:
                    item.setBackground(QColor(COLORS["fastest_row"]))
                    item.setForeground(QColor(COLORS["accent_green"]))
            # Dim worst-not-found
            elif not r["found"]:
                for item in items:
                    item.setForeground(QColor(COLORS["text_muted"]))

            for col, item in enumerate(items):
                self.table.setItem(row, col, item)

        self.table.setSortingEnabled(True)

    # =====================================================
    # GRAPH
    # =====================================================

    def plot_results(self, results):
        self.fig.clear()
        ax = self.fig.add_subplot(111)

        names = [r["algorithm"] for r in results]
        times = [r["time"] for r in results]
        fastest_time = min(t for t in times if t > 0) if any(t > 0 for t in times) else 1e-12

        bar_colors = []
        for t in times:
            if t == fastest_time:
                bar_colors.append(COLORS["accent_green"])
            elif t < fastest_time * 5:
                bar_colors.append(COLORS["accent_cyan"])
            elif t < fastest_time * 20:
                bar_colors.append(COLORS["accent_amber"])
            else:
                bar_colors.append(COLORS["accent_red"])

        ax.set_facecolor(COLORS["bg_card"])
        bars = ax.barh(names, times, color=bar_colors, height=0.6, edgecolor="none")

        for bar, t in zip(bars, times):
            ax.text(
                bar.get_width() + max(times) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f" {t:.6f}s",
                va="center", ha="left",
                fontsize=8, color=COLORS["text_dim"],
                fontfamily="Consolas"
            )

        ax.set_title("Execution Time Comparison", color=COLORS["text"], fontsize=12, pad=10, fontweight="bold")
        ax.set_xlabel("Time (seconds)", color=COLORS["text_dim"], fontsize=10)
        ax.tick_params(colors=COLORS["text_dim"], labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(COLORS["border"])
        ax.spines["left"].set_color(COLORS["border"])

        self.fig.tight_layout(pad=2)
        self.canvas.draw()

    # =====================================================
    # EXPORT
    # =====================================================

    def export_csv(self):
        if not self.last_results:
            QMessageBox.information(self, "No Results", "Run algorithms first before exporting.")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "results.csv", "CSV Files (*.csv)")
        if not path:
            return

        try:
            df = pd.DataFrame(self.last_results)
            df.to_csv(path, index=False)
            self.statusBar.showMessage(f"Results exported to {path}")
            QMessageBox.information(self, "Exported", f"Results saved to:\n{path}")
        except PermissionError:
            QMessageBox.critical(self, "Permission Denied", "Cannot write to that location. Choose a different path.")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Failed to save:\n{str(e)}")


# =========================================================
# MAIN
# =========================================================

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLORS["bg_dark"]))
    palette.setColor(QPalette.WindowText, QColor(COLORS["text"]))
    palette.setColor(QPalette.Base, QColor(COLORS["bg_input"]))
    palette.setColor(QPalette.AlternateBase, QColor(COLORS["table_row_odd"]))
    palette.setColor(QPalette.ToolTipBase, QColor(COLORS["bg_card"]))
    palette.setColor(QPalette.ToolTipText, QColor(COLORS["text"]))
    palette.setColor(QPalette.Text, QColor(COLORS["text"]))
    palette.setColor(QPalette.Button, QColor(COLORS["bg_input"]))
    palette.setColor(QPalette.ButtonText, QColor(COLORS["text"]))
    palette.setColor(QPalette.Highlight, QColor(COLORS["accent"]))
    palette.setColor(QPalette.HighlightedText, QColor("white"))
    app.setPalette(palette)

    window = SearchComparatorGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
