"""Main application window: sidebar navigation, group selector and page host."""

import tkinter as tk
from tkinter import ttk

from groups import get_all_groups

from . import theme
from .helpers import guarded
from .pages.groups_page import GroupsPage
from .pages.expenses_page import ExpensesPage
from .pages.balances_page import BalancesPage
from .pages.settlements_page import SettlementsPage
from .pages.reports_page import ReportsPage

NAV_ITEMS = (
    ("groups", "Groups & Members", GroupsPage),
    ("expenses", "Expenses", ExpensesPage),
    ("balances", "Balances", BalancesPage),
    ("settlements", "Settlements", SettlementsPage),
    ("reports", "Reports", ReportsPage),
)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hisaab Project")
        self.geometry("1340x760")
        self.minsize(1180, 660)
        theme.apply_theme(self)

        self.groups = []          # list of dicts from get_all_groups()
        self.group_id = None
        self.group_name = None
        self.pages = {}
        self.nav_labels = {}
        self.current_page = None

        self._build_sidebar()
        self._build_main()
        self.reload_groups()
        self.show_page("groups")
        self.after(50, self._dark_title_bar)

    def _dark_title_bar(self):
        """Windows 10/11: use the dark title bar. Harmless on other systems."""
        try:
            import ctypes
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            value = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(value), ctypes.sizeof(value))
        except Exception:
            pass

    # ------------------------------------------------------------ layout --
    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=theme.SIDEBAR, width=240)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=theme.SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(28, 30))
        logo = tk.Canvas(brand, width=42, height=42, bg=theme.SIDEBAR,
                         highlightthickness=0, bd=0)
        logo.pack(side="left")
        logo.create_polygon(theme.rounded_points(1, 1, 41, 41, 12), smooth=True,
                            fill=theme.ACCENT, outline=theme.ACCENT)
        logo.create_text(21, 21, text="₹", fill=theme.ON_ACCENT,
                         font=theme.font(17, "bold"))
        names = tk.Frame(brand, bg=theme.SIDEBAR)
        names.pack(side="left", padx=(12, 0))
        tk.Label(names, text="Hisaab", bg=theme.SIDEBAR, fg="white",
                 font=theme.font(17, "bold")).pack(anchor="w")
        tk.Label(names, text="PROJECT", bg=theme.SIDEBAR, fg=theme.ACCENT,
                 font=theme.font(8, "bold")).pack(anchor="w")

        tk.Label(sidebar, text="MENU", bg=theme.SIDEBAR, fg=theme.SIDEBAR_TEXT,
                 font=theme.font(8, "bold"), anchor="w").pack(
            fill="x", padx=24, pady=(0, 8))

        for key, label, _cls in NAV_ITEMS:
            row = tk.Frame(sidebar, bg=theme.SIDEBAR, cursor="hand2")
            row.pack(fill="x", pady=1, padx=10)
            bar = tk.Frame(row, bg=theme.SIDEBAR, width=3)
            bar.pack(side="left", fill="y", pady=8)
            text = tk.Label(row, text=label, bg=theme.SIDEBAR,
                            fg=theme.SIDEBAR_TEXT, anchor="w",
                            font=theme.font(11), padx=14, pady=11)
            text.pack(side="left", fill="x", expand=True)
            for widget in (row, text):
                widget.bind("<Button-1>", lambda _e, k=key: self.show_page(k))
                widget.bind("<Enter>", lambda _e, k=key: self._hover(k, True))
                widget.bind("<Leave>", lambda _e, k=key: self._hover(k, False))
            self.nav_labels[key] = (row, bar, text)

    def _build_main(self):
        main = ttk.Frame(self)
        main.pack(side="left", fill="both", expand=True)

        topbar = ttk.Frame(main, style="Header.TFrame", padding=(30, 14))
        topbar.pack(fill="x")
        ttk.Label(topbar, text="ACTIVE GROUP", style="Field.TLabel").pack(
            side="left", padx=(0, 12))
        self.group_combo = ttk.Combobox(topbar, state="readonly", width=34)
        self.group_combo.pack(side="left")
        self.group_combo.bind("<<ComboboxSelected>>", self._on_group_chosen)

        separator = tk.Frame(main, bg=theme.BORDER, height=1)
        separator.pack(fill="x")

        self.host = ttk.Frame(main, padding=(30, 24, 30, 20))
        self.host.pack(fill="both", expand=True)

        for key, _label, cls in NAV_ITEMS:
            page = cls(self.host, self)
            self.pages[key] = page

    # -------------------------------------------------------- navigation --
    def _hover(self, key, inside):
        if key == self.current_page:
            return
        row, bar, text = self.nav_labels[key]
        colour = theme.SIDEBAR_HOVER if inside else theme.SIDEBAR
        for widget in (row, text):
            widget.configure(bg=colour)

    def _style_nav(self):
        for key, (row, bar, text) in self.nav_labels.items():
            active = key == self.current_page
            background = theme.SIDEBAR_ACTIVE if active else theme.SIDEBAR
            row.configure(bg=background)
            text.configure(bg=background,
                           fg="white" if active else theme.SIDEBAR_TEXT,
                           font=theme.font(11, "bold" if active else "normal"))
            bar.configure(bg=theme.ACCENT if active else background)

    def show_page(self, key):
        if self.current_page:
            self.pages[self.current_page].pack_forget()
        self.current_page = key
        self.pages[key].pack(fill="both", expand=True)
        self._style_nav()
        self.pages[key].show()

    # ------------------------------------------------------------ groups --
    @guarded
    def reload_groups(self, select_id=None):
        """Re-read groups from the database and refresh the selector."""
        self.groups = get_all_groups()
        names = [g["Group_Name"] for g in self.groups]
        self.group_combo.configure(values=names)

        wanted = select_id if select_id is not None else self.group_id
        index = next((i for i, g in enumerate(self.groups)
                      if g["Group_Id"] == wanted), None)
        if index is None and self.groups:
            index = 0

        if index is None:
            self.group_id = None
            self.group_name = None
            self.group_combo.set("")
        else:
            self.group_combo.current(index)
            self.group_id = self.groups[index]["Group_Id"]
            self.group_name = self.groups[index]["Group_Name"]

    def select_group(self, group_id):
        """Make a group active (used by the Groups page and the combobox)."""
        self.reload_groups(select_id=group_id)
        if self.current_page:
            self.pages[self.current_page].show()

    def _on_group_chosen(self, _event):
        index = self.group_combo.current()
        if 0 <= index < len(self.groups):
            self.select_group(self.groups[index]["Group_Id"])
