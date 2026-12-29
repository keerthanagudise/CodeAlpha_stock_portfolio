import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "portfolio.db"

# Sample prices for demonstration only. Update these values when needed.
SAMPLE_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "GOOGL": 140.00,
    "MSFT": 420.00,
    "AMZN": 185.00,
    "NVDA": 135.00,
    "META": 590.00,
}


class PortfolioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stock Portfolio Tracker")
        self.root.geometry("1120x720")
        self.root.minsize(900, 620)
        self.root.configure(bg="#f3f6fb")

        self.conn = sqlite3.connect(DB_NAME)
        self.create_table()
        self.setup_style()
        self.build_ui()
        self.refresh_data()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                purchase_price REAL NOT NULL,
                current_price REAL NOT NULL
            )
        """)
        self.conn.commit()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#e8edf5")
        style.map("Treeview", background=[("selected", "#dbeafe")],
                  foreground=[("selected", "#172554")])

    def build_ui(self):
        header = tk.Frame(self.root, bg="#14213d", padx=24, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="Stock Portfolio Tracker", bg="#14213d",
                 fg="white", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="Track your holdings, investment and profit or loss",
                 bg="#14213d", fg="#cbd5e1", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 0))

        body = tk.Frame(self.root, bg="#f3f6fb", padx=22, pady=18)
        body.pack(fill="both", expand=True)

        cards = tk.Frame(body, bg="#f3f6fb")
        cards.pack(fill="x", pady=(0, 16))
        self.total_value_var = tk.StringVar(value="$0.00")
        self.invested_var = tk.StringVar(value="$0.00")
        self.pl_var = tk.StringVar(value="$0.00")
        self.holdings_var = tk.StringVar(value="0")

        self.make_card(cards, "CURRENT PORTFOLIO VALUE", self.total_value_var, "#e8f1ff")
        self.make_card(cards, "TOTAL INVESTED", self.invested_var, "#eaf7ef")
        self.make_card(cards, "PROFIT / LOSS", self.pl_var, "#fff4e5")
        self.make_card(cards, "NUMBER OF HOLDINGS", self.holdings_var, "#f1eaff")

        content = tk.Frame(body, bg="#f3f6fb")
        content.pack(fill="both", expand=True)

        form = tk.LabelFrame(content, text=" Add / Update Holding ",
                             bg="white", fg="#14213d", font=("Segoe UI", 11, "bold"),
                             padx=14, pady=12)
        form.pack(side="left", fill="y", padx=(0, 14))

        self.symbol_var = tk.StringVar()
        self.quantity_var = tk.StringVar()
        self.purchase_var = tk.StringVar()
        self.current_var = tk.StringVar()

        self.add_field(form, "Stock symbol", self.symbol_var)
        self.add_field(form, "Quantity", self.quantity_var)
        self.add_field(form, "Purchase price ($)", self.purchase_var)
        self.add_field(form, "Current price ($)", self.current_var)

        tk.Label(form, text="Sample symbols: " + ", ".join(SAMPLE_PRICES.keys()),
                 bg="white", fg="#64748b", wraplength=205,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 12))

        tk.Button(form, text="Use sample current price", command=self.fill_sample_price,
                  bg="#e8edf5", fg="#14213d", relief="flat",
                  padx=8, pady=7, cursor="hand2").pack(fill="x", pady=3)
        tk.Button(form, text="Add holding", command=self.add_holding,
                  bg="#2563eb", fg="white", relief="flat",
                  padx=8, pady=9, cursor="hand2").pack(fill="x", pady=3)
        tk.Button(form, text="Update selected", command=self.update_holding,
                  bg="#0f766e", fg="white", relief="flat",
                  padx=8, pady=9, cursor="hand2").pack(fill="x", pady=3)
        tk.Button(form, text="Delete selected", command=self.delete_holding,
                  bg="#dc2626", fg="white", relief="flat",
                  padx=8, pady=9, cursor="hand2").pack(fill="x", pady=3)
        tk.Button(form, text="Clear form", command=self.clear_form,
                  bg="#e8edf5", fg="#14213d", relief="flat",
                  padx=8, pady=7, cursor="hand2").pack(fill="x", pady=3)

        right = tk.Frame(content, bg="#f3f6fb")
        right.pack(side="left", fill="both", expand=True)

        table_frame = tk.LabelFrame(right, text=" Portfolio Holdings ",
                                    bg="white", fg="#14213d",
                                    font=("Segoe UI", 11, "bold"), padx=10, pady=10)
        table_frame.pack(fill="both", expand=True)

        columns = ("symbol", "quantity", "purchase", "current", "invested", "value", "pl")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = {
            "symbol": "Symbol", "quantity": "Quantity",
            "purchase": "Purchase ($)", "current": "Current ($)",
            "invested": "Invested ($)", "value": "Current Value ($)",
            "pl": "Profit / Loss ($)"
        }
        widths = {"symbol": 75, "quantity": 70, "purchase": 100, "current": 100,
                  "invested": 105, "value": 120, "pl": 115}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.status_var = tk.StringVar(value="Ready")
        tk.Label(body, textvariable=self.status_var, bg="#f3f6fb",
                 fg="#64748b", font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 0))

        note = ("Demo note: prices are sample values, not live market data. "
                "This app is for learning and portfolio tracking practice.")
        tk.Label(body, text=note, bg="#f3f6fb", fg="#64748b",
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(4, 0))

    def make_card(self, parent, title, variable, color):
        card = tk.Frame(parent, bg=color, padx=16, pady=13,
                        highlightthickness=1, highlightbackground="#e2e8f0")
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(card, text=title, bg=color, fg="#475569",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(card, textvariable=variable, bg=color, fg="#14213d",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(6, 0))

    def add_field(self, parent, label, variable):
        tk.Label(parent, text=label, bg="white", fg="#334155",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(7, 3))
        entry = ttk.Entry(parent, textvariable=variable, width=27)
        entry.pack(fill="x", ipady=5)

    def fill_sample_price(self):
        symbol = self.symbol_var.get().strip().upper()
        if symbol in SAMPLE_PRICES:
            self.current_var.set(f"{SAMPLE_PRICES[symbol]:.2f}")
        else:
            messagebox.showinfo("Sample price", "Enter one of the listed sample symbols first.")

    def get_form_values(self):
        symbol = self.symbol_var.get().strip().upper()
        if not symbol or not symbol.isalpha():
            raise ValueError("Enter a valid stock symbol using letters only.")
        try:
            quantity = int(self.quantity_var.get())
            purchase = float(self.purchase_var.get())
            current = float(self.current_var.get())
        except ValueError:
            raise ValueError("Quantity must be a whole number and prices must be numbers.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if purchase < 0 or current < 0:
            raise ValueError("Prices cannot be negative.")
        return symbol, quantity, purchase, current

    def add_holding(self):
        try:
            values = self.get_form_values()
            self.conn.execute(
                "INSERT INTO holdings (symbol, quantity, purchase_price, current_price) VALUES (?, ?, ?, ?)",
                values
            )
            self.conn.commit()
            self.refresh_data()
            self.clear_form()
            self.status_var.set("Holding added successfully.")
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error))

    def selected_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select holding", "Please select a holding from the table first.")
            return None
        return int(selected[0])

    def update_holding(self):
        holding_id = self.selected_id()
        if holding_id is None:
            return
        try:
            values = self.get_form_values()
            self.conn.execute("""
                UPDATE holdings
                SET symbol=?, quantity=?, purchase_price=?, current_price=?
                WHERE id=?
            """, (*values, holding_id))
            self.conn.commit()
            self.refresh_data()
            self.clear_form()
            self.status_var.set("Selected holding updated.")
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error))

    def delete_holding(self):
        holding_id = self.selected_id()
        if holding_id is None:
            return
        if messagebox.askyesno("Confirm delete", "Delete the selected holding?"):
            self.conn.execute("DELETE FROM holdings WHERE id=?", (holding_id,))
            self.conn.commit()
            self.refresh_data()
            self.clear_form()
            self.status_var.set("Selected holding deleted.")

    def on_select(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        holding_id = int(selected[0])
        row = self.conn.execute(
            "SELECT symbol, quantity, purchase_price, current_price FROM holdings WHERE id=?",
            (holding_id,)
        ).fetchone()
        if row:
            self.symbol_var.set(row[0])
            self.quantity_var.set(str(row[1]))
            self.purchase_var.set(f"{row[2]:.2f}")
            self.current_var.set(f"{row[3]:.2f}")

    def clear_form(self):
        self.symbol_var.set("")
        self.quantity_var.set("")
        self.purchase_var.set("")
        self.current_var.set("")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def refresh_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = self.conn.execute("""
            SELECT id, symbol, quantity, purchase_price, current_price
            FROM holdings ORDER BY symbol
        """).fetchall()

        total_invested = 0.0
        total_value = 0.0
        for holding_id, symbol, quantity, purchase, current in rows:
            invested = quantity * purchase
            value = quantity * current
            profit_loss = value - invested
            total_invested += invested
            total_value += value
            self.tree.insert("", "end", iid=str(holding_id), values=(
                symbol, quantity, f"{purchase:.2f}", f"{current:.2f}",
                f"{invested:.2f}", f"{value:.2f}", f"{profit_loss:+.2f}"
            ))

        self.total_value_var.set(f"${total_value:,.2f}")
        self.invested_var.set(f"${total_invested:,.2f}")
        self.pl_var.set(f"${total_value - total_invested:+,.2f}")
        self.holdings_var.set(str(len(rows)))

    def on_close(self):
        self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = PortfolioApp(root)
    root.mainloop()
