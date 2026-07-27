from __future__ import annotations

import tkinter as tk
from tkinter import simpledialog

import theme as T
from models.customer import Customer
from services.membership_service import MembershipService
from views.base_view import BaseView
from widgets.themed_button import ThemedButton


class MembershipsView(BaseView):
    title = "Memberships"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = MembershipService()
        self.members: list[Customer] = []
        self.selected: Customer | None = None
        self.tier_filter = "All"
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=T.BG_DEEP)
        top.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(top, text="Memberships", fg=T.TEXT, bg=T.BG_DEEP, font=T.FONT_TITLE).pack(side="left")
        ThemedButton(top, "Enroll new member", command=self._enroll, variant="primary").pack(side="right")

        info = tk.Label(
            self,
            text="StarScreen Membership Programme — discounts and upgrades are applied automatically. Staff cannot manually change discounts or tiers.",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            anchor="w",
            padx=12,
            pady=8,
        )
        info.pack(fill="x", padx=16, pady=(0, 8))

        body = tk.Frame(self, bg=T.BG_DEEP)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        left = tk.Frame(body, bg=T.PANEL)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        controls = tk.Frame(left, bg=T.PANEL)
        controls.pack(fill="x", padx=12, pady=12)
        self.search = tk.Entry(controls, bg=T.INPUT_BG, fg=T.TEXT, insertbackground=T.TEXT, relief="solid", bd=1, font=T.FONT_BODY)
        self.search.pack(side="left", fill="x", expand=True, ipady=6)
        self.search.bind("<KeyRelease>", lambda _e: self.refresh())
        self.tier_var = tk.StringVar(value="All")
        tier_menu = tk.OptionMenu(
            controls, self.tier_var, "All", "Guest", "Regular Member", "Silver Member", "Gold Member",
            command=lambda _v: self.refresh(),
        )
        tier_menu.configure(bg=T.PANEL_ALT, fg=T.TEXT, highlightthickness=0)
        tier_menu.pack(side="left", padx=8)

        self.table = tk.Frame(left, bg=T.PANEL)
        self.table.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.rules = tk.Frame(left, bg=T.PANEL_ALT)
        self.rules.pack(fill="x", padx=12, pady=(0, 12))

        self.detail = tk.Frame(body, bg=T.PANEL, width=340)
        self.detail.pack(side="right", fill="y")
        self.detail.pack_propagate(False)

    def on_show(self):
        self.refresh()

    def refresh(self):
        self.members = self.service.search_members(self.search.get().strip(), self.tier_var.get())
        if self.selected and all(m.id != self.selected.id for m in self.members):
            self.selected = self.members[0] if self.members else None
        elif self.selected is None and self.members:
            self.selected = self.members[0]
        self._render_table()
        self._render_rules()
        self._render_detail()

    def _render_table(self):
        for child in self.table.winfo_children():
            child.destroy()
        headers = ("Member Name", "Tier", "Loyalty Points", "Joined")
        for i, h in enumerate(headers):
            tk.Label(self.table, text=h, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=8, pady=6
            )
        for r, member in enumerate(self.members, start=1):
            active = self.selected and self.selected.id == member.id
            bg = T.PANEL_ALT if active else T.PANEL
            values = (member.full_name, member.tier, str(int(member.points)), member.joined_at)
            for c, value in enumerate(values):
                lbl = tk.Label(
                    self.table,
                    text=value,
                    fg=T.GOLD if active and c == 0 else T.TEXT,
                    bg=bg,
                    font=T.FONT_BODY_BOLD if c == 0 else T.FONT_BODY,
                    cursor="hand2",
                    anchor="w",
                )
                lbl.grid(row=r, column=c, sticky="ew", padx=8, pady=4)
                lbl.bind("<Button-1>", lambda _e, m=member: self._select(m))

    def _render_rules(self):
        for child in self.rules.winfo_children():
            child.destroy()
        tk.Label(self.rules, text="Membership tiers & benefits", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_H3).pack(
            anchor="w", padx=10, pady=(10, 6)
        )
        headers = ("Tier", "Discount", "Points earned", "Upgrade requirement", "Additional benefits")
        grid = tk.Frame(self.rules, bg=T.PANEL_ALT)
        grid.pack(fill="x", padx=10, pady=(0, 10))
        for i, h in enumerate(headers):
            tk.Label(grid, text=h, fg=T.TEXT_MUTED, bg=T.PANEL_ALT, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=4, pady=2
            )
        for r, tier in enumerate(self.service.list_tiers(), start=1):
            upgrade = (
                f"{tier['upgrade_at']} points → {tier['upgrade_to']}"
                if tier["upgrade_at"]
                else ("Register to join" if tier["tier"] == "Guest" else "Highest tier")
            )
            values = (
                tier["tier"],
                f"{int(tier['discount']*100)}%",
                f"{tier['points_rate']} / $1" if tier["points_rate"] else "0",
                upgrade,
                tier["benefit"],
            )
            for c, value in enumerate(values):
                tk.Label(grid, text=value, fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_SMALL).grid(
                    row=r, column=c, sticky="w", padx=4, pady=2
                )

    def _render_detail(self):
        for child in self.detail.winfo_children():
            child.destroy()
        member = self.selected
        if member is None:
            tk.Label(self.detail, text="Select a member", fg=T.TEXT_MUTED, bg=T.PANEL).pack(pady=40)
            return
        tk.Label(self.detail, text=member.initials, bg=T.GOLD, fg="#1A1205", font=T.FONT_H1, width=4, pady=10).pack(
            anchor="w", padx=16, pady=(16, 8)
        )
        tk.Label(self.detail, text=member.full_name, fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(anchor="w", padx=16)
        tk.Label(self.detail, text=member.tier, fg=T.GOLD, bg=T.PANEL, font=T.FONT_BODY_BOLD).pack(anchor="w", padx=16)
        tk.Label(
            self.detail,
            text=f"Member since {member.joined_at}\n{int(member.points)} loyalty points\n{member.member_code}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
            justify="left",
        ).pack(anchor="w", padx=16, pady=8)
        tk.Label(self.detail, text=f"{member.email}\n{member.phone}", fg=T.TEXT, bg=T.PANEL, font=T.FONT_SMALL, justify="left").pack(
            anchor="w", padx=16
        )

        tk.Label(self.detail, text="Membership history", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H3).pack(
            anchor="w", padx=16, pady=(16, 8)
        )
        hist = tk.Frame(self.detail, bg=T.PANEL)
        hist.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        for event in self.service.history_for(member.id)[:10]:
            tk.Label(
                hist,
                text=f"{event.created_at[:10]}\n{event.detail}",
                fg=T.TEXT_SECONDARY,
                bg=T.PANEL,
                font=T.FONT_SMALL,
                justify="left",
                wraplength=280,
                anchor="w",
            ).pack(anchor="w", pady=4)

    def _select(self, member: Customer):
        self.selected = member
        self.refresh()

    def _enroll(self):
        first = simpledialog.askstring("Enroll member", "First name:", parent=self)
        if first is None:
            return
        last = simpledialog.askstring("Enroll member", "Last name:", parent=self)
        if last is None:
            return
        email = simpledialog.askstring("Enroll member", "Email:", parent=self)
        if email is None:
            return
        phone = simpledialog.askstring("Enroll member", "Phone:", parent=self)
        if phone is None:
            return
        try:
            member = self.service.enroll_member(first, last, email, phone)
            self.selected = member
            self.info(f"{member.full_name} enrolled as Regular Member.")
            self.refresh()
        except ValueError as exc:
            self.error(str(exc))
