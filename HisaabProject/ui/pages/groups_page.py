"""Groups & Members screen."""

import tkinter as tk
from tkinter import ttk

from groups import (
    add_member,
    add_member_to_group,
    create_group,
    get_all_members,
    get_group_members,
)

from .. import theme
from ..helpers import format_date, guarded, info
from ..widgets import Card, DataTable, Page, field


class GroupsPage(Page):
    title = "Groups & Members"
    subtitle = "Create groups, register members and choose who belongs where."
    needs_group = False

    def build(self, body):
        body.columnconfigure(0, weight=1, uniform="cols")
        body.columnconfigure(1, weight=1, uniform="cols")
        body.rowconfigure(0, weight=1)
        self._loading = False
        self._member_ids = []

        # ---------------------------------------------------- left column --
        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        create = Card(left, "Create Group")
        create.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.group_name_var = tk.StringVar()
        holder = ttk.Frame(create, style="Plain.TFrame")
        holder.pack(fill="x")
        holder.columnconfigure(0, weight=1)
        cell = field(holder, "Group name", 0, pady=(0, 0))
        row = ttk.Frame(cell, style="Plain.TFrame")
        row.pack(fill="x")
        entry = ttk.Entry(row, textvariable=self.group_name_var)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        entry.bind("<Return>", lambda _e: self.on_create_group())
        ttk.Button(row, text="Create Group", style="Accent.TButton",
                   command=self.on_create_group).pack(side="left")

        listing = Card(left, "All Groups")
        listing.grid(row=1, column=0, sticky="nsew")
        ttk.Label(listing, text="Select a group to make it the active group.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 8))
        self.groups_table = DataTable(listing, [
            ("name", "GROUP NAME", 220, "w"),
            ("created", "CREATED", 110, "w"),
        ], height=10)
        self.groups_table.pack(fill="both", expand=True)
        self.groups_table.bind_select(self.on_group_selected)

        # --------------------------------------------------- right column --
        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        members = Card(right)
        members.grid(row=0, column=0, sticky="nsew")
        self.members_title = ttk.Label(members, text="Members",
                                       style="CardTitle.TLabel")
        self.members_title.pack(anchor="w", pady=(0, 10))
        self.members_table = DataTable(members, [
            ("name", "MEMBER", 200, "w"),
            ("phone", "PHONE", 130, "w"),
        ], height=6)
        self.members_table.pack(fill="both", expand=True)

        # add an existing member to the active group
        existing = ttk.Frame(members, style="Plain.TFrame")
        existing.pack(fill="x", pady=(14, 0))
        ttk.Label(existing, text="ADD EXISTING MEMBER TO GROUP",
                  style="Field.TLabel").pack(anchor="w", pady=(0, 3))
        erow = ttk.Frame(existing, style="Plain.TFrame")
        erow.pack(fill="x")
        self.existing_combo = ttk.Combobox(erow, state="readonly")
        self.existing_combo.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ttk.Button(erow, text="Add to Group", style="Soft.TButton",
                   command=self.on_add_existing).pack(side="left")

        # register a brand-new member
        tk.Frame(members, bg=theme.BORDER, height=1).pack(fill="x", pady=14)
        ttk.Label(members, text="Register New Member",
                  style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))
        form = ttk.Frame(members, style="Plain.TFrame")
        form.pack(fill="x")
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)
        self.member_name_var = tk.StringVar()
        self.member_phone_var = tk.StringVar()
        self.add_to_group_var = tk.BooleanVar(value=True)
        cell = field(form, "Name", 0, 0, padx=(0, 6), pady=(0, 8))
        ttk.Entry(cell, textvariable=self.member_name_var).pack(fill="x")
        cell = field(form, "Phone (10 digits)", 0, 1, padx=(6, 0), pady=(0, 8))
        phone_entry = ttk.Entry(cell, textvariable=self.member_phone_var)
        phone_entry.pack(fill="x")
        phone_entry.bind("<Return>", lambda _e: self.on_add_member())
        bottom = ttk.Frame(members, style="Plain.TFrame")
        bottom.pack(fill="x")
        ttk.Checkbutton(bottom, text="Also add to the active group",
                        variable=self.add_to_group_var,
                        style="Card.TCheckbutton").pack(side="left")
        ttk.Button(bottom, text="Register Member", style="Accent.TButton",
                   command=self.on_add_member).pack(side="right")

    # ------------------------------------------------------------ data --
    @guarded
    def refresh(self):
        self._loading = True
        try:
            rows = [(g["Group_Id"], (g["Group_Name"], format_date(g["Created_At"])))
                    for g in self.app.groups]
            self.groups_table.load(rows)
            gid = self.app.group_id
            if gid is not None and self.groups_table.tree.exists(str(gid)):
                self.groups_table.tree.selection_set(str(gid))
                self.groups_table.tree.see(str(gid))
            self._load_members()
        finally:
            self._loading = False

    def _load_members(self):
        gid = self.app.group_id
        if gid is None:
            self.members_title.configure(text="Members")
            self.members_table.clear()
            self.existing_combo.configure(values=[])
            self.existing_combo.set("")
            self._member_ids = []
            return

        group_members = get_group_members(gid)
        self.members_title.configure(text=f"Members of {self.app.group_name}")
        self.members_table.load([
            (m["Member_Id"], (m["Member_Name"], m["Phone"])) for m in group_members
        ])

        in_group = {m["Member_Id"] for m in group_members}
        available = [m for m in get_all_members() if m["Member_Id"] not in in_group]
        self._member_ids = [m["Member_Id"] for m in available]
        self.existing_combo.configure(
            values=[f'{m["Member_Name"]}  ·  {m["Phone"]}' for m in available])
        self.existing_combo.set("")

    # --------------------------------------------------------- handlers --
    def on_group_selected(self):
        if self._loading:
            return
        selected = self.groups_table.selected_id()
        if selected is not None and int(selected) != self.app.group_id:
            self.app.select_group(int(selected))

    @guarded
    def on_create_group(self):
        group_id = create_group(self.group_name_var.get())
        self.group_name_var.set("")
        self.app.reload_groups(select_id=group_id)
        self.refresh()
        info("Group created", "The group was created and is now the active group.")

    @guarded
    def on_add_existing(self):
        if self.app.group_id is None:
            raise ValueError("Select or create a group first.")
        index = self.existing_combo.current()
        if index < 0:
            raise ValueError("Choose a member to add.")
        add_member_to_group(self.app.group_id, self._member_ids[index])
        self.refresh()
        info("Member added", "The member was added to the group.")

    @guarded
    def on_add_member(self):
        add_to_group = self.add_to_group_var.get()
        if add_to_group and self.app.group_id is None:
            raise ValueError(
                "Select or create a group first, or untick "
                "'Also add to the active group'.")

        member_id = add_member(self.member_name_var.get(),
                               self.member_phone_var.get())
        if add_to_group:
            add_member_to_group(self.app.group_id, member_id)

        self.member_name_var.set("")
        self.member_phone_var.set("")
        self.refresh()
        info("Member registered",
             "The member was registered and added to the group."
             if add_to_group else "The member was registered.")
