"""Colours, fonts and ttk styling for Hisaab Project (dark, emerald accent)."""

import tkinter as tk
from tkinter import ttk, font as tkfont

# ---- palette -------------------------------------------------------------
BG = "#0E1016"             # page background
SIDEBAR = "#0A0C11"
SIDEBAR_HOVER = "#131723"
SIDEBAR_ACTIVE = "#1A1F2D"
SIDEBAR_TEXT = "#8A92A6"
CARD = "#161922"           # card surface
ELEVATED = "#1F2330"       # headings, soft buttons
INPUT = "#0F1219"          # entry / combobox background
BORDER = "#262B38"
TEXT = "#E6E8EF"
MUTED = "#8A92A6"
ACCENT = "#10B981"
ACCENT_DARK = "#047857"
ACCENT_HOVER = "#34D399"
ACCENT_SOFT = "#13302A"
ON_ACCENT = "#04120D"
ROW_ALT = "#1A1E29"
SUCCESS = "#34D399"
DANGER = "#F87171"

_PREFERRED_FONTS = (
    "Segoe UI Variable Text", "Segoe UI", "SF Pro Text", "Helvetica Neue",
    "Inter", "Roboto", "Noto Sans", "DejaVu Sans", "Arial",
)

FAMILY = "TkDefaultFont"


def _pick_family(root):
    available = set(tkfont.families(root))
    for name in _PREFERRED_FONTS:
        if name in available:
            return name
    return tkfont.nametofont("TkDefaultFont").actual("family")


def font(size=10, weight="normal"):
    return (FAMILY, size, weight)


def rounded_points(x1, y1, x2, y2, r):
    """Polygon points (for create_polygon(smooth=True)) of a rounded rectangle."""
    return [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]


