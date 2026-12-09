"""لوحة عربية لإدارة الدخل والمصروفات مع حفظ محلي بصيغة JSON."""
import json
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = Path(__file__).with_name("transactions.json")
BG = "#f4f6fb"
NAVY = "#172554"
BLUE = "#4f46e5"
GREEN = "#059669"
RED = "#e11d48"
MUTED = "#64748b"


class BudgetDashboard:
    def __init__(self, root):
        self.root = root
        root.title("ميزانيتي | لوحة المصروفات الشخصية")
        root.geometry("1040x720")
        root.minsize(850, 620)
        root.configure(bg=BG)
        self.transactions = self.load_data()
        self.setup_style()
        self.build_ui()
        self.refresh()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Arial", 10), rowheight=32, background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#e9edf7", foreground=NAVY)
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", NAVY)])
        style.configure("TCombobox", padding=7, font=("Arial", 10))

    def build_ui(self):
        header = tk.Frame(self.root, bg=NAVY, padx=28, pady=22)
        header.pack(fill="x")
        tk.Label(header, text="ميزانيتي", font=("Arial", 24, "bold"), bg=NAVY, fg="white").pack(anchor="e")
        tk.Label(header, text="تابع دخلك ومصروفاتك بوضوح", font=("Arial", 11), bg=NAVY, fg="#c7d2fe").pack(anchor="e", pady=(4, 0))

        cards = tk.Frame(self.root, bg=BG, padx=22, pady=18)
        cards.pack(fill="x")
        self.card_values = {}
        for key, title, color in [("income", "إجمالي الدخل", GREEN), ("expense", "إجمالي المصروفات", RED), ("balance", "الرصيد الحالي", BLUE)]:
            card = tk.Frame(cards, bg="white", padx=18, pady=15, highlightthickness=1, highlightbackground="#e2e8f0")
            card.pack(side="right", fill="both", expand=True, padx=6)
            tk.Label(card, text=title, font=("Arial", 10), bg="white", fg=MUTED).pack(anchor="e")
            value = tk.Label(card, text="0.00", font=("Arial", 20, "bold"), bg="white", fg=color)
            value.pack(anchor="e", pady=(8, 0))
            self.card_values[key] = value

        body = tk.Frame(self.root, bg=BG, padx=28)
        body.pack(fill="both", expand=True)
        form = tk.Frame(body, bg="white", padx=18, pady=16, highlightthickness=1, highlightbackground="#e2e8f0")
        form.pack(fill="x", pady=(0, 14))
        tk.Label(form, text="إضافة حركة مالية", font=("Arial", 13, "bold"), bg="white", fg=NAVY).grid(row=0, column=0, columnspan=8, sticky="e", pady=(0, 10))

        self.kind = tk.StringVar(value="مصروف")
        self.amount = tk.StringVar()
        self.category = tk.StringVar(value="طعام")
        self.note = tk.StringVar()
        self.day = tk.StringVar(value=date.today().isoformat())
        self._field(form, "النوع", ttk.Combobox(form, textvariable=self.kind, values=["مصروف", "دخل"], state="readonly", width=12, justify="right"), 1)
        self._field(form, "المبلغ", ttk.Entry(form, textvariable=self.amount, width=14, justify="right"), 3)
        self._field(form, "التصنيف", ttk.Combobox(form, textvariable=self.category, values=["طعام", "مواصلات", "منزل", "تعليم", "ترفيه", "صحة", "راتب", "أخرى"], state="readonly", width=14, justify="right"), 5)
        self._field(form, "التاريخ", ttk.Entry(form, textvariable=self.day, width=13, justify="right"), 7)
        self._field(form, "ملاحظة", ttk.Entry(form, textvariable=self.note, width=26, justify="right"), 9)
        tk.Button(form, text="＋ إضافة", command=self.add_transaction, bg=BLUE, fg="white", activebackground="#4338ca", activeforeground="white", relief="flat", font=("Arial", 10, "bold"), padx=14, pady=8, cursor="hand2").grid(row=1, column=11, rowspan=2, padx=(10, 0))
        for col in range(12):
            form.grid_columnconfigure(col, weight=1 if col in (2, 4, 6, 8, 10) else 0)

        table_box = tk.Frame(body, bg="white", padx=14, pady=12, highlightthickness=1, highlightbackground="#e2e8f0")
        table_box.pack(fill="both", expand=True)
        toolbar = tk.Frame(table_box, bg="white")
        toolbar.pack(fill="x", pady=(0, 8))
        tk.Label(toolbar, text="سجل الحركات", font=("Arial", 13, "bold"), bg="white", fg=NAVY).pack(side="right")
        tk.Button(toolbar, text="حذف المحدد", command=self.delete_selected, bg="#fff1f2", fg=RED, relief="flat", padx=10, pady=5, cursor="hand2").pack(side="left")
        cols = ("date", "note", "category", "amount", "kind")
        self.table = ttk.Treeview(table_box, columns=cols, show="headings", selectmode="browse")
        for col, title, width in [("date", "التاريخ", 125), ("note", "الملاحظة", 280), ("category", "التصنيف", 150), ("amount", "المبلغ", 140), ("kind", "النوع", 115)]:
            self.table.heading(col, text=title, anchor="center")
            self.table.column(col, width=width, anchor="center")
        self.table.tag_configure("income", foreground=GREEN)
        self.table.tag_configure("expense", foreground=RED)
        self.table.pack(fill="both", expand=True)
        tk.Label(self.root, text="تُحفظ البيانات محليًا على هذا الجهاز.", font=("Arial", 9), bg=BG, fg=MUTED).pack(pady=(7, 10))

    @staticmethod
    def _field(parent, label, widget, column):
        tk.Label(parent, text=label, bg="white", fg=MUTED, font=("Arial", 9)).grid(row=1, column=column, sticky="e", padx=(4, 4))
        widget.grid(row=2, column=column, sticky="ew", padx=(4, 4), pady=(5, 0))

    def load_data(self):
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return []

    def save_data(self):
        DATA_FILE.write_text(json.dumps(self.transactions, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_transaction(self):
        try:
            amount = float(self.amount.get().strip().replace(",", "."))
            if amount <= 0:
                raise ValueError
            date.fromisoformat(self.day.get().strip())
        except ValueError:
            messagebox.showerror("تحقق من البيانات", "أدخل مبلغًا موجبًا وتاريخًا بصيغة YYYY-MM-DD.")
            return
        record = {"id": str(__import__("uuid").uuid4()), "kind": self.kind.get(), "amount": amount,
                  "category": self.category.get(), "note": self.note.get().strip() or "—", "date": self.day.get().strip()}
        self.transactions.append(record)
        try:
            self.save_data()
        except OSError as error:
            self.transactions.pop()
            messagebox.showerror("تعذر الحفظ", f"لم يتم حفظ السجل: {error}")
            return
        self.amount.set("")
        self.note.set("")
        self.refresh()

    def delete_selected(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo("حذف سجل", "حدد حركة من الجدول أولاً.")
            return
        record_id = selection[0]
        self.transactions = [item for item in self.transactions if item["id"] != record_id]
        try:
            self.save_data()
        except OSError as error:
            messagebox.showerror("تعذر الحفظ", str(error))
        self.refresh()

    def refresh(self):
        income = sum(item["amount"] for item in self.transactions if item["kind"] == "دخل")
        expenses = sum(item["amount"] for item in self.transactions if item["kind"] == "مصروف")
        self.card_values["income"].config(text=f"{income:,.2f}")
        self.card_values["expense"].config(text=f"{expenses:,.2f}")
        self.card_values["balance"].config(text=f"{income - expenses:,.2f}")
        for item in self.table.get_children():
            self.table.delete(item)
        for record in sorted(self.transactions, key=lambda row: (row.get("date", ""), row.get("id", "")), reverse=True):
            kind = record.get("kind", "مصروف")
            self.table.insert("", "end", iid=record["id"], values=(record.get("date", ""), record.get("note", ""), record.get("category", ""), f"{record.get('amount', 0):,.2f}", kind), tags=("income" if kind == "دخل" else "expense",))


if __name__ == "__main__":
    root = tk.Tk()
    BudgetDashboard(root)
    root.mainloop()
