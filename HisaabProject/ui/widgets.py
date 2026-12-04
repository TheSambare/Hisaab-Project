"""Reusable widgets: cards, stat cards, tables, scrollable frames, page base."""

import tkinter as tk
from tkinter import ttk

from . import theme


class Card(ttk.Frame):
    """Rounded dark panel with an optional title.

    `Card` is the *content* frame (pack/grid your widgets into it as usual).
    It lives inside an outer wrapper that draws the rounded background; the
    geometry methods below act on that wrapper so `card.grid(...)` and
    `card.pack(...)` behave like on any normal widget.
    """

    RADIUS = 14

    def __init__(self, parent, title=None, padding=18, **kwargs):
        self._outer = ttk.Frame(parent, style="CardShell.TFrame")
        self._shape = tk.Canvas(self._outer, bg=theme.BG, highlightthickness=0,
                                bd=0)
        self._shape.place(x=0, y=0, relwidth=1, relheight=1)
        self._shape.bind("<Configure>", self._draw)
        super().__init__(self._outer, style="Plain.TFrame", **kwargs)
        ttk.Frame.pack_configure(self, fill="both", expand=True,
                                 padx=padding, pady=padding)
        if title:
            ttk.Label(self, text=title, style="CardTitle.TLabel").pack(
                anchor="w", pady=(0, 12))

    def _draw(self, event):
        self._shape.delete("all")
        self._shape.create_polygon(
            theme.rounded_points(1, 1, event.width - 2, event.height - 2,
                                 self.RADIUS),
            smooth=True, fill=theme.CARD, outline=theme.BORDER)

    # --- geometry is managed on the outer wrapper ---------------------------
    def pack(self, *args, **kwargs):
        return self._outer.pack(*args, **kwargs)

    pack_configure = pack

    def grid(self, *args, **kwargs):
        return self._outer.grid(*args, **kwargs)

    grid_configure = grid

    def place(self, *args, **kwargs):
        return self._outer.place(*args, **kwargs)

    place_configure = place

    def pack_forget(self):
        return self._outer.pack_forget()

    def grid_forget(self):
        return self._outer.grid_forget()

    def grid_remove(self):
        return self._outer.grid_remove()

    def destroy(self):
        outer = self._outer
        super().destroy()
        outer.destroy()


class StatCard(Card):
    def __init__(self, parent, title):
        super().__init__(parent, padding=12)
        ttk.Label(self, text=title.upper(), style="StatTitle.TLabel").pack(
            anchor="w", padx=6)
        self.value = ttk.Label(self, text="-", style="StatValue.TLabel")
        self.value.pack(anchor="w", padx=6, pady=(4, 2))

    def set(self, text):
        self.value.configure(text=text)


class DataTable(ttk.Frame):
    """Treeview with a scrollbar, zebra rows and right-aligned numeric columns.

    columns: list of (key, heading, width, anchor)  anchor in {"w","e","center"}
    """

    def __init__(self, parent, columns, height=8, selectmode="browse"):
        super().__init__(parent, style="Plain.TFrame")
        self.keys = [c[0] for c in columns]
        self._base_widths = {c[0]: c[2] for c in columns}

        self.tree = ttk.Treeview(
            self, columns=self.keys, show="headings", height=height,
            selectmode=selectmode)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        for key, heading, width, anchor in columns:
            self.tree.heading(key, text=heading, anchor=anchor)
            self.tree.column(key, width=width, minwidth=30, anchor=anchor,
                             stretch=False)

        self.tree.tag_configure("odd", background=theme.ROW_ALT)
        self.tree.tag_configure("even", background=theme.CARD)
        self.tree.tag_configure("positive", foreground=theme.SUCCESS)
        self.tree.tag_configure("negative", foreground=theme.DANGER)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<Configure>", self._fit_columns)

    def _fit_columns(self, event):
        """Scale columns proportionally so the table always fills its width."""
        total = sum(self._base_widths.values())
        if event.width < 100 or not total:
            return
        for key, base in self._base_widths.items():
            self.tree.column(key, width=max(30, int(base * event.width / total)))

    def clear(self):
        self.tree.delete(*self.tree.get_children())

    def load(self, rows, extra_tags=None):
        """rows: list of (iid, values-tuple[, tag])"""
        self.clear()
        for index, row in enumerate(rows):
            iid, values = row[0], row[1]
            tags = ["odd" if index % 2 else "even"]
            if len(row) > 2 and row[2]:
                tags.append(row[2])
            self.tree.insert("", "end", iid=str(iid), values=values, tags=tags)

    def selected_id(self):
        selection = self.tree.selection()
        return selection[0] if selection else None

    def bind_select(self, callback):
        self.tree.bind("<<TreeviewSelect>>", lambda _e: callback())


class ScrollableFrame(ttk.Frame):
    """A vertically scrollable container; put children in `.inner`."""

    def __init__(self, parent, bg=theme.CARD, max_height=None):
        super().__init__(parent, style="Plain.TFrame")
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scroll = ttk.Scrollbar(self, orient="vertical",
                                    command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, style="Plain.TFrame")
        self._window = self.canvas.create_window((0, 0), window=self.inner,
                                                 anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll.set)
        if max_height:
            self.canvas.configure(height=max_height)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scroll.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_inner)
        self.canvas.bind("<Configure>", self._on_canvas)
        self.canvas.bind("<Enter>", lambda _e: self._bind_wheel())
        self.canvas.bind("<Leave>", lambda _e: self._unbind_wheel())

    def _on_inner(self, _event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas(self, event):
        self.canvas.itemconfigure(self._window, width=event.width)

    def _bind_wheel(self):
        self.canvas.bind_all("<MouseWheel>", self._wheel)
        self.canvas.bind_all("<Button-4>", self._wheel)
        self.canvas.bind_all("<Button-5>", self._wheel)

    def _unbind_wheel(self):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _wheel(self, event):
        if event.num == 4:
            delta = -1
        elif event.num == 5:
            delta = 1
        else:
            delta = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(delta, "units")


def field(parent, label, row, column=0, columnspan=1, padx=(0, 0), pady=(0, 10)):
    """Put a small caption label above a widget grid cell; return the cell frame."""
    cell = ttk.Frame(parent, style="Plain.TFrame")
    cell.grid(row=row, column=column, columnspan=columnspan, sticky="ew",
              padx=padx, pady=pady)
    ttk.Label(cell, text=label.upper(), style="Field.TLabel").pack(anchor="w", pady=(0, 3))
    return cell


class Page(ttk.Frame):
    """Base class for every screen. Subclasses implement build() and refresh()."""

    title = ""
    subtitle = ""
    needs_group = True

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 14))
        ttk.Label(header, text=self.title, style="Page.TLabel").pack(anchor="w")
        ttk.Label(header, text=self.subtitle, style="PageSub.TLabel").pack(anchor="w")

        self.body = ttk.Frame(self)
        self.empty = ttk.Frame(self)
        ttk.Label(
            self.empty,
            text="Select a group from the top bar\nor create one on the Groups page.",
            style="Empty.TLabel", justify="center").place(relx=0.5, rely=0.4,
                                                          anchor="center")
        self.build(self.body)

    def build(self, body):  # pragma: no cover - overridden
        raise NotImplementedError

    def refresh(self):  # pragma: no cover - overridden
        pass

    def show(self):
        if self.needs_group and self.app.group_id is None:
            self.body.pack_forget()
            self.empty.pack(fill="both", expand=True)
        else:
            self.empty.pack_forget()
            self.body.pack(fill="both", expand=True)
            self.refresh()