def apply_theme(root: tk.Tk):
    """Configure ttk styles. Call once after the root window exists."""
    global FAMILY
    FAMILY = _pick_family(root)

    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        try:
            tkfont.nametofont(name).configure(family=FAMILY, size=10)
        except tk.TclError:
            pass

    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=BG, foreground=TEXT, font=font(10),
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    troughcolor=CARD, focuscolor=CARD, insertcolor=TEXT)

    # frames
    style.configure("TFrame", background=BG)
    style.configure("CardShell.TFrame", background=BG)
    style.configure("Plain.TFrame", background=CARD)
    style.configure("Header.TFrame", background=CARD)

    # labels
    style.configure("TLabel", background=BG, foreground=TEXT)
    style.configure("Card.TLabel", background=CARD, foreground=TEXT)
    style.configure("Muted.TLabel", background=CARD, foreground=MUTED,
                    font=font(9))
    style.configure("Page.TLabel", background=BG, foreground=TEXT,
                    font=font(22, "bold"))
    style.configure("PageSub.TLabel", background=BG, foreground=MUTED,
                    font=font(10))
    style.configure("CardTitle.TLabel", background=CARD, foreground=TEXT,
                    font=font(12, "bold"))
    style.configure("Field.TLabel", background=CARD, foreground=MUTED,
                    font=font(8, "bold"))
    style.configure("StatValue.TLabel", background=CARD, foreground=ACCENT_HOVER,
                    font=font(24, "bold"))
    style.configure("StatTitle.TLabel", background=CARD, foreground=MUTED,
                    font=font(8, "bold"))
    style.configure("Hint.TLabel", background=CARD, foreground=ACCENT_HOVER,
                    font=font(9, "bold"))
    style.configure("Empty.TLabel", background=BG, foreground=MUTED,
                    font=font(13))

    # buttons
    flat = dict(borderwidth=0, relief="flat", focusthickness=0)
    style.configure("Accent.TButton", background=ACCENT, foreground=ON_ACCENT,
                    font=font(10, "bold"), padding=(18, 9),
                    bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT,
                    focuscolor=ACCENT, **flat)
    style.map("Accent.TButton",
              background=[("pressed", ACCENT_DARK), ("active", ACCENT_HOVER)],
              bordercolor=[("pressed", ACCENT_DARK), ("active", ACCENT_HOVER)],
              lightcolor=[("pressed", ACCENT_DARK), ("active", ACCENT_HOVER)],
              darkcolor=[("pressed", ACCENT_DARK), ("active", ACCENT_HOVER)])
    style.configure("Soft.TButton", background=ELEVATED, foreground=TEXT,
                    font=font(10, "bold"), padding=(16, 9),
                    bordercolor=ELEVATED, lightcolor=ELEVATED,
                    darkcolor=ELEVATED, focuscolor=ELEVATED, **flat)
    style.map("Soft.TButton",
              background=[("pressed", BORDER), ("active", "#2A2F3E")],
              bordercolor=[("pressed", BORDER), ("active", "#2A2F3E")],
              lightcolor=[("pressed", BORDER), ("active", "#2A2F3E")],
              darkcolor=[("pressed", BORDER), ("active", "#2A2F3E")])

    # inputs
    style.configure("TEntry", fieldbackground=INPUT, foreground=TEXT,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    insertcolor=TEXT, padding=7)
    style.map("TEntry",
              bordercolor=[("focus", ACCENT)],
              lightcolor=[("focus", ACCENT)], darkcolor=[("focus", ACCENT)],
              fieldbackground=[("disabled", CARD)],
              foreground=[("disabled", MUTED)])
    style.configure("TCombobox", fieldbackground=INPUT, background=ELEVATED,
                    foreground=TEXT, arrowcolor=MUTED, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER, padding=7,
                    arrowsize=14, selectbackground=INPUT,
                    selectforeground=TEXT)
    style.map("TCombobox",
              fieldbackground=[("readonly", INPUT), ("disabled", CARD)],
              foreground=[("readonly", TEXT), ("disabled", MUTED)],
              selectbackground=[("readonly", INPUT)],
              selectforeground=[("readonly", TEXT)],
              background=[("active", "#2A2F3E"), ("readonly", ELEVATED)],
              arrowcolor=[("active", TEXT)],
              bordercolor=[("focus", ACCENT)],
              lightcolor=[("focus", ACCENT)], darkcolor=[("focus", ACCENT)])
    root.option_add("*TCombobox*Listbox.font", font(10))
    root.option_add("*TCombobox*Listbox.background", ELEVATED)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_DARK)
    root.option_add("*TCombobox*Listbox.selectForeground", "white")
    root.option_add("*TCombobox*Listbox.borderWidth", 0)

    for name in ("Card.TCheckbutton", "Card.TRadiobutton"):
        style.configure(name, background=CARD, foreground=TEXT,
                        focuscolor=CARD, indicatorbackground=INPUT,
                        indicatorforeground=ON_ACCENT,
                        upperbordercolor=BORDER, lowerbordercolor=BORDER,
                        indicatorcolor=INPUT, padding=(0, 2))
        style.map(name,
                  background=[("active", CARD)],
                  foreground=[("disabled", MUTED)],
                  indicatorbackground=[("selected", ACCENT), ("!selected", INPUT)],
                  indicatorcolor=[("selected", ACCENT), ("!selected", INPUT)],
                  upperbordercolor=[("selected", ACCENT), ("!selected", "#5A6278")],
                  lowerbordercolor=[("selected", ACCENT), ("!selected", "#5A6278")])

    style.configure("TSeparator", background=BORDER)

    # tables
    style.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=34, borderwidth=0,
                    font=font(10))
    style.configure("Treeview.Heading", background=ELEVATED,
                    foreground=MUTED, font=font(8, "bold"),
                    padding=(10, 9), relief="flat", borderwidth=0)
    style.map("Treeview.Heading", background=[("active", ELEVATED)])
    style.map("Treeview", background=[("selected", ACCENT_DARK)],
              foreground=[("selected", "white")])
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    # slim scrollbar, no arrows
    style.layout("Vertical.TScrollbar", [
        ("Vertical.Scrollbar.trough", {
            "sticky": "ns",
            "children": [("Vertical.Scrollbar.thumb",
                          {"expand": "1", "sticky": "nswe"})]})])
    style.configure("Vertical.TScrollbar", background=ELEVATED,
                    troughcolor=CARD, bordercolor=CARD, lightcolor=ELEVATED,
                    darkcolor=ELEVATED, arrowsize=9, relief="flat",
                    borderwidth=0)
    style.map("Vertical.TScrollbar",
              background=[("active", "#343A4D"), ("pressed", "#343A4D")])
