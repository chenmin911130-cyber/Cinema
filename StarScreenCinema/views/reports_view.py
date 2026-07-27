from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import filedialog

import theme as T
from services.pdf_report_service import PDFReportService
from services.report_service import ReportService
from views.base_view import BaseView
from widgets.themed_button import ThemedButton


class ReportsView(BaseView):
    title = "Reports"

    def __init__(self, master, app, **kwargs):
        super().__init__(master, app, **kwargs)
        self.service = ReportService()
        self.pdf_service = PDFReportService()
        self._build()

    def _build(self):
        toolbar = tk.Frame(self, bg=T.PANEL, highlightbackground=T.BORDER, highlightthickness=1)
        toolbar.pack(fill="x", padx=16, pady=(16, 8))

        titles = tk.Frame(toolbar, bg=T.PANEL)
        titles.pack(side="left", padx=14, pady=12)
        tk.Label(titles, text="Reports", fg=T.TEXT, bg=T.PANEL, font=T.FONT_TITLE).pack(anchor="w")
        tk.Label(
            titles,
            text="Manager access only · Live business data from the cinema database.",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
        ).pack(anchor="w", pady=(4, 0))

        controls = tk.Frame(toolbar, bg=T.PANEL)
        controls.pack(side="right", padx=14, pady=12)
        field = tk.Frame(controls, bg=T.PANEL)
        field.pack(side="left", padx=(0, 10))
        tk.Label(field, text="Date", fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).pack(anchor="w")
        self.date_entry = tk.Entry(
            field,
            bg=T.INPUT_BG,
            fg=T.TEXT,
            insertbackground=T.TEXT,
            relief="solid",
            bd=1,
            font=T.FONT_BODY,
            width=14,
        )
        self.date_entry.pack(anchor="w", ipady=6, pady=(4, 0))
        self.date_entry.insert(0, date.today().isoformat())

        actions = tk.Frame(controls, bg=T.PANEL)
        actions.pack(side="left", pady=(14, 0))
        ThemedButton(actions, "Refresh", command=self.refresh, variant="secondary").pack(side="left", padx=(0, 8))
        ThemedButton(actions, "Generate PDF", command=self._export_pdf, variant="primary").pack(side="left")

        body = tk.Frame(self, bg=T.BG_DEEP)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.left = tk.Frame(body, bg=T.PANEL)
        self.left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.right = tk.Frame(body, bg=T.PANEL)
        self.right.pack(side="right", fill="both", expand=True)

    def on_show(self):
        if not self.require_manager():
            self.app.show_view("book")
            return
        self.refresh()

    def refresh(self):
        report_date = self.date_entry.get().strip() or date.today().isoformat()
        for child in self.left.winfo_children():
            child.destroy()
        for child in self.right.winfo_children():
            child.destroy()

        daily = self.service.daily_revenue_by_tier(report_date)
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, daily["date"])

        tk.Label(self.left, text="Daily Revenue Summary", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
            anchor="w", padx=14, pady=(14, 4)
        )
        tk.Label(
            self.left,
            text=f"Date: {daily['date']}  ·  Data refreshed from live database",
            fg=T.GREEN,
            bg=T.PANEL,
            font=T.FONT_SMALL,
        ).pack(anchor="w", padx=14, pady=(0, 10))

        chart = tk.Canvas(self.left, bg=T.PANEL_ALT, height=180, highlightthickness=0)
        chart.pack(fill="x", padx=14, pady=8)
        rows = daily["rows"]
        max_rev = max((r["revenue"] for r in rows), default=1) or 1
        bar_width = 70
        gap = 40
        x0 = 40
        for i, row in enumerate(rows):
            height = int((row["revenue"] / max_rev) * 120)
            x = x0 + i * (bar_width + gap)
            color = T.GOLD if row["tier"] == "Gold Member" else T.BLUE_ACCENT
            chart.create_rectangle(x, 150 - height, x + bar_width, 150, fill=color, outline="")
            chart.create_text(
                x + bar_width / 2,
                160,
                text=row["tier"].replace(" Member", ""),
                fill=T.TEXT_SECONDARY,
                font=T.FONT_SMALL,
            )
            chart.create_text(
                x + bar_width / 2,
                150 - height - 12,
                text=f"${row['revenue']:,.0f}",
                fill=T.TEXT,
                font=T.FONT_SMALL,
            )

        table = tk.Frame(self.left, bg=T.PANEL)
        table.pack(fill="both", expand=True, padx=14, pady=10)
        for i, h in enumerate(("Membership Tier", "Tickets Sold", "Revenue", "% of Total")):
            tk.Label(table, text=h, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=6, pady=4
            )
        for r, row in enumerate(rows, start=1):
            values = (row["tier"], str(row["tickets"]), f"${row['revenue']:,.2f}", f"{row['pct']:.1f}%")
            for c, value in enumerate(values):
                tk.Label(table, text=value, fg=T.TEXT, bg=T.PANEL, font=T.FONT_BODY).grid(
                    row=r, column=c, sticky="w", padx=6, pady=3
                )
        tk.Label(
            table,
            text=f"Total: {daily['total_tickets']} tickets · ${daily['total_revenue']:,.2f}",
            fg=T.GOLD,
            bg=T.PANEL,
            font=T.FONT_BODY_BOLD,
        ).grid(row=len(rows) + 1, column=0, columnspan=4, sticky="w", padx=6, pady=10)

        top = self.service.top_movies_this_week(report_date)
        tk.Label(self.right, text="Top Movies This Week", fg=T.TEXT, bg=T.PANEL, font=T.FONT_H2).pack(
            anchor="w", padx=14, pady=(14, 4)
        )
        tk.Label(
            self.right,
            text=f"{top['start']} – {top['end']}",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL,
            font=T.FONT_SMALL,
        ).pack(anchor="w", padx=14, pady=(0, 10))
        table2 = tk.Frame(self.right, bg=T.PANEL)
        table2.pack(fill="both", expand=True, padx=14, pady=8)
        for i, h in enumerate(("Rank", "Movie", "Tickets", "Revenue")):
            tk.Label(table2, text=h, fg=T.TEXT_MUTED, bg=T.PANEL, font=T.FONT_SMALL_BOLD).grid(
                row=0, column=i, sticky="w", padx=6, pady=4
            )
        if not top["rows"]:
            tk.Label(table2, text="No ticket sales in this period yet.", fg=T.TEXT_MUTED, bg=T.PANEL).grid(
                row=1, column=0, columnspan=4, sticky="w", padx=6, pady=8
            )
        for r, row in enumerate(top["rows"], start=1):
            values = (str(r), row["title"], str(row["tickets"]), f"${row['revenue']:,.2f}")
            for c, value in enumerate(values):
                tk.Label(table2, text=value, fg=T.TEXT, bg=T.PANEL, font=T.FONT_BODY).grid(
                    row=r, column=c, sticky="w", padx=6, pady=4
                )

        occ = self.service.seat_occupancy(report_date)
        dist = self.service.membership_distribution()
        extra = tk.Frame(self.right, bg=T.PANEL_ALT)
        extra.pack(fill="x", padx=14, pady=12)
        tk.Label(extra, text="Membership distribution", fg=T.TEXT, bg=T.PANEL_ALT, font=T.FONT_H3).pack(
            anchor="w", padx=10, pady=(10, 4)
        )
        tk.Label(
            extra,
            text=", ".join(f"{d['tier']}: {d['members']}" for d in dist) or "No members",
            fg=T.TEXT_SECONDARY,
            bg=T.PANEL_ALT,
            font=T.FONT_SMALL,
            wraplength=420,
            justify="left",
        ).pack(anchor="w", padx=10, pady=(0, 6))
        tk.Label(
            extra,
            text=f"Seat occupancy rows for date: {len(occ)} screenings",
            fg=T.TEXT_MUTED,
            bg=T.PANEL_ALT,
            font=T.FONT_SMALL,
        ).pack(anchor="w", padx=10, pady=(0, 10))

        self._last_report_date = daily["date"]

    def _export_pdf(self):
        report_date = self.date_entry.get().strip() or date.today().isoformat()
        try:
            pdf_bytes = self.pdf_service.build(report_date)
        except Exception as exc:
            self.error(f"Could not generate PDF:\n{exc}")
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Generate PDF report",
            defaultextension=".pdf",
            initialfile=f"starscreen-report-{report_date}.pdf",
            filetypes=[("PDF files", "*.pdf")],
        )
        if not path:
            return
        with open(path, "wb") as fh:
            fh.write(pdf_bytes)
        self.info(f"PDF report saved to:\n{path}")
