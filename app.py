import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from database import Database


class FinanceApp:
    """Tkinter UI that ties together SQLite storage, analytics, and visualization."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Data Analytics with SQLite + Tkinter")
        self.db = Database()

        self._build_styles()
        self._build_layout()
        self.refresh_table()
        self.refresh_analytics()

    def _build_styles(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TButton", padding=6)
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))

    def _build_layout(self) -> None:
        self.root.geometry("1100x640")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        form_frame = ttk.Frame(self.root, padding=12)
        form_frame.grid(row=0, column=0, sticky="ew")
        form_frame.columnconfigure(6, weight=1)

        today = date.today().isoformat()
        ttk.Label(form_frame, text="Date (YYYY-MM-DD)").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar(value=today)
        ttk.Entry(form_frame, textvariable=self.date_var, width=15).grid(row=1, column=0, padx=(0, 10))

        ttk.Label(form_frame, text="Category").grid(row=0, column=1, sticky="w")
        self.category_var = tk.StringVar(value="Utilities")
        ttk.Entry(form_frame, textvariable=self.category_var, width=18).grid(row=1, column=1, padx=(0, 10))

        ttk.Label(form_frame, text="Amount").grid(row=0, column=2, sticky="w")
        self.amount_var = tk.StringVar(value="120.50")
        ttk.Entry(form_frame, textvariable=self.amount_var, width=12).grid(row=1, column=2, padx=(0, 10))

        ttk.Label(form_frame, text="Note").grid(row=0, column=3, sticky="w")
        self.note_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.note_var, width=30).grid(row=1, column=3, padx=(0, 10))

        ttk.Button(form_frame, text="Add Transaction", command=self.add_transaction).grid(row=1, column=4, padx=6)
        ttk.Button(form_frame, text="Load Sample Data", command=self.load_sample_data).grid(row=1, column=5, padx=6)
        ttk.Button(form_frame, text="Clear All", command=self.clear_all).grid(row=1, column=6, padx=6, sticky="e")

        content = ttk.Frame(self.root, padding=12)
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(1, weight=1)

        ttk.Label(content, text="Transactions", style="Header.TLabel").grid(row=0, column=0, sticky="w")

        table_frame = ttk.Frame(content)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        columns = ("date", "category", "amount", "note")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        for col, width in zip(columns, (110, 140, 80, 280)):
            self.tree.heading(col, text=col.title())
            self.tree.column(col, width=width, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)  # correct wiring
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Analytics area
        analytics_frame = ttk.Frame(content)
        analytics_frame.grid(row=1, column=1, sticky="nsew")
        analytics_frame.columnconfigure(0, weight=1)
        analytics_frame.rowconfigure(1, weight=1)

        ttk.Label(analytics_frame, text="Analytics", style="Header.TLabel").grid(row=0, column=0, sticky="w")

        self.stats_var = tk.StringVar(value="No data yet.")
        ttk.Label(analytics_frame, textvariable=self.stats_var).grid(row=0, column=0, sticky="e")

        charts = ttk.Frame(analytics_frame)
        charts.grid(row=1, column=0, sticky="nsew", pady=8)
        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)

        self.cat_canvas = tk.Canvas(
            charts, width=320, height=240, bg="white", highlightthickness=1, highlightbackground="#d0d0d0"
        )
        self.cat_canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.month_canvas = tk.Canvas(
            charts, width=320, height=240, bg="white", highlightthickness=1, highlightbackground="#d0d0d0"
        )
        self.month_canvas.grid(row=0, column=1, sticky="nsew")

        ttk.Button(analytics_frame, text="Refresh Analytics", command=self.refresh_analytics).grid(
            row=2, column=0, sticky="e"
        )

    def add_transaction(self) -> None:
        date_str = self.date_var.get().strip()
        category = self.category_var.get().strip()
        note = self.note_var.get().strip()

        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Invalid amount", "Amount must be a number.")
            return

        if not date_str or not category:
            messagebox.showerror("Missing fields", "Please provide date and category.")
            return

        try:
            self.db.add_transaction(date_str, category, amount, note)
            self.refresh_table()
            self.refresh_analytics()
            self.note_var.set("")
        except Exception as exc:  # pragma: no cover - UI path
            messagebox.showerror("Database error", str(exc))

    def refresh_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in self.db.fetch_transactions():
            self.tree.insert("", tk.END, values=(row["date"], row["category"], f"{row['amount']:.2f}", row["note"]))

    def refresh_analytics(self) -> None:
        stats = self.db.summary_stats()
        self.stats_var.set(
            f"Count: {stats['count']}   Total: {stats['total']:.2f}   Average: {stats['avg_amount']:.2f}"
        )

        cat_data = self.db.totals_by_category()
        month_data = self.db.totals_by_month()
        self.draw_bar_chart(self.cat_canvas, cat_data, "Totals by Category")
        self.draw_line_chart(self.month_canvas, month_data, "Totals by Month")

    def draw_bar_chart(self, canvas: tk.Canvas, data, title: str) -> None:
        canvas.update_idletasks()
        canvas.delete("all")
        width = max(canvas.winfo_width(), int(canvas["width"]), 200)
        height = max(canvas.winfo_height(), int(canvas["height"]), 160)
        margin = 30

        canvas.create_text(width // 2, 16, text=title, font=("Segoe UI", 10, "bold"))

        if not data:
            canvas.create_text(width // 2, height // 2, text="No data", fill="#666")
            return

        values = [total for _, total in data]
        max_value = max(values) or 1
        bar_area_height = height - margin * 2
        bar_area_width = width - margin * 2
        bar_width = bar_area_width / max(len(values), 1)

        # axes
        canvas.create_line(margin, margin, margin, height - margin, fill="#444")
        canvas.create_line(margin, height - margin, width - margin, height - margin, fill="#444")

        for idx, (label, total) in enumerate(data):
            x0 = margin + idx * bar_width + 6
            x1 = margin + (idx + 1) * bar_width - 6
            bar_height = (total / max_value) * (bar_area_height - 10)
            y0 = height - margin - bar_height
            y1 = height - margin
            canvas.create_rectangle(x0, y0, x1, y1, fill="#4e79a7", outline="#3d5f86")
            canvas.create_text((x0 + x1) / 2, y0 - 10, text=f"{total:.0f}", font=("Segoe UI", 8))
            label_text = label[:12]
            if bar_width < 40:
                # Rotate labels when bars are narrow to avoid overlap
                canvas.create_text(
                    (x0 + x1) / 2,
                    height - margin + 18,
                    text=label_text,
                    font=("Segoe UI", 8),
                    angle=45,
                    anchor="w",
                )
            else:
                canvas.create_text((x0 + x1) / 2, height - margin + 12, text=label_text, font=("Segoe UI", 8))

    def draw_line_chart(self, canvas: tk.Canvas, data, title: str) -> None:
        canvas.update_idletasks()
        canvas.delete("all")
        width = max(canvas.winfo_width(), int(canvas["width"]), 200)
        height = max(canvas.winfo_height(), int(canvas["height"]), 160)
        margin = 30

        canvas.create_text(width // 2, 16, text=title, font=("Segoe UI", 10, "bold"))

        if not data:
            canvas.create_text(width // 2, height // 2, text="No data", fill="#666")
            return

        values = [total for _, total in data]
        max_value = max(values) or 1
        x_step = (width - margin * 2) / max(len(values) - 1, 1)
        y_scale = (height - margin * 2 - 10) / max_value

        points = []
        for idx, (label, total) in enumerate(data):
            x = margin + idx * x_step
            y = height - margin - total * y_scale
            points.append((x, y, label, total))

        # axes
        canvas.create_line(margin, margin, margin, height - margin, fill="#444")
        canvas.create_line(margin, height - margin, width - margin, height - margin, fill="#444")

        # line
        for i in range(len(points) - 1):
            canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill="#f28e2b", width=2)

        for x, y, label, total in points:
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#f28e2b", outline="#c76c0f")
            canvas.create_text(x, y - 10, text=f"{total:.0f}", font=("Segoe UI", 8))
            canvas.create_text(x, height - margin + 12, text=label, font=("Segoe UI", 8), angle=0)

    def clear_all(self) -> None:
        if messagebox.askyesno("Confirm", "Delete all transactions?"):
            self.db.delete_all()
            self.refresh_table()
            self.refresh_analytics()

    def load_sample_data(self) -> None:
        sample = [
            ("2026-01-05", "Groceries", 82.10, "Weekend veggies"),
            ("2026-01-11", "Utilities", 120.50, "Electricity"),
            ("2026-01-15", "Rent", 950.00, "January rent"),
            ("2026-02-02", "Transport", 45.25, "Metro card"),
            ("2026-02-09", "Entertainment", 60.00, "Movies"),
            ("2026-02-19", "Groceries", 93.40, "Monthly stock-up"),
            ("2026-03-03", "Utilities", 118.75, "Electricity"),
            ("2026-03-07", "Health", 55.00, "Pharmacy"),
            ("2026-03-14", "Rent", 950.00, "March rent"),
            ("2026-03-18", "Dining", 35.60, "Dinner out"),
        ]
        self.db.add_many(sample)
        self.refresh_table()
        self.refresh_analytics()
        messagebox.showinfo("Data added", "Inserted 10 sample rows.")


def main() -> None:
    root = tk.Tk()
    FinanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
