# Search Algorithm Comparator

A desktop GUI application built with PyQt5 that benchmarks and compares the performance of 8 searching algorithms side-by-side.

## Algorithms

| Algorithm | Time Complexity | Requires Sorted Data |
|---|---|---|
| Linear Search | O(n) | No |
| Binary Search | O(log n) | Yes |
| Jump Search | O(√n) | Yes |
| Interpolation Search | O(log log n) avg | Yes |
| Exponential Search | O(log n) | Yes |
| Ternary Search | O(log₃ n) | Yes |
| Fibonacci Search | O(log n) | Yes |
| Hash Search | O(1) | No |

## Features

- Compare multiple search algorithms with a single click
- Generate random datasets (100K integers) or load from CSV
- Real-time progress bar and status updates
- Sortable results table with speedup comparison
- Horizontal bar graph with color-coded performance visualization
- Export results to CSV
- Dark-themed modern UI

## Requirements

```
Python 3.x
PyQt5
numpy
pandas
matplotlib
```

## Installation

```bash
pip install PyQt5 numpy pandas matplotlib
```

## Usage

```bash
python search_algo.py
```

1. Enter space/comma-separated numbers or click **Random 100K** to generate data
2. Optionally load data from a CSV file via **Load CSV**
3. Enter a search key in the input field
4. Select/deselect algorithms using the checkboxes
5. Click **RUN COMPARISON** or press Enter
6. View results in the table and graph
7. Click **Export CSV** to save results

## Author

Azhan
