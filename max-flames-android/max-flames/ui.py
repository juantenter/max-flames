"""CustomTkinter user interface for MAX FLAMES.

All FLAMES / scenario logic lives in flames.py and scenarios.py; this module
only deals with widgets, layout and animation.
"""

from __future__ import annotations

import math
import random
import re
import tkinter as tk
from tkinter import filedialog, font as tkfont
from typing import Callable, List, Optional, Set, Tuple

import customtkinter as ctk

from flames import (
    COUNTRIES,
    FLAMES_LETTERS,
    GENDERS,
    FieldError,
    FlamesCalculator,
    FlamesResult,
    Person,
    validate_age,
    validate_country,
    validate_gender,
    validate_name,
)
from scenarios import DISCLAIMER, Scenario, ScenarioGenerator, format_report

# --------------------------------------------------------------------------
# Theme
# --------------------------------------------------------------------------
BG = "#07070d"
CARD = "#11111c"
CARD_ALT = "#171726"
INPUT_BG = "#0c0c16"
BORDER = "#26263d"
TEXT = "#f4f4fb"
TEXT_SOFT = "#c9c9de"
MUTED = "#8585a3"
ERROR = "#fb7185"
SUCCESS = "#4ade80"

PURPLE = "#8b5cf6"
PURPLE_DARK = "#6d28d9"
BLUE = "#3b82f6"
BLUE_DARK = "#2563eb"

GRAD_A = "#4c1d95"   # deep purple
GRAD_B = "#1e3a8a"   # deep blue

LETTER_COLORS = {
    "F": "#38bdf8",
    "L": "#f472b6",
    "A": "#c084fc",
    "M": "#fbbf24",
    "E": "#f87171",
    "S": "#2dd4bf",
}

STACK_BREAKPOINT = 1000   # window width below which the layout stacks


