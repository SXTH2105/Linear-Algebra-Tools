#!/usr/bin/env python3
"""
Comprehensive Math Tools GUI
Provides a tabbed interface for various mathematical operations:
- Linear Algebra (with spreadsheet-style matrix input)
- Equation Solving
- Systems of Equations
- Calculus
- Statistics
- Trigonometry
- Graphing
- Unit Conversion
- GCD/LCM Calculator
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import numpy as np
import sympy as sp
from sympy import sympify, solve, linsolve, diff, integrate, limit, symbols, Matrix
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import math
import statistics
from functools import reduce

# =============================================================================
# Main Application Class
# =============================================================================
class MathToolsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Comprehensive Math Tools")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # Configure grid weights for responsive layout
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Create a notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Dictionary to hold frames for each tab
        self.tabs = {}  # <-- FIX: This line was missing

        # Create tabs
        self.create_linear_algebra_tab()
        self.create_equation_tab()
        self.create_system_tab()
        self.create_calculus_tab()
        self.create_statistics_tab()
        self.create_trigonometry_tab()
        self.create_graphing_tab()
        self.create_conversion_tab()
        self.create_gcd_tab()

        # Status bar
        self.status = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status.grid(row=1, column=0, sticky="ew")

    def set_status(self, message):
        self.status.config(text=message)
        self.root.update_idletasks()

    # -------------------------------------------------------------------------
    # Linear Algebra Tab (with matrix grid input)
    # -------------------------------------------------------------------------
    def create_linear_algebra_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Linear Algebra")
        self.tabs["linear_algebra"] = frame

        # Configure grid
        frame.grid_rowconfigure(5, weight=1)  # matrix frame row expands
        frame.grid_columnconfigure(1, weight=1)

        # Row and column selection
        ttk.Label(frame, text="Rows:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.matrix_rows = ttk.Spinbox(frame, from_=1, to=10, width=5, command=self.update_matrix_grid)
        self.matrix_rows.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.matrix_rows.set(2)

        ttk.Label(frame, text="Columns:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.matrix_cols = ttk.Spinbox(frame, from_=1, to=10, width=5, command=self.update_matrix_grid)
        self.matrix_cols.grid(row=0, column=3, sticky="w", padx=5, pady=5)
        self.matrix_cols.set(2)

        # Button to create/update grid
        self.create_grid_btn = ttk.Button(frame, text="Create Matrix Grid", command=self.update_matrix_grid)
        self.create_grid_btn.grid(row=0, column=4, padx=5, pady=5)

        # Frame to hold the matrix grid (with canvas and scrollbar)
        self.matrix_grid_frame = ttk.Frame(frame, relief=tk.SUNKEN, borderwidth=1)
        self.matrix_grid_frame.grid(row=1, column=0, columnspan=5, sticky="nsew", padx=5, pady=5)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Create a canvas inside the grid frame for scrolling
        self.matrix_canvas = tk.Canvas(self.matrix_grid_frame, highlightthickness=0)
        self.matrix_scrollbar = ttk.Scrollbar(self.matrix_grid_frame, orient="vertical", command=self.matrix_canvas.yview)
        self.matrix_scrollable_frame = ttk.Frame(self.matrix_canvas)

        self.matrix_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.matrix_canvas.configure(scrollregion=self.matrix_canvas.bbox("all"))
        )
        self.matrix_canvas.create_window((0, 0), window=self.matrix_scrollable_frame, anchor="nw")
        self.matrix_canvas.configure(yscrollcommand=self.matrix_scrollbar.set)

        self.matrix_canvas.pack(side="left", fill="both", expand=True)
        self.matrix_scrollbar.pack(side="right", fill="y")

        # Store matrix entries as a 2D list
        self.matrix_entries = []

        # Operation selection
        ttk.Label(frame, text="Operation:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.matrix_op = ttk.Combobox(
            frame,
            values=[
                "Determinant",
                "Inverse",
                "Transpose",
                "Eigenvalues",
                "Eigenvectors",
                "Rank",
                "Trace",
                "Characteristic Polynomial",
                "Row Echelon Form",
                "Solve Linear System (Ax = b)",
            ],
            state="readonly",
            width=25
        )
        self.matrix_op.grid(row=2, column=1, columnspan=2, sticky="w", padx=5, pady=5)
        self.matrix_op.current(0)

        # Vector b input (for system solving)
        self.b_label = ttk.Label(frame, text="Vector b (comma-separated):")
        self.b_entry = ttk.Entry(frame, width=30)
        self.b_label.grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.b_entry.grid(row=3, column=1, columnspan=2, sticky="w", padx=5, pady=5)
        self.b_entry.insert(0, "1, 2")
        self.b_label.grid_remove()
        self.b_entry.grid_remove()

        def on_op_change(event):
            if self.matrix_op.get() == "Solve Linear System (Ax = b)":
                self.b_label.grid()
                self.b_entry.grid()
            else:
                self.b_label.grid_remove()
                self.b_entry.grid_remove()
        self.matrix_op.bind("<<ComboboxSelected>>", on_op_change)

        # Compute button
        self.matrix_compute_btn = ttk.Button(frame, text="Compute", command=self.compute_linear_algebra)
        self.matrix_compute_btn.grid(row=4, column=0, columnspan=5, pady=10)

        # Result display
        ttk.Label(frame, text="Result:").grid(row=5, column=0, sticky="nw", padx=5, pady=5)
        self.matrix_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=15)
        self.matrix_result.grid(row=5, column=1, columnspan=4, sticky="nsew", padx=5, pady=5)

        # Initial grid
        self.update_matrix_grid()

    def update_matrix_grid(self):
        """Destroy old matrix grid and create new one based on rows/cols."""
        # Clear existing entries
        for widget in self.matrix_scrollable_frame.winfo_children():
            widget.destroy()
        self.matrix_entries.clear()

        try:
            rows = int(self.matrix_rows.get())
            cols = int(self.matrix_cols.get())
        except:
            rows, cols = 2, 2

        # Create new entry grid
        for i in range(rows):
            row_entries = []
            for j in range(cols):
                e = ttk.Entry(self.matrix_scrollable_frame, width=8, justify="right")
                e.grid(row=i, column=j, padx=2, pady=2, sticky="nsew")
                e.insert(0, "0")
                row_entries.append(e)
            self.matrix_entries.append(row_entries)

        # Configure column weights so they expand evenly
        for j in range(cols):
            self.matrix_scrollable_frame.columnconfigure(j, weight=1)

    def compute_linear_algebra(self):
        self.set_status("Computing linear algebra...")
        self.matrix_result.delete(1.0, tk.END)
        try:
            # Build matrix from grid entries
            rows = len(self.matrix_entries)
            cols = len(self.matrix_entries[0]) if rows > 0 else 0
            mat_data = []
            for i in range(rows):
                row_data = []
                for j in range(cols):
                    val_str = self.matrix_entries[i][j].get().strip()
                    if val_str == "":
                        val_str = "0"
                    # Try to parse as float, fallback to symbolic
                    try:
                        val = float(val_str)
                    except:
                        val = sp.sympify(val_str)
                    row_data.append(val)
                mat_data.append(row_data)
            mat = sp.Matrix(mat_data)

            op = self.matrix_op.get()
            # Perform operation
            if op == "Determinant":
                result = mat.det()
            elif op == "Inverse":
                result = mat.inv()
            elif op == "Transpose":
                result = mat.T
            elif op == "Eigenvalues":
                result = mat.eigenvals()
            elif op == "Eigenvectors":
                result = mat.eigenvects()
            elif op == "Rank":
                result = mat.rank()
            elif op == "Trace":
                result = mat.trace()
            elif op == "Characteristic Polynomial":
                lam = symbols('λ')
                result = mat.charpoly(lam).as_expr()
            elif op == "Row Echelon Form":
                result, _ = mat.rref()
            elif op == "Solve Linear System (Ax = b)":
                b_str = self.b_entry.get().strip()
                # Parse vector b
                b_vals = [float(x.strip()) for x in b_str.split(",")]
                b = sp.Matrix(b_vals)
                if mat.rows != b.rows:
                    raise ValueError("Matrix and vector dimensions do not match.")
                # Solve
                sol = linsolve((mat, b))
                if sol:
                    # Convert FiniteSet of tuples to readable form
                    sol_list = list(sol)[0]
                    result = {f"x{i+1}": sol_list[i] for i in range(len(sol_list))}
                else:
                    result = "No solution or infinite solutions"
            else:
                result = "Unknown operation"

            self.matrix_result.insert(tk.END, str(result))
            self.set_status("Done.")
        except Exception as e:
            self.matrix_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Equation Solver Tab
    # -------------------------------------------------------------------------
    def create_equation_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Equation Solver")
        self.tabs["equation"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Equation input
        ttk.Label(frame, text="Equation (e.g., x**2 - 4 = 0):").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.eq_entry = ttk.Entry(frame, width=50)
        self.eq_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.eq_entry.insert(0, "x**2 - 4")

        # Variable
        ttk.Label(frame, text="Variable(s) (comma-separated):").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.var_entry = ttk.Entry(frame, width=20)
        self.var_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.var_entry.insert(0, "x")

        # Solve button
        self.eq_solve_btn = ttk.Button(frame, text="Solve", command=self.solve_equation)
        self.eq_solve_btn.grid(row=2, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Solutions:").grid(row=3, column=0, sticky="nw", padx=5, pady=5)
        self.eq_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=15)
        self.eq_result.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(3, weight=1)

    def solve_equation(self):
        self.set_status("Solving equation...")
        self.eq_result.delete(1.0, tk.END)
        try:
            eq_str = self.eq_entry.get().strip()
            vars_str = self.var_entry.get().strip()
            # Parse variables
            var_names = [v.strip() for v in vars_str.split(",")]
            symbols_list = symbols(var_names)
            # Parse equation: handle = sign
            if "=" in eq_str:
                left, right = eq_str.split("=", 1)
                expr = sympify(left) - sympify(right)
            else:
                expr = sympify(eq_str)  # Assume expression = 0
            # Solve
            solutions = solve(expr, *symbols_list, dict=True)
            if not solutions:
                solutions = "No solutions found."
            self.eq_result.insert(tk.END, str(solutions))
            self.set_status("Done.")
        except Exception as e:
            self.eq_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Systems of Equations Tab
    # -------------------------------------------------------------------------
    def create_system_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="System Solver")
        self.tabs["system"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Equations input
        ttk.Label(frame, text="Equations (comma-separated, e.g., x+y=1, x-y=0):").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.sys_eq_entry = ttk.Entry(frame, width=60)
        self.sys_eq_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.sys_eq_entry.insert(0, "x+y=1, x-y=0")

        # Variables
        ttk.Label(frame, text="Variables (comma-separated):").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.sys_var_entry = ttk.Entry(frame, width=20)
        self.sys_var_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.sys_var_entry.insert(0, "x, y")

        # Solve button
        self.sys_solve_btn = ttk.Button(frame, text="Solve System", command=self.solve_system)
        self.sys_solve_btn.grid(row=2, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Solutions:").grid(row=3, column=0, sticky="nw", padx=5, pady=5)
        self.sys_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=15)
        self.sys_result.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)

    def solve_system(self):
        self.set_status("Solving system...")
        self.sys_result.delete(1.0, tk.END)
        try:
            eqs_str = self.sys_eq_entry.get().strip()
            vars_str = self.sys_var_entry.get().strip()
            # Parse variables
            var_names = [v.strip() for v in vars_str.split(",")]
            symbols_list = symbols(var_names)
            # Parse equations
            eq_list = [e.strip() for e in eqs_str.split(",")]
            exprs = []
            for eq in eq_list:
                if "=" in eq:
                    left, right = eq.split("=", 1)
                    exprs.append(sympify(left) - sympify(right))
                else:
                    exprs.append(sympify(eq))
            # Solve
            solutions = solve(exprs, *symbols_list, dict=True)
            if not solutions:
                solutions = "No solutions found."
            self.sys_result.insert(tk.END, str(solutions))
            self.set_status("Done.")
        except Exception as e:
            self.sys_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Calculus Tab
    # -------------------------------------------------------------------------
    def create_calculus_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Calculus")
        self.tabs["calculus"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Function
        ttk.Label(frame, text="Function f(x) =").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.calc_func = ttk.Entry(frame, width=50)
        self.calc_func.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.calc_func.insert(0, "sin(x) * exp(x)")

        # Variable
        ttk.Label(frame, text="Variable:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.calc_var = ttk.Entry(frame, width=10)
        self.calc_var.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.calc_var.insert(0, "x")

        # Operation
        ttk.Label(frame, text="Operation:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.calc_op = ttk.Combobox(
            frame,
            values=[
                "Derivative",
                "Integral (indefinite)",
                "Integral (definite)",
                "Limit",
                "Series Expansion",
            ],
            state="readonly",
        )
        self.calc_op.grid(row=2, column=1, sticky="w", padx=5, pady=5)
        self.calc_op.current(0)

        # Additional parameters frame
        self.calc_params_frame = ttk.Frame(frame)
        self.calc_params_frame.grid(row=3, column=0, columnspan=2, sticky="ew", padx=5, pady=5)

        # Default: derivative order
        ttk.Label(self.calc_params_frame, text="Order:").grid(row=0, column=0, sticky="w")
        self.deriv_order = ttk.Entry(self.calc_params_frame, width=5)
        self.deriv_order.grid(row=0, column=1, sticky="w")
        self.deriv_order.insert(0, "1")

        # Limit point and direction (hidden initially)
        self.limit_point_label = ttk.Label(self.calc_params_frame, text="Point:")
        self.limit_point = ttk.Entry(self.calc_params_frame, width=10)
        self.limit_dir_label = ttk.Label(self.calc_params_frame, text="Direction (+/-):")
        self.limit_dir = ttk.Combobox(
            self.calc_params_frame, values=["+", "-", "±"], state="readonly", width=3
        )
        self.limit_dir.current(0)

        # Definite integral limits
        self.def_int_lower_label = ttk.Label(self.calc_params_frame, text="Lower:")
        self.def_int_lower = ttk.Entry(self.calc_params_frame, width=8)
        self.def_int_upper_label = ttk.Label(self.calc_params_frame, text="Upper:")
        self.def_int_upper = ttk.Entry(self.calc_params_frame, width=8)

        # Series expansion parameters
        self.series_point_label = ttk.Label(self.calc_params_frame, text="Point:")
        self.series_point = ttk.Entry(self.calc_params_frame, width=8)
        self.series_order_label = ttk.Label(self.calc_params_frame, text="Order:")
        self.series_order = ttk.Entry(self.calc_params_frame, width=5)

        # Initially hide all extra fields
        self.hide_extra_params()

        def on_calc_op_change(event):
            self.hide_extra_params()
            op = self.calc_op.get()
            if op == "Derivative":
                self.deriv_order.grid(row=0, column=1)
            elif op == "Limit":
                self.limit_point_label.grid(row=0, column=2, padx=(10,0))
                self.limit_point.grid(row=0, column=3)
                self.limit_dir_label.grid(row=0, column=4, padx=(10,0))
                self.limit_dir.grid(row=0, column=5)
            elif op == "Integral (definite)":
                self.def_int_lower_label.grid(row=0, column=2, padx=(10,0))
                self.def_int_lower.grid(row=0, column=3)
                self.def_int_upper_label.grid(row=0, column=4, padx=(10,0))
                self.def_int_upper.grid(row=0, column=5)
            elif op == "Series Expansion":
                self.series_point_label.grid(row=0, column=2, padx=(10,0))
                self.series_point.grid(row=0, column=3)
                self.series_order_label.grid(row=0, column=4, padx=(10,0))
                self.series_order.grid(row=0, column=5)
                self.series_order.insert(0, "6")  # default order

        self.calc_op.bind("<<ComboboxSelected>>", on_calc_op_change)

        # Compute button
        self.calc_compute_btn = ttk.Button(
            frame, text="Compute", command=self.compute_calculus
        )
        self.calc_compute_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Result:").grid(row=5, column=0, sticky="nw", padx=5, pady=5)
        self.calc_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=15)
        self.calc_result.grid(row=5, column=1, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(5, weight=1)

    def hide_extra_params(self):
        for w in self.calc_params_frame.winfo_children():
            w.grid_remove()
        # Show derivative order by default
        self.deriv_order.grid(row=0, column=1)

    def compute_calculus(self):
        self.set_status("Computing calculus...")
        self.calc_result.delete(1.0, tk.END)
        try:
            func_str = self.calc_func.get().strip()
            var_str = self.calc_var.get().strip()
            var = symbols(var_str)
            expr = sympify(func_str)
            op = self.calc_op.get()

            if op == "Derivative":
                order = int(self.deriv_order.get() or "1")
                result = diff(expr, var, order)
            elif op == "Integral (indefinite)":
                result = integrate(expr, var)
            elif op == "Integral (definite)":
                lower = sympify(self.def_int_lower.get())
                upper = sympify(self.def_int_upper.get())
                result = integrate(expr, (var, lower, upper))
            elif op == "Limit":
                point = sympify(self.limit_point.get())
                dir = self.limit_dir.get()
                if dir == "+":
                    result = limit(expr, var, point, dir='+')
                elif dir == "-":
                    result = limit(expr, var, point, dir='-')
                else:
                    result = limit(expr, var, point)
            elif op == "Series Expansion":
                point = sympify(self.series_point.get() or "0")
                order = int(self.series_order.get() or "6")
                result = expr.series(var, point, order)
            else:
                result = "Unknown operation"

            self.calc_result.insert(tk.END, str(result))
            self.set_status("Done.")
        except Exception as e:
            self.calc_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Statistics Tab
    # -------------------------------------------------------------------------
    def create_statistics_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Statistics")
        self.tabs["statistics"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Data input
        ttk.Label(frame, text="Data (comma-separated):").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.stats_data = ttk.Entry(frame, width=50)
        self.stats_data.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.stats_data.insert(0, "1, 2, 3, 4, 5")

        # Statistics to compute (checkbuttons)
        self.stats_vars = {}
        stats_options = [
            "Mean", "Median", "Mode", "Standard Deviation (sample)",
            "Standard Deviation (population)", "Variance (sample)",
            "Variance (population)", "Min", "Max", "Range", "Sum",
            "Count", "Quartiles", "Skewness", "Kurtosis"
        ]
        row = 1
        col = 0
        for i, opt in enumerate(stats_options):
            var = tk.BooleanVar(value=True if i < 4 else False)  # default some
            self.stats_vars[opt] = var
            cb = ttk.Checkbutton(frame, text=opt, variable=var)
            cb.grid(row=row, column=col, sticky="w", padx=5, pady=2)
            row += 1
            if row > 8:
                row = 1
                col = 1

        # Compute button
        self.stats_compute_btn = ttk.Button(
            frame, text="Compute Statistics", command=self.compute_statistics
        )
        self.stats_compute_btn.grid(row=9, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Results:").grid(row=10, column=0, sticky="nw", padx=5, pady=5)
        self.stats_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=15)
        self.stats_result.grid(row=10, column=1, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(10, weight=1)

    def compute_statistics(self):
        self.set_status("Computing statistics...")
        self.stats_result.delete(1.0, tk.END)
        try:
            data_str = self.stats_data.get().strip()
            data = [float(x.strip()) for x in data_str.split(",")]
            results = []
            if self.stats_vars["Mean"].get():
                results.append(f"Mean = {statistics.mean(data)}")
            if self.stats_vars["Median"].get():
                results.append(f"Median = {statistics.median(data)}")
            if self.stats_vars["Mode"].get():
                try:
                    mode_val = statistics.mode(data)
                except:
                    mode_val = "No unique mode"
                results.append(f"Mode = {mode_val}")
            if self.stats_vars["Standard Deviation (sample)"].get():
                results.append(f"Std Dev (sample) = {statistics.stdev(data)}")
            if self.stats_vars["Standard Deviation (population)"].get():
                # population std = sqrt(mean((x-mean)^2))
                mean = statistics.mean(data)
                variance = sum((x - mean) ** 2 for x in data) / len(data)
                results.append(f"Std Dev (population) = {math.sqrt(variance)}")
            if self.stats_vars["Variance (sample)"].get():
                results.append(f"Variance (sample) = {statistics.variance(data)}")
            if self.stats_vars["Variance (population)"].get():
                mean = statistics.mean(data)
                variance = sum((x - mean) ** 2 for x in data) / len(data)
                results.append(f"Variance (population) = {variance}")
            if self.stats_vars["Min"].get():
                results.append(f"Min = {min(data)}")
            if self.stats_vars["Max"].get():
                results.append(f"Max = {max(data)}")
            if self.stats_vars["Range"].get():
                results.append(f"Range = {max(data) - min(data)}")
            if self.stats_vars["Sum"].get():
                results.append(f"Sum = {sum(data)}")
            if self.stats_vars["Count"].get():
                results.append(f"Count = {len(data)}")
            if self.stats_vars["Quartiles"].get():
                q1 = np.percentile(data, 25)
                q2 = np.percentile(data, 50)
                q3 = np.percentile(data, 75)
                results.append(f"Q1 = {q1}, Q2 = {q2}, Q3 = {q3}")
            if self.stats_vars["Skewness"].get():
                # Pearson's skewness coefficient
                if len(data) >= 3:
                    mean = statistics.mean(data)
                    std = statistics.stdev(data)
                    skew = sum((x - mean) ** 3 for x in data) / ((len(data)-1) * std ** 3)
                    results.append(f"Skewness = {skew}")
            if self.stats_vars["Kurtosis"].get():
                if len(data) >= 4:
                    mean = statistics.mean(data)
                    std = statistics.stdev(data)
                    kurt = sum((x - mean) ** 4 for x in data) / ((len(data)-1) * std ** 4) - 3
                    results.append(f"Kurtosis = {kurt}")

            self.stats_result.insert(tk.END, "\n".join(results))
            self.set_status("Done.")
        except Exception as e:
            self.stats_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Trigonometry Tab
    # -------------------------------------------------------------------------
    def create_trigonometry_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Trigonometry")
        self.tabs["trig"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Input angle
        ttk.Label(frame, text="Angle value:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.trig_angle = ttk.Entry(frame, width=20)
        self.trig_angle.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.trig_angle.insert(0, "45")

        # Unit selection
        ttk.Label(frame, text="Unit:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.trig_unit = ttk.Combobox(frame, values=["Degrees", "Radians"], state="readonly")
        self.trig_unit.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.trig_unit.current(0)

        # Functions
        functions = ["sin", "cos", "tan", "csc", "sec", "cot", "arcsin", "arccos", "arctan"]
        self.trig_vars = {}
        row = 2
        col = 0
        for i, func in enumerate(functions):
            var = tk.BooleanVar(value=True if i < 3 else False)
            self.trig_vars[func] = var
            cb = ttk.Checkbutton(frame, text=func, variable=var)
            cb.grid(row=row, column=col, sticky="w", padx=5, pady=2)
            row += 1
            if row > 7:
                row = 2
                col = 1

        # Compute button
        self.trig_compute_btn = ttk.Button(
            frame, text="Compute", command=self.compute_trig
        )
        self.trig_compute_btn.grid(row=8, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Results:").grid(row=9, column=0, sticky="nw", padx=5, pady=5)
        self.trig_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=10)
        self.trig_result.grid(row=9, column=1, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(9, weight=1)

    def compute_trig(self):
        self.set_status("Computing trigonometry...")
        self.trig_result.delete(1.0, tk.END)
        try:
            angle_val = float(self.trig_angle.get())
            unit = self.trig_unit.get()
            if unit == "Degrees":
                angle_rad = math.radians(angle_val)
            else:
                angle_rad = angle_val

            results = []
            if self.trig_vars["sin"].get():
                results.append(f"sin({angle_val} {unit}) = {math.sin(angle_rad)}")
            if self.trig_vars["cos"].get():
                results.append(f"cos({angle_val} {unit}) = {math.cos(angle_rad)}")
            if self.trig_vars["tan"].get():
                try:
                    t = math.tan(angle_rad)
                except:
                    t = "undefined"
                results.append(f"tan({angle_val} {unit}) = {t}")
            if self.trig_vars["csc"].get():
                try:
                    csc = 1 / math.sin(angle_rad)
                except:
                    csc = "undefined"
                results.append(f"csc({angle_val} {unit}) = {csc}")
            if self.trig_vars["sec"].get():
                try:
                    sec = 1 / math.cos(angle_rad)
                except:
                    sec = "undefined"
                results.append(f"sec({angle_val} {unit}) = {sec}")
            if self.trig_vars["cot"].get():
                try:
                    cot = 1 / math.tan(angle_rad)
                except:
                    cot = "undefined"
                results.append(f"cot({angle_val} {unit}) = {cot}")
            if self.trig_vars["arcsin"].get():
                if -1 <= angle_val <= 1:
                    res = math.degrees(math.asin(angle_val)) if unit == "Degrees" else math.asin(angle_val)
                    results.append(f"arcsin({angle_val}) = {res} {unit}")
                else:
                    results.append(f"arcsin({angle_val}) = undefined (out of domain)")
            if self.trig_vars["arccos"].get():
                if -1 <= angle_val <= 1:
                    res = math.degrees(math.acos(angle_val)) if unit == "Degrees" else math.acos(angle_val)
                    results.append(f"arccos({angle_val}) = {res} {unit}")
                else:
                    results.append(f"arccos({angle_val}) = undefined (out of domain)")
            if self.trig_vars["arctan"].get():
                res = math.degrees(math.atan(angle_val)) if unit == "Degrees" else math.atan(angle_val)
                results.append(f"arctan({angle_val}) = {res} {unit}")

            self.trig_result.insert(tk.END, "\n".join(results))
            self.set_status("Done.")
        except Exception as e:
            self.trig_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # Graphing Tab
    # -------------------------------------------------------------------------
    def create_graphing_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Graphing")
        self.tabs["graph"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Function input
        ttk.Label(frame, text="Function f(x) =").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.graph_func = ttk.Entry(frame, width=50)
        self.graph_func.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.graph_func.insert(0, "sin(x)")

        # x range
        ttk.Label(frame, text="x from:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.graph_xmin = ttk.Entry(frame, width=10)
        self.graph_xmin.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        self.graph_xmin.insert(0, "-10")
        ttk.Label(frame, text="to:").grid(row=1, column=2, sticky="w", padx=5, pady=5)
        self.graph_xmax = ttk.Entry(frame, width=10)
        self.graph_xmax.grid(row=1, column=3, sticky="w", padx=5, pady=5)
        self.graph_xmax.insert(0, "10")

        # Plot button
        self.graph_plot_btn = ttk.Button(frame, text="Plot", command=self.plot_graph)
        self.graph_plot_btn.grid(row=2, column=0, columnspan=4, pady=10)

        # Matplotlib figure
        self.graph_figure = Figure(figsize=(5, 4), dpi=100)
        self.graph_plot = self.graph_figure.add_subplot(111)
        self.graph_canvas = FigureCanvasTkAgg(self.graph_figure, master=frame)
        self.graph_canvas.get_tk_widget().grid(row=3, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(3, weight=1)

    def plot_graph(self):
        self.set_status("Plotting...")
        try:
            func_str = self.graph_func.get().strip()
            xmin = float(self.graph_xmin.get())
            xmax = float(self.graph_xmax.get())

            x = symbols('x')
            expr = sympify(func_str)
            f = sp.lambdify(x, expr, modules=['numpy'])

            x_vals = np.linspace(xmin, xmax, 500)
            y_vals = f(x_vals)

            self.graph_plot.clear()
            self.graph_plot.plot(x_vals, y_vals)
            self.graph_plot.set_xlabel('x')
            self.graph_plot.set_ylabel('f(x)')
            self.graph_plot.set_title(f'f(x) = {func_str}')
            self.graph_plot.grid(True)
            self.graph_canvas.draw()
            self.set_status("Plotting done.")
        except Exception as e:
            messagebox.showerror("Plot Error", str(e))
            self.set_status("Plotting error.")

    # -------------------------------------------------------------------------
    # Unit Conversion Tab
    # -------------------------------------------------------------------------
    def create_conversion_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Unit Conversion")
        self.tabs["conversion"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Conversion type
        ttk.Label(frame, text="Conversion type:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.conv_type = ttk.Combobox(
            frame,
            values=[
                "Length",
                "Mass",
                "Temperature",
                "Area",
                "Volume",
                "Time",
                "Speed",
                "Data",
            ],
            state="readonly",
        )
        self.conv_type.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.conv_type.current(0)
        self.conv_type.bind("<<ComboboxSelected>>", self.update_conversion_units)

        # From unit
        ttk.Label(frame, text="From:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.from_unit = ttk.Combobox(frame, state="readonly")
        self.from_unit.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        # To unit
        ttk.Label(frame, text="To:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.to_unit = ttk.Combobox(frame, state="readonly")
        self.to_unit.grid(row=2, column=1, sticky="w", padx=5, pady=5)

        # Value input
        ttk.Label(frame, text="Value:").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.conv_value = ttk.Entry(frame, width=20)
        self.conv_value.grid(row=3, column=1, sticky="w", padx=5, pady=5)
        self.conv_value.insert(0, "1")

        # Convert button
        self.conv_btn = ttk.Button(frame, text="Convert", command=self.convert_units)
        self.conv_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Result
        ttk.Label(frame, text="Result:").grid(row=5, column=0, sticky="nw", padx=5, pady=5)
        self.conv_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=40, height=5)
        self.conv_result.grid(row=5, column=1, sticky="nsew", padx=5, pady=5)

        # Initialize unit lists
        self.unit_lists = {
            "Length": ["meters", "kilometers", "miles", "feet", "inches", "centimeters", "millimeters"],
            "Mass": ["grams", "kilograms", "pounds", "ounces", "tons"],
            "Temperature": ["Celsius", "Fahrenheit", "Kelvin"],
            "Area": ["sq meters", "sq km", "sq miles", "sq feet", "acres"],
            "Volume": ["liters", "milliliters", "gallons", "cubic meters", "cubic feet"],
            "Time": ["seconds", "minutes", "hours", "days", "weeks"],
            "Speed": ["m/s", "km/h", "mph", "knots"],
            "Data": ["bytes", "KB", "MB", "GB", "TB", "bits"],
        }
        self.conversion_factors = {
            # Base units: meters, grams, Kelvin, etc.
            "Length": {"meters": 1, "kilometers": 1000, "miles": 1609.344, "feet": 0.3048, "inches": 0.0254, "centimeters": 0.01, "millimeters": 0.001},
            "Mass": {"grams": 1, "kilograms": 1000, "pounds": 453.59237, "ounces": 28.349523125, "tons": 907184.74},
            "Temperature": {"Celsius": lambda c: c, "Fahrenheit": lambda f: (f-32)*5/9, "Kelvin": lambda k: k-273.15},
            # For others, use simple factor to base
            "Area": {"sq meters": 1, "sq km": 1e6, "sq miles": 2.58999e6, "sq feet": 0.092903, "acres": 4046.86},
            "Volume": {"liters": 1, "milliliters": 0.001, "gallons": 3.78541, "cubic meters": 1000, "cubic feet": 28.3168},
            "Time": {"seconds": 1, "minutes": 60, "hours": 3600, "days": 86400, "weeks": 604800},
            "Speed": {"m/s": 1, "km/h": 0.277778, "mph": 0.44704, "knots": 0.514444},
            "Data": {"bytes": 1, "KB": 1024, "MB": 1048576, "GB": 1073741824, "TB": 1099511627776, "bits": 0.125},
        }

        self.update_conversion_units()

    def update_conversion_units(self, event=None):
        ctype = self.conv_type.get()
        units = self.unit_lists[ctype]
        self.from_unit.config(values=units)
        self.to_unit.config(values=units)
        if units:
            self.from_unit.current(0)
            self.to_unit.current(1 if len(units) > 1 else 0)

    def convert_units(self):
        self.set_status("Converting units...")
        self.conv_result.delete(1.0, tk.END)
        try:
            ctype = self.conv_type.get()
            from_u = self.from_unit.get()
            to_u = self.to_unit.get()
            value = float(self.conv_value.get())

            if ctype == "Temperature":
                # Special handling
                if from_u == "Celsius" and to_u == "Fahrenheit":
                    result = value * 9/5 + 32
                elif from_u == "Celsius" and to_u == "Kelvin":
                    result = value + 273.15
                elif from_u == "Fahrenheit" and to_u == "Celsius":
                    result = (value - 32) * 5/9
                elif from_u == "Fahrenheit" and to_u == "Kelvin":
                    result = (value - 32) * 5/9 + 273.15
                elif from_u == "Kelvin" and to_u == "Celsius":
                    result = value - 273.15
                elif from_u == "Kelvin" and to_u == "Fahrenheit":
                    result = (value - 273.15) * 9/5 + 32
                else:
                    result = value  # same unit
            else:
                # Use base unit conversion
                factors = self.conversion_factors[ctype]
                base_value = value * factors[from_u]
                result = base_value / factors[to_u]

            self.conv_result.insert(tk.END, f"{value} {from_u} = {result} {to_u}")
            self.set_status("Conversion done.")
        except Exception as e:
            self.conv_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")

    # -------------------------------------------------------------------------
    # GCD/LCM Calculator Tab
    # -------------------------------------------------------------------------
    def create_gcd_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="GCD/LCM")
        self.tabs["gcd"] = frame

        frame.grid_columnconfigure(1, weight=1)

        # Numbers input
        ttk.Label(frame, text="Numbers (comma-separated):").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.gcd_numbers = ttk.Entry(frame, width=50)
        self.gcd_numbers.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.gcd_numbers.insert(0, "12, 18, 24")

        # Operation choice
        self.gcd_operation = tk.StringVar(value="GCD")
        ttk.Radiobutton(frame, text="GCD", variable=self.gcd_operation, value="GCD").grid(
            row=1, column=0, sticky="w", padx=5
        )
        ttk.Radiobutton(frame, text="LCM", variable=self.gcd_operation, value="LCM").grid(
            row=1, column=1, sticky="w", padx=5
        )

        # Compute button
        self.gcd_compute_btn = ttk.Button(
            frame, text="Compute", command=self.compute_gcd
        )
        self.gcd_compute_btn.grid(row=2, column=0, columnspan=2, pady=10)

        # Result display
        ttk.Label(frame, text="Result:").grid(row=3, column=0, sticky="nw", padx=5, pady=5)
        self.gcd_result = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=70, height=10)
        self.gcd_result.grid(row=3, column=1, sticky="nsew", padx=5, pady=5)

        frame.grid_rowconfigure(3, weight=1)

    def compute_gcd(self):
        self.set_status("Computing GCD/LCM...")
        self.gcd_result.delete(1.0, tk.END)
        try:
            numbers_str = self.gcd_numbers.get().strip()
            numbers = [int(x.strip()) for x in numbers_str.split(",")]
            if len(numbers) < 2:
                raise ValueError("At least two numbers required.")
            op = self.gcd_operation.get()
            if op == "GCD":
                from math import gcd
                result = reduce(gcd, numbers)
                self.gcd_result.insert(tk.END, f"GCD({', '.join(map(str, numbers))}) = {result}")
            else:  # LCM
                from math import gcd
                def lcm(a, b):
                    return a * b // gcd(a, b)
                result = reduce(lcm, numbers, 1)
                self.gcd_result.insert(tk.END, f"LCM({', '.join(map(str, numbers))}) = {result}")
            self.set_status("Done.")
        except Exception as e:
            self.gcd_result.insert(tk.END, f"Error: {e}")
            self.set_status("Error.")


# =============================================================================
# Main entry point
# =============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = MathToolsApp(root)
    root.mainloop()