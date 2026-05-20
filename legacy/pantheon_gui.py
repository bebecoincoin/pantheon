#!/usr/bin/env python3
"""Pantheon — Application graphique (CustomTkinter)."""

from __future__ import annotations

import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog
from typing import Dict, Optional

try:
    import customtkinter as ctk
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter", "-q"])
    import customtkinter as ctk

from pantheon_core import (
    AUTHOR,
    CATEGORIES,
    OS_NAME,
    VERSION,
    run_tool,
)

# ── Theme ─────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG = "#0a0e14"
BG2 = "#111820"
BG3 = "#1a2332"
ACCENT = "#00ff88"
ACCENT2 = "#00aaff"
TEXT = "#e8eef4"
MUTED = "#6b7a8f"
FONT = "Segoe UI" if sys.platform == "win32" else "Cantarell"
MONO = "Consolas" if sys.platform == "win32" else "JetBrains Mono"


class PantheonApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"PANTHEON v{VERSION}")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color=BG)

        self._cat_idx = 0
        self._tool_idx = 0
        self._field_widgets: Dict[str, ctk.CTkBaseClass] = {}
        self._running = False

        self._build_layout()
        self._select_category(0)

    def _build_layout(self) -> None:
        # ── Header ──
        header = ctk.CTkFrame(self, fg_color=BG2, height=56, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header, text="PANTHEON", font=ctk.CTkFont(family=FONT, size=22, weight="bold"),
            text_color=ACCENT,
        ).pack(side="left", padx=20, pady=12)

        ctk.CTkLabel(
            header,
            text=f"v{VERSION}  ·  {AUTHOR}  ·  {OS_NAME}",
            font=ctk.CTkFont(family=FONT, size=12),
            text_color=MUTED,
        ).pack(side="left", pady=12)

        ctk.CTkLabel(
            header, text="Usage legal uniquement",
            font=ctk.CTkFont(family=FONT, size=11), text_color="#ff6644",
        ).pack(side="right", padx=20)

        # ── Body ──
        body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Sidebar categories
        self.sidebar = ctk.CTkScrollableFrame(body, width=200, fg_color=BG2, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self._cat_buttons: list[ctk.CTkButton] = []

        for i, cat in enumerate(CATEGORIES):
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{cat['icon']}  {cat['name']}",
                font=ctk.CTkFont(family=FONT, size=13),
                fg_color="transparent",
                text_color=TEXT,
                hover_color=BG3,
                anchor="w",
                height=40,
                command=lambda idx=i: self._select_category(idx),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._cat_buttons.append(btn)

        # Center panel
        center = ctk.CTkFrame(body, fg_color=BG, corner_radius=0)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 0))
        center.grid_columnconfigure(0, weight=1)
        center.grid_rowconfigure(2, weight=1)

        self.cat_title = ctk.CTkLabel(
            center, text="", font=ctk.CTkFont(family=FONT, size=18, weight="bold"),
            text_color=ACCENT2, anchor="w",
        )
        self.cat_title.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 4))

        # Tool tabs
        self.tool_frame = ctk.CTkFrame(center, fg_color=BG2, corner_radius=8)
        self.tool_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=4)
        self._tool_buttons: list[ctk.CTkButton] = []

        # Input + output area
        panel = ctk.CTkFrame(center, fg_color=BG2, corner_radius=8)
        panel.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 12))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)

        self.tool_label = ctk.CTkLabel(
            panel, text="", font=ctk.CTkFont(family=FONT, size=14, weight="bold"),
            text_color=TEXT, anchor="w",
        )
        self.tool_label.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 4))

        self.fields_frame = ctk.CTkFrame(panel, fg_color="transparent")
        self.fields_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=4)
        self.fields_frame.grid_columnconfigure(1, weight=1)

        btn_row = ctk.CTkFrame(panel, fg_color="transparent")
        btn_row.grid(row=2, column=0, sticky="e", padx=12, pady=(0, 4))
        self.run_btn = ctk.CTkButton(
            btn_row, text="▶  Executer", width=140, height=36,
            font=ctk.CTkFont(family=FONT, size=13, weight="bold"),
            fg_color=ACCENT, text_color="#0a0e14", hover_color="#00cc6a",
            command=self._on_run,
        )
        self.run_btn.pack(side="right")

        self.output = ctk.CTkTextbox(
            panel, font=ctk.CTkFont(family=MONO, size=12),
            fg_color="#060910", text_color="#a8ffb8", corner_radius=6,
            wrap="word",
        )
        self.output.grid(row=3, column=0, sticky="nsew", padx=12, pady=(4, 12))

        # Status bar
        self.status = ctk.CTkLabel(
            self, text="Pret", font=ctk.CTkFont(family=FONT, size=11),
            text_color=MUTED, fg_color=BG2, anchor="w", height=28,
        )
        self.status.pack(fill="x", side="bottom")

    def _select_category(self, idx: int) -> None:
        self._cat_idx = idx
        cat = CATEGORIES[idx]
        self.cat_title.configure(text=f"{cat['icon']}  {cat['name']}")

        for i, btn in enumerate(self._cat_buttons):
            if i == idx:
                btn.configure(fg_color=BG3, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT)

        for w in self.tool_frame.winfo_children():
            w.destroy()
        self._tool_buttons.clear()

        for i, tool in enumerate(cat["tools"]):
            b = ctk.CTkButton(
                self.tool_frame,
                text=tool["label"],
                font=ctk.CTkFont(family=FONT, size=12),
                fg_color=BG3 if i == 0 else "transparent",
                text_color=ACCENT if i == 0 else MUTED,
                hover_color=BG3,
                height=32,
                corner_radius=6,
                command=lambda ti=i: self._select_tool(ti),
            )
            b.pack(side="left", padx=4, pady=6)
            self._tool_buttons.append(b)

        self._select_tool(0)

    def _select_tool(self, idx: int) -> None:
        self._tool_idx = idx
        cat = CATEGORIES[self._cat_idx]
        tool = cat["tools"][idx]

        for i, btn in enumerate(self._tool_buttons):
            if i == idx:
                btn.configure(fg_color=BG3, text_color=ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=MUTED)

        self.tool_label.configure(text=tool["label"])
        self._build_fields(tool)
        self.output.delete("1.0", "end")
        self.output.insert("1.0", f"Outil: {tool['label']}\nRemplissez les champs et cliquez Executer.\n")
        self.status.configure(text=f"{cat['name']} → {tool['label']}")

    def _build_fields(self, tool: dict) -> None:
        for w in self.fields_frame.winfo_children():
            w.destroy()
        self._field_widgets.clear()

        fields = tool.get("fields", [])
        if not fields:
            ctk.CTkLabel(
                self.fields_frame, text="Aucun parametre — cliquez Executer",
                text_color=MUTED, font=ctk.CTkFont(family=FONT, size=12),
            ).grid(row=0, column=0, columnspan=3, sticky="w", pady=4)
            return

        for row, field in enumerate(fields):
            key, label, placeholder, ftype, combo_vals = field
            ctk.CTkLabel(
                self.fields_frame, text=label, width=120, anchor="w",
                font=ctk.CTkFont(family=FONT, size=12), text_color=MUTED,
            ).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)

            if ftype == "combo" and combo_vals:
                w = ctk.CTkComboBox(
                    self.fields_frame, values=list(combo_vals), width=200,
                    font=ctk.CTkFont(family=FONT, size=12),
                    fg_color=BG3, border_color=BG3,
                )
                w.set(placeholder)
                w.grid(row=row, column=1, sticky="ew", pady=4)
            elif ftype == "file":
                fr = ctk.CTkFrame(self.fields_frame, fg_color="transparent")
                fr.grid(row=row, column=1, sticky="ew", pady=4)
                fr.grid_columnconfigure(0, weight=1)
                ent = ctk.CTkEntry(fr, placeholder_text=placeholder, font=ctk.CTkFont(family=FONT, size=12),
                                   fg_color=BG3, border_color=BG3)
                ent.grid(row=0, column=0, sticky="ew", padx=(0, 6))
                ctk.CTkButton(
                    fr, text="...", width=36, height=28, fg_color=BG3,
                    command=lambda e=ent: self._browse_file(e),
                ).grid(row=0, column=1)
                w = ent
            else:
                w = ctk.CTkEntry(
                    self.fields_frame, placeholder_text=placeholder,
                    font=ctk.CTkFont(family=FONT, size=12),
                    fg_color=BG3, border_color=BG3,
                )
                w.grid(row=row, column=1, sticky="ew", pady=4)

            self._field_widgets[key] = w

    def _browse_file(self, entry: ctk.CTkEntry) -> None:
        path = filedialog.askopenfilename()
        if path:
            entry.delete(0, "end")
            entry.insert(0, path)

    def _collect_params(self) -> dict:
        params: dict = {}
        for key, w in self._field_widgets.items():
            if isinstance(w, ctk.CTkComboBox):
                params[key] = w.get()
            else:
                params[key] = w.get()
        return params

    def _on_run(self) -> None:
        if self._running:
            return
        cat = CATEGORIES[self._cat_idx]
        tool = cat["tools"][self._tool_idx]
        key = tool["key"]
        params = self._collect_params()

        self._running = True
        self.run_btn.configure(state="disabled", text="⏳  En cours...")
        self.status.configure(text="Execution...")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", f"=== {tool['label']} ===\n\n")

        def worker() -> None:
            try:
                result = run_tool(key, params)
            except Exception as e:
                result = f"Erreur: {e}"
            self.after(0, lambda: self._show_result(result))

        threading.Thread(target=worker, daemon=True).start()

    def _show_result(self, text: str) -> None:
        self.output.insert("end", text)
        self._running = False
        self.run_btn.configure(state="normal", text="▶  Executer")
        self.status.configure(text="Termine")


def main() -> None:
    app = PantheonApp()
    app.mainloop()


if __name__ == "__main__":
    main()