def lerp_color(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = (int(c1[i:i + 2], 16) for i in (1, 3, 5))
    r2, g2, b2 = (int(c2[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(
        int(r1 + (r2 - r1) * t), int(g1 + (g2 - g1) * t), int(b1 + (b2 - b1) * t)
    )


def pick_font_family(root: tk.Misc) -> str:
    available = set(tkfont.families(root))
    for family in ("Segoe UI", "SF Pro Display", "Helvetica Neue", "Inter",
                   "Roboto", "Ubuntu", "Cantarell", "DejaVu Sans", "Arial"):
        if family in available:
            return family
    return "Helvetica"


# --------------------------------------------------------------------------
# Animated gradient header
# --------------------------------------------------------------------------
class GradientHeader(tk.Canvas):
    """Purple-to-blue gradient banner with a gently shifting colour wave."""

    STRIPES = 96

    def __init__(self, master: tk.Misc, family: str, height: int = 92) -> None:
        super().__init__(master, height=height, bg=BG, highlightthickness=0, bd=0)
        self._rects = [self.create_rectangle(0, 0, 0, 0, width=0) for _ in range(self.STRIPES)]
        self._title = self.create_text(
            34, height // 2 - 12, anchor="w", fill="white",
            text="MAX FLAMES", font=(family, 28, "bold"),
        )
        self._subtitle = self.create_text(
            36, height // 2 + 22, anchor="w", fill="#e0e7ff",
            text="Friends  -  Lovers  -  Affection  -  Marriage  -  Enemies  -  Siblings",
            font=(family, 11),
        )
        self._phase = 0.0
        self._job: Optional[str] = None
        self.bind("<Configure>", self._layout)
        self._paint()
        self._tick()

    def _layout(self, event: tk.Event) -> None:
        width = max(event.width, 1)
        for i, rect in enumerate(self._rects):
            x0 = int(i * width / self.STRIPES)
            x1 = int((i + 1) * width / self.STRIPES) + 1
            self.coords(rect, x0, 0, x1, event.height)

    def _paint(self) -> None:
        for i, rect in enumerate(self._rects):
            t = i / (self.STRIPES - 1)
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (t * 0.9 + self._phase))
            self.itemconfigure(rect, fill=lerp_color(GRAD_A, GRAD_B, wave))

    def _tick(self) -> None:
        try:
            self._phase = (self._phase + 0.004) % 1.0
            self._paint()
            self._job = self.after(70, self._tick)
        except tk.TclError:
            pass

    def destroy(self) -> None:
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except tk.TclError:
                pass
        super().destroy()


# --------------------------------------------------------------------------
# Person input card
# --------------------------------------------------------------------------
class PersonCard(ctk.CTkFrame):
    """A rounded card with name, gender, age and country inputs."""

    def __init__(self, master: tk.Misc, title: str, accent: str, fonts: dict) -> None:
        super().__init__(master, corner_radius=18, fg_color=CARD,
                         border_width=1, border_color=BORDER)
        self._accent = accent
        self.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(self, text=title, font=fonts["h2"], text_color=accent).grid(
            row=0, column=0, columnspan=2, sticky="w", padx=18, pady=(16, 4))

        self._caption(fonts, "Name", 1, 0, 2)
        self.name_entry = ctk.CTkEntry(
            self, placeholder_text="e.g. Alex Morgan", height=38, corner_radius=12,
            fg_color=INPUT_BG, border_color=BORDER, text_color=TEXT, font=fonts["body"])
        self.name_entry.grid(row=2, column=0, columnspan=2, sticky="ew", padx=18)

        self._caption(fonts, "Gender", 3, 0, 2)
        self.gender_buttons = ctk.CTkSegmentedButton(
            self, values=list(GENDERS), height=36, corner_radius=12,
            fg_color=INPUT_BG, selected_color=accent, selected_hover_color=accent,
            unselected_color=INPUT_BG, unselected_hover_color=CARD_ALT,
            text_color=TEXT, font=fonts["body"])
        self.gender_buttons.grid(row=4, column=0, columnspan=2, sticky="ew", padx=18)
        self.gender_buttons.set("")

        self._caption(fonts, "Age", 5, 0, 1)
        self._caption(fonts, "Country", 5, 1, 1)
        self.age_entry = ctk.CTkEntry(
            self, placeholder_text="e.g. 24", height=38, corner_radius=12,
            fg_color=INPUT_BG, border_color=BORDER, text_color=TEXT, font=fonts["body"])
        self.age_entry.grid(row=6, column=0, sticky="ew", padx=(18, 6))

        self.country_box = ctk.CTkComboBox(
            self, values=COUNTRIES, height=38, corner_radius=12,
            fg_color=INPUT_BG, border_color=BORDER, button_color=accent,
            button_hover_color=accent, dropdown_fg_color=CARD_ALT,
            dropdown_hover_color=BORDER, dropdown_text_color=TEXT,
            text_color=TEXT, font=fonts["body"], dropdown_font=fonts["body"])
        self.country_box.grid(row=6, column=1, sticky="ew", padx=(6, 18))
        self.country_box.set("")

        self.error_label = ctk.CTkLabel(
            self, text="", text_color=ERROR, font=fonts["small"],
            justify="left", anchor="w", wraplength=320)
        self.error_label.grid(row=7, column=0, columnspan=2, sticky="w", padx=18, pady=(8, 14))

    def _caption(self, fonts: dict, text: str, row: int, column: int, span: int) -> None:
        padx = (18, 18) if span == 2 else ((18, 6) if column == 0 else (6, 18))
        ctk.CTkLabel(self, text=text, font=fonts["small"], text_color=MUTED).grid(
            row=row, column=column, columnspan=span, sticky="w", padx=padx, pady=(10, 3))

    # ------------------------------------------------------------------
    def collect(self) -> Optional[Person]:
        """Validate all fields; return a Person or None (errors are shown)."""
        self._clear_errors()
        errors: List[str] = []
        values = {}

        checks: List[Tuple[str, Callable[[], object], Optional[tk.Misc]]] = [
            ("name", lambda: validate_name(self.name_entry.get()), self.name_entry),
            ("gender", lambda: validate_gender(self.gender_buttons.get()), None),
            ("age", lambda: validate_age(self.age_entry.get()), self.age_entry),
            ("country", lambda: validate_country(self.country_box.get()), self.country_box),
        ]
        for key, check, widget in checks:
            try:
                values[key] = check()
            except FieldError as exc:
                errors.append(str(exc))
                if widget is not None:
                    widget.configure(border_color=ERROR)

        if errors:
            self.error_label.configure(text="\n".join(errors))
            return None

        country = values["country"]
        self.country_box.set(country)           # show canonical spelling
        return Person(values["name"], values["gender"], values["age"], country)

    def _clear_errors(self) -> None:
        self.error_label.configure(text="")
        for widget in (self.name_entry, self.age_entry, self.country_box):
            widget.configure(border_color=BORDER)

    def clear(self) -> None:
        self._clear_errors()
        self.name_entry.delete(0, "end")
        self.age_entry.delete(0, "end")
        self.gender_buttons.set("")
        self.country_box.set("")


# --------------------------------------------------------------------------
# Main application
# --------------------------------------------------------------------------
class MaxFlamesApp(ctk.CTk):
    def __init__(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        super().__init__(fg_color=BG)

        self.title("MAX FLAMES")
        self.geometry("1180x800")
        self.minsize(760, 620)

        family = pick_font_family(self)
        self.family = family
        self.fonts = {
            "h2": ctk.CTkFont(family=family, size=17, weight="bold"),
            "h3": ctk.CTkFont(family=family, size=15, weight="bold"),
            "body": ctk.CTkFont(family=family, size=13),
            "small": ctk.CTkFont(family=family, size=11),
            "button": ctk.CTkFont(family=family, size=13, weight="bold"),
            "letter": ctk.CTkFont(family=family, size=96, weight="bold"),
            "result": ctk.CTkFont(family=family, size=28, weight="bold"),
        }

        self.calculator = FlamesCalculator()
        self.generator = ScenarioGenerator()

        self._current: Optional[Tuple[Person, Person, FlamesResult]] = None
        self._scenarios: List[Scenario] = []
        self._jobs: Set[str] = set()
        self._status_job: Optional[str] = None
        self._scenario_labels: List[ctk.CTkLabel] = []
        self._wrap = 520
        self._stacked: Optional[bool] = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        GradientHeader(self, family).grid(row=0, column=0, sticky="ew")

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=1, column=0, sticky="nsew")

        self._build_input_panel()
        self._build_result_panel()

        self.status_label = ctk.CTkLabel(
            self, text="Enter two people to begin.", font=self.fonts["small"],
            text_color=MUTED, anchor="w")
        self.status_label.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 10))

        self._apply_layout(stacked=False)
        self.bind("<Configure>", self._on_resize)
        self.bind("<Return>", lambda _e: self.on_calculate())
        self._show_placeholder()
        self._set_actions(False)

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def _build_input_panel(self) -> None:
        self.left = ctk.CTkScrollableFrame(
            self.body, fg_color="transparent", scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=PURPLE)
        self.left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.left, text="Who's in the story?", font=self.fonts["result"],
                     text_color=TEXT, anchor="w").grid(row=0, column=0, sticky="w", padx=4, pady=(6, 2))
        ctk.CTkLabel(self.left, text="Fill in both profiles, then reveal the FLAMES result.",
                     font=self.fonts["body"], text_color=MUTED, anchor="w").grid(
            row=1, column=0, sticky="w", padx=4, pady=(0, 12))

        self.card1 = PersonCard(self.left, "Person 1", PURPLE, self.fonts)
        self.card1.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        self.card2 = PersonCard(self.left, "Person 2", BLUE, self.fonts)
        self.card2.grid(row=3, column=0, sticky="ew", pady=(0, 12))

        buttons = ctk.CTkFrame(self.left, fg_color="transparent")
        buttons.grid(row=4, column=0, sticky="ew", pady=(4, 10))
        buttons.grid_columnconfigure(0, weight=3)
        buttons.grid_columnconfigure(1, weight=1)

        self.calc_button = ctk.CTkButton(
            buttons, text="Calculate FLAMES", height=46, corner_radius=23,
            fg_color=PURPLE_DARK, hover_color=BLUE_DARK, font=self.fonts["button"],
            command=self.on_calculate)
        self.calc_button.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.clear_button = ctk.CTkButton(
            buttons, text="Clear All", height=46, corner_radius=23,
            fg_color=CARD_ALT, hover_color=BORDER, border_width=1, border_color=BORDER,
            text_color=TEXT_SOFT, font=self.fonts["button"], command=self.on_clear)
        self.clear_button.grid(row=0, column=1, sticky="ew")

    def _build_result_panel(self) -> None:
        self.right = ctk.CTkFrame(self.body, fg_color="transparent")
        self.right.grid_columnconfigure(0, weight=1)
        self.right.grid_rowconfigure(1, weight=1)

        # --- result card ---
        card = ctk.CTkFrame(self.right, corner_radius=22, fg_color=CARD,
                            border_width=1, border_color=BORDER)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)

        self.letter_label = ctk.CTkLabel(card, text="?", font=self.fonts["letter"], text_color=MUTED)
        self.letter_label.grid(row=0, column=0, pady=(14, 0))
        self.title_label = ctk.CTkLabel(card, text="", font=self.fonts["result"], text_color=TEXT)
        self.title_label.grid(row=1, column=0)
        self.tagline_label = ctk.CTkLabel(card, text="", font=self.fonts["body"],
                                          text_color=TEXT_SOFT, wraplength=520)
        self.tagline_label.grid(row=2, column=0, padx=20, pady=(2, 8))
        self.people_label = ctk.CTkLabel(card, text="", font=self.fonts["small"],
                                         text_color=MUTED, justify="center", wraplength=560)
        self.people_label.grid(row=3, column=0, padx=20)
        self.details_label = ctk.CTkLabel(card, text="", font=self.fonts["small"],
                                          text_color=MUTED, justify="center", wraplength=560)
        self.details_label.grid(row=4, column=0, padx=20, pady=(6, 16))
        self._result_card = card

        # --- scenarios ---
        box = ctk.CTkFrame(self.right, corner_radius=22, fg_color=CARD,
                           border_width=1, border_color=BORDER)
        box.grid(row=1, column=0, sticky="nsew")
        box.grid_columnconfigure(0, weight=1)
        box.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(box, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=18, pady=(14, 4))
        head.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(head, text="Future Scenarios", font=self.fonts["h2"],
                     text_color=TEXT).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(head, text="  FICTIONAL ENTERTAINMENT  ", font=self.fonts["small"],
                     text_color="white", fg_color=PURPLE_DARK, corner_radius=10,
                     height=22).grid(row=0, column=1, sticky="e")

        self.scenario_scroll = ctk.CTkScrollableFrame(
            box, fg_color="transparent", scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=PURPLE)
        self.scenario_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 4))
        self.scenario_scroll.grid_columnconfigure(0, weight=1)
        self.scenario_scroll.bind("<Configure>", self._on_scenario_resize)

        self._disclaimer = ctk.CTkLabel(
            box, text=DISCLAIMER, font=self.fonts["small"], text_color=MUTED,
            wraplength=560, justify="left", anchor="w")
        self._disclaimer.grid(row=2, column=0, sticky="w", padx=18, pady=(2, 8))

        actions = ctk.CTkFrame(box, fg_color="transparent")
        actions.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 14))
        actions.grid_columnconfigure((0, 1, 2), weight=1, uniform="act")

        self.again_button = self._action_button(actions, "Generate Again", 0, PURPLE_DARK, self.on_generate_again)
        self.copy_button = self._action_button(actions, "Copy Results", 1, BLUE_DARK, self.on_copy)
        self.save_button = self._action_button(actions, "Save as TXT", 2, CARD_ALT, self.on_save)

    def _action_button(self, parent: tk.Misc, text: str, col: int, color: str,
                       command: Callable[[], None]) -> ctk.CTkButton:
        button = ctk.CTkButton(
            parent, text=text, height=40, corner_radius=20, fg_color=color,
            hover_color=BORDER if color == CARD_ALT else BLUE, text_color=TEXT,
            border_width=1 if color == CARD_ALT else 0, border_color=BORDER,
            text_color_disabled=MUTED, font=self.fonts["button"], command=command)
        button.grid(row=0, column=col, sticky="ew", padx=4)
        return button

    # ------------------------------------------------------------------
    # Responsive layout
    # ------------------------------------------------------------------
    def _on_resize(self, event: tk.Event) -> None:
        if event.widget is not self:
            return
        stacked = event.width < STACK_BREAKPOINT
        if stacked != self._stacked:
            self._apply_layout(stacked)

    def _apply_layout(self, stacked: bool) -> None:
        self._stacked = stacked
        for w in (self.left, self.right):
            w.grid_forget()
        for i in range(2):
            self.body.grid_columnconfigure(i, weight=0, minsize=0)
            self.body.grid_rowconfigure(i, weight=0, minsize=0)

        if stacked:
            self.body.grid_columnconfigure(0, weight=1)
            self.body.grid_rowconfigure(0, weight=2)
            self.body.grid_rowconfigure(1, weight=3)
            self.left.grid(row=0, column=0, sticky="nsew", padx=20, pady=(14, 6))
            self.right.grid(row=1, column=0, sticky="nsew", padx=20, pady=(6, 8))
        else:
            self.body.grid_columnconfigure(0, weight=2, minsize=380)
            self.body.grid_columnconfigure(1, weight=3, minsize=460)
            self.body.grid_rowconfigure(0, weight=1)
            self.left.grid(row=0, column=0, sticky="nsew", padx=(20, 8), pady=(14, 8))
            self.right.grid(row=0, column=1, sticky="nsew", padx=(8, 20), pady=(14, 8))

    def _on_scenario_resize(self, event: tk.Event) -> None:
        wrap = max(240, event.width - 120)
        if abs(wrap - self._wrap) < 16:
            return
        self._wrap = wrap
        for label in self._scenario_labels:
            try:
                label.configure(wraplength=wrap)
            except tk.TclError:
                pass
        for label in (self.tagline_label, self.people_label, self.details_label, self._disclaimer):
            label.configure(wraplength=max(240, wrap + 40))

    # ------------------------------------------------------------------
    # Scheduling helpers (so animations can be cancelled safely)
    # ------------------------------------------------------------------
    def _later(self, ms: int, func: Callable[[], None]) -> None:
        job_id = ""

        def runner() -> None:
            self._jobs.discard(job_id)
            try:
                func()
            except tk.TclError:
                pass   # widget was destroyed meanwhile

        job_id = self.after(ms, runner)
        self._jobs.add(job_id)

    def _cancel_jobs(self) -> None:
        for job_id in list(self._jobs):
            try:
                self.after_cancel(job_id)
            except tk.TclError:
                pass
        self._jobs.clear()

    def _fade_text(self, label: ctk.CTkLabel, start: str, end: str,
                   steps: int = 8, interval: int = 28) -> None:
        for i in range(steps + 1):
            colour = lerp_color(start, end, i / steps)
            self._later(i * interval, lambda c=colour: label.configure(text_color=c))

    def _set_status(self, message: str, kind: str = "info") -> None:
        colour = {"info": MUTED, "ok": SUCCESS, "error": ERROR}[kind]
        self.status_label.configure(text=message, text_color=colour)
        if self._status_job is not None:
            try:
                self.after_cancel(self._status_job)
            except tk.TclError:
                pass
        if kind != "info":
            self._status_job = self.after(
                5000, lambda: self.status_label.configure(text="", text_color=MUTED))

    def _set_actions(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        for button in (self.again_button, self.copy_button, self.save_button):
            button.configure(state=state)

    # ------------------------------------------------------------------
    # Result display + animation
    # ------------------------------------------------------------------
    def _show_placeholder(self) -> None:
        self.letter_label.configure(text="?", text_color=MUTED)
        self.title_label.configure(text="Ready when you are", text_color=TEXT_SOFT)
        self.tagline_label.configure(text="Enter two people and press Calculate FLAMES.")
        self.people_label.configure(text="")
        self.details_label.configure(text="")
        self._clear_scenarios()
        ctk.CTkLabel(
            self.scenario_scroll, text="Your fictional future stories will appear here.",
            font=self.fonts["body"], text_color=MUTED).grid(row=0, column=0, pady=40)

    def _clear_scenarios(self) -> None:
        self._scenario_labels.clear()
        for child in self.scenario_scroll.winfo_children():
            child.destroy()
        try:
            self.scenario_scroll._parent_canvas.yview_moveto(0)
        except (AttributeError, tk.TclError):
            pass

    def _show_result(self, p1: Person, p2: Person, result: FlamesResult) -> None:
        self._cancel_jobs()
        self._current = (p1, p2, result)
        self._set_actions(False)
        self.calc_button.configure(state="disabled")
        self._clear_scenarios()

        self.title_label.configure(text="Counting the letters...", text_color=MUTED)
        self.tagline_label.configure(text="")
        self.people_label.configure(text="")
        self.details_label.configure(text="")

        self._spin_letters(result, step=0, total=22)

    def _spin_letters(self, result: FlamesResult, step: int, total: int) -> None:
        if step >= total:
            self._finish_result(result)
            return
        letter = random.choice(FLAMES_LETTERS)
        self.letter_label.configure(text=letter, text_color=LETTER_COLORS[letter])
        delay = 40 + int(0.25 * step * step)
        self._later(delay, lambda: self._spin_letters(result, step + 1, total))

    def _finish_result(self, result: FlamesResult) -> None:
        p1, p2, _ = self._current  # type: ignore[misc]
        colour = LETTER_COLORS[result.letter]
        self.letter_label.configure(text=result.letter, text_color=colour)
        self.title_label.configure(text=result.relationship)
        self.tagline_label.configure(text=result.tagline)
        self._fade_text(self.title_label, CARD, colour, steps=10)
        self._fade_text(self.tagline_label, CARD, TEXT_SOFT, steps=10)

        self.people_label.configure(
            text=f"{p1.name}  -  {p1.gender}, {p1.age}, {p1.country}\n"
                 f"{p2.name}  -  {p2.gender}, {p2.age}, {p2.country}")
        extra = ""
        if result.remaining_count != result.counting_number:
            extra = f" (identical names: counted a full lap of {result.counting_number})"
        self.details_label.configure(
            text=f"Common letters cancelled: {result.common_letters}   |   "
                 f"Remaining: {result.remaining_count}{extra}\n"
                 f"Elimination: {result.elimination_text()}")
        self._pulse_letter(colour, 0)

        self._scenarios = self.generator.generate(p1, p2, result)
        self._later(450, lambda: self._reveal_scenarios(self._scenarios, announce=True))

    def _pulse_letter(self, colour: str, step: int) -> None:
        if step > 12:
            self.letter_label.configure(text_color=colour)
            return
        glow = lerp_color(colour, "#ffffff", 0.55 * abs(math.sin(step * 0.55)))
        self.letter_label.configure(text_color=glow)
        self._later(40, lambda: self._pulse_letter(colour, step + 1))

    def _reveal_scenarios(self, scenarios: List[Scenario], announce: bool = False) -> None:
        self._clear_scenarios()
        for i, scenario in enumerate(scenarios):
            self._later(i * 140, lambda i=i, s=scenario: self._add_scenario_card(i, s))
        self._later(len(scenarios) * 140 + 80, lambda: self._reveal_done(announce))

    def _reveal_done(self, announce: bool) -> None:
        self._set_actions(True)
        self.calc_button.configure(state="normal")
        if announce:
            self._set_status("Result ready - scroll through your fictional future!", "ok")

    def _add_scenario_card(self, index: int, scenario: Scenario) -> None:
        accent = PURPLE if index % 2 == 0 else BLUE
        card = ctk.CTkFrame(self.scenario_scroll, corner_radius=14, fg_color=CARD_ALT,
                            border_width=1, border_color=BORDER)
        card.grid(row=index, column=0, sticky="ew", padx=6, pady=5)
        card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(card, text=f"{index + 1:02d}", width=34, height=24, corner_radius=10,
                     fg_color=accent, text_color="white", font=self.fonts["small"]).grid(
            row=0, column=0, padx=(12, 8), pady=(10, 0), sticky="w")
        ctk.CTkLabel(card, text=scenario.title, font=self.fonts["h3"], text_color=TEXT,
                     anchor="w").grid(row=0, column=1, sticky="w", pady=(10, 0))

        body = ctk.CTkLabel(card, text=scenario.text, font=self.fonts["body"],
                            text_color=CARD_ALT, anchor="w", justify="left",
                            wraplength=self._wrap)
        body.grid(row=1, column=0, columnspan=2, sticky="w", padx=14, pady=(4, 12))
        self._scenario_labels.append(body)
        self._fade_text(body, CARD_ALT, TEXT_SOFT, steps=8)

    # ------------------------------------------------------------------
    # Button handlers
    # ------------------------------------------------------------------
    def on_calculate(self) -> None:
        if str(self.calc_button.cget("state")) == "disabled":
            return
        p1 = self.card1.collect()
        p2 = self.card2.collect()
        if p1 is None or p2 is None:
            self._set_status("Please fix the highlighted fields.", "error")
            return
        try:
            result = self.calculator.calculate(p1, p2)
            self._show_result(p1, p2, result)
        except Exception as exc:  # defensive: never crash the UI
            self.calc_button.configure(state="normal")
            self._set_status(f"Could not calculate: {exc}", "error")
            return
        self._set_status("Calculating...", "info")

    def on_generate_again(self) -> None:
        if self._current is None:
            return
        p1, p2, result = self._current
        try:
            self._scenarios = self.generator.generate(p1, p2, result)
        except Exception as exc:
            self._set_status(f"Could not generate scenarios: {exc}", "error")
            return
        self._cancel_jobs()
        self._set_actions(False)
        self.calc_button.configure(state="disabled")
        self._reveal_scenarios(self._scenarios)
        self._set_status("Fresh fictional stories generated.", "ok")

    def on_clear(self) -> None:
        self._cancel_jobs()
        self.card1.clear()
        self.card2.clear()
        self._current = None
        self._scenarios = []
        self.calc_button.configure(state="normal")
        self._set_actions(False)
        self._show_placeholder()
        self._set_status("Everything cleared.", "ok")

    def _report(self) -> Optional[str]:
        if self._current is None:
            return None
        p1, p2, result = self._current
        return format_report(p1, p2, result, self._scenarios)

    def on_copy(self) -> None:
        report = self._report()
        if report is None:
            self._set_status("Nothing to copy yet.", "error")
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(report)
            self.update()    # keep clipboard contents after the app closes
        except tk.TclError as exc:
            self._set_status(f"Could not copy to clipboard: {exc}", "error")
            return
        self._set_status("Results copied to clipboard.", "ok")

    def on_save(self) -> None:
        report = self._report()
        if report is None or self._current is None:
            self._set_status("Nothing to save yet.", "error")
            return
        p1, p2, _ = self._current
        stem = re.sub(r"[^A-Za-z0-9]+", "_", f"{p1.first_name}_{p2.first_name}").strip("_") or "result"
        path = filedialog.asksaveasfilename(
            title="Save MAX FLAMES results", defaultextension=".txt",
            initialfile=f"max_flames_{stem}.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(report)
        except OSError as exc:
            self._set_status(f"Could not save file: {exc}", "error")
            return
        self._set_status(f"Saved to {path}", "ok")
