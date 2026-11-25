"""MAX FLAMES Android application entry point (Kivy)."""
from __future__ import annotations

import os
import re
from typing import Optional

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import FadeTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.storage.jsonstore import JsonStore
from kivy.utils import platform
from kivy.lang import Builder

from flames import (
    COUNTRIES, GENDERS, FieldError, FlamesCalculator, Person,
    validate_age, validate_country, validate_gender, validate_name,
)
from scenarios import DISCLAIMER, Scenario, ScenarioGenerator, format_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PALETTE = {
    "bg": (0.025, 0.023, 0.045, 1),
    "surface": (0.070, 0.065, 0.110, 1),
    "surface2": (0.095, 0.085, 0.150, 1),
    "purple": (0.56, 0.32, 0.98, 1),
    "purple_dark": (0.34, 0.16, 0.67, 1),
    "violet": (0.72, 0.53, 1, 1),
    "text": (0.96, 0.95, 1, 1),
    "muted": (0.61, 0.59, 0.70, 1),
    "border": (0.19, 0.17, 0.28, 1),
    "error": (1, 0.39, 0.48, 1),
    "success": (0.35, 0.86, 0.61, 1),
}
LETTER_COLORS = {
    "F": (0.25, 0.78, 1, 1), "L": (1, 0.43, 0.72, 1),
    "A": (0.75, 0.52, 1, 1), "M": (1, 0.75, 0.27, 1),
    "E": (1, 0.42, 0.43, 1), "S": (0.22, 0.84, 0.75, 1),
}

Builder.load_file(os.path.join(BASE_DIR, "ui.kv"))


def rgba(value):
    return PALETTE.get(value, value)


def make_label(text="", size=14, color="text", bold=False, halign="left", valign="middle"):
    label = Label(
        text=text, font_size=sp(size), color=rgba(color), bold=bold,
        halign=halign, valign=valign, size_hint_y=None,
    )
    label.bind(width=lambda obj, width: setattr(obj, "text_size", (max(0, width), None)))
    label.bind(texture_size=lambda obj, size: setattr(obj, "height", max(dp(20), size[1])))
    return label


class Surface(BoxLayout):
    """Rounded dark card surface sized from its children."""
    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", dp(16))
        kwargs.setdefault("spacing", dp(10))
        kwargs.setdefault("size_hint_y", None)
        super().__init__(**kwargs)
        self.bind(minimum_height=self.setter("height"))
        self.bind(pos=self._draw, size=self._draw)
        with self.canvas.before:
            self._color = Color(*PALETTE["surface"])
            self._shape = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(20)])
            self._outline_color = Color(*PALETTE["border"])
            self._outline = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(20)), width=0.8)

    def _draw(self, *_):
        self._shape.pos, self._shape.size = self.pos, self.size
        self._outline.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(20))


class AppButton(Button):
    def __init__(self, text="", tone="primary", **kwargs):
        kwargs.setdefault("size_hint_y", None)
        kwargs.setdefault("height", dp(50))
        kwargs.setdefault("font_size", sp(14))
        kwargs.setdefault("bold", True)
        kwargs.setdefault("color", PALETTE["text"])
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        super().__init__(text=text, **kwargs)
        self.tone = tone
        self.bind(pos=self._draw, size=self._draw)
        with self.canvas.before:
            self._tone_color = Color(*self._tone())
            self._shape = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(16)])

    def _tone(self):
        if self.tone == "primary":
            return PALETTE["purple_dark"]
        if self.tone == "secondary":
            return PALETTE["surface2"]
        if self.tone == "quiet":
            return (0, 0, 0, 0)
        return PALETTE["purple"]

    def _draw(self, *_):
        self._shape.pos, self._shape.size = self.pos, self.size
        self._tone_color.rgba = self._tone()


class FlameMark(Image):
    """Temporary generic app icon; replace with the supplied studio logo."""
    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint", (None, None))
        kwargs.setdefault("size", (dp(112), dp(112)))
        kwargs.setdefault("source", os.path.join(BASE_DIR, "assets", "app_icon.png"))
        kwargs.setdefault("fit_mode", "contain")
        super().__init__(**kwargs)


class ChoiceModal(ModalView):
    def __init__(self, title, values, on_select, searchable=False, **kwargs):
        super().__init__(size_hint=(.92, .84), background_color=(0, 0, 0, .68), **kwargs)
        self.values = list(values)
        self.on_select = on_select
        self.searchable = searchable
        self.root_box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(16))
        self.root_box.canvas.before.clear()
        with self.root_box.canvas.before:
            self._bg = Color(*PALETTE["surface"])
            self._rect = RoundedRectangle(pos=self.root_box.pos, size=self.root_box.size, radius=[dp(22)])
        self.root_box.bind(pos=self._resize_bg, size=self._resize_bg)
        self.root_box.add_widget(make_label(title, 19, "text", True))
        if searchable:
            self.search = Factory.DarkInput(hint_text="Search countries", size_hint_y=None, height=dp(48))
            self.search.bind(text=self._filter)
            self.root_box.add_widget(self.search)
        self.list_scroll = ScrollView(do_scroll_x=False)
        self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(5), padding=(0, dp(4)))
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.list_scroll.add_widget(self.list_box)
        self.root_box.add_widget(self.list_scroll)
        self.add_widget(self.root_box)
        self._populate(self.values)

    def _resize_bg(self, *_):
        self._rect.pos, self._rect.size = self.root_box.pos, self.root_box.size

    def _filter(self, _obj, value):
        term = value.strip().lower()
        self._populate([country for country in self.values if term in country.lower()][:80])

    def _populate(self, values):
        self.list_box.clear_widgets()
        for value in values:
            button = AppButton(text=value, tone="secondary", height=dp(44), halign="left")
            button.bind(on_release=lambda _btn, item=value: self._choose(item))
            self.list_box.add_widget(button)

    def _choose(self, value):
        self.dismiss()
        self.on_select(value)
        App.get_running_app().play_sound("click")


class PersonCard(Surface):
    def __init__(self, title, accent, **kwargs):
        super().__init__(**kwargs)
        self.title = title
        self.accent = accent
        head = BoxLayout(size_hint_y=None, height=dp(30))
        self.title_label = make_label(title, 17, "violet", True)
        head.add_widget(self.title_label)
        self.add_widget(head)
        self.add_widget(make_label("NAME", 10, "muted", True))
        self.name_input = Factory.DarkInput(hint_text="Enter a name", size_hint_y=None, height=dp(50))
        self.add_widget(self.name_input)
        self.add_widget(make_label("GENDER", 10, "muted", True))
        self.gender_button = AppButton(text="Choose gender", tone="secondary", height=dp(48))
        self.gender_value = ""
        self.gender_button.bind(on_release=self.open_gender)
        self.add_widget(self.gender_button)
        row = BoxLayout(size_hint_y=None, height=dp(78), spacing=dp(10))
        age_wrap = BoxLayout(orientation="vertical", spacing=dp(4))
        age_wrap.add_widget(make_label("AGE", 10, "muted", True))
        self.age_input = Factory.DarkInput(hint_text="Age", input_filter="int", size_hint_y=None, height=dp(50))
        age_wrap.add_widget(self.age_input)
        country_wrap = BoxLayout(orientation="vertical", spacing=dp(4))
        country_wrap.add_widget(make_label("COUNTRY", 10, "muted", True))
        self.country_button = AppButton(text="Choose", tone="secondary", height=dp(50))
        self.country_value = ""
        self.country_button.bind(on_release=self.open_country)
        country_wrap.add_widget(self.country_button)
        row.add_widget(age_wrap)
        row.add_widget(country_wrap)
        self.add_widget(row)
        self.error_label = make_label("", 11, "error")
        self.add_widget(self.error_label)

    def open_gender(self, *_):
        ChoiceModal("Select gender", GENDERS, self._set_gender).open()

    def _set_gender(self, value):
        self.gender_value = value
        self.gender_button.text = value

    def open_country(self, *_):
        ChoiceModal("Select country", COUNTRIES, self._set_country, searchable=True).open()

    def _set_country(self, value):
        self.country_value = value
        self.country_button.text = value

    def collect(self) -> Person:
        errors = []
        values = {}
        checks = [
            ("name", lambda: validate_name(self.name_input.text)),
            ("gender", lambda: validate_gender(self.gender_value)),
            ("age", lambda: validate_age(self.age_input.text)),
            ("country", lambda: validate_country(self.country_value)),
        ]
        for key, check in checks:
            try:
                values[key] = check()
            except FieldError as exc:
                errors.append(str(exc))
        self.error_label.text = "\n".join(errors)
        if errors:
            raise FieldError("Please correct the highlighted profile fields.")
        self.country_value = values["country"]
        self.country_button.text = self.country_value
        return Person(values["name"], values["gender"], values["age"], self.country_value)

    def clear(self):
        self.name_input.text = ""
        self.age_input.text = ""
        self.gender_value = ""
        self.country_value = ""
        self.gender_button.text = "Choose gender"
        self.country_button.text = "Choose"
        self.error_label.text = ""


class SplashScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=(dp(24), dp(60)), spacing=dp(16))
        layout.add_widget(Label())
        mark = FlameMark()
        mark.pos_hint = {"center_x": .5}
        self.mark = mark
        layout.add_widget(mark)
        title = make_label("MAX FLAMES", 28, "text", True, "center")
        title.size_hint_y = None
        title.height = dp(44)
        title.opacity = 0
        self.title = title
        layout.add_widget(title)
        sub = make_label("A little spark of fictional fun", 13, "muted", False, "center")
        layout.add_widget(sub)
        layout.add_widget(Label())
        self.add_widget(layout)
        self.opacity = 0

    def animate(self):
        self.opacity = 0
        self.title.opacity = 0
        Animation(opacity=1, duration=.75).start(self)
        Animation(width=dp(124), height=dp(124), duration=.85, transition="out_back").start(self.mark)
        Clock.schedule_once(lambda _dt: Animation(opacity=1, duration=.5).start(self.title), .55)


class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical", padding=(dp(18), dp(12)), spacing=dp(12))
        top = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        top.add_widget(make_label("MAX FLAMES", 20, "text", True))
        settings = AppButton(text="Settings", tone="quiet", size_hint_x=None, width=dp(94), height=dp(42))
        settings.bind(on_release=lambda *_: self.go_settings())
        top.add_widget(settings)
        outer.add_widget(top)
        intro = make_label("Two names. One playful result.", 14, "muted")
        outer.add_widget(intro)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(12), padding=(0, dp(2), 0, dp(12)))
        self.content.bind(minimum_height=self.content.setter("height"))
        self.card1 = PersonCard("PERSON 1", "purple")
        self.card2 = PersonCard("PERSON 2", "violet")
        self.content.add_widget(self.card1)
        self.content.add_widget(self.card2)
        scroll.add_widget(self.content)
        outer.add_widget(scroll)
        self.status = make_label("Works fully offline. Stories are fictional entertainment.", 11, "muted", False, "center")
        outer.add_widget(self.status)
        actions = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(9))
        self.calc_button = AppButton(text="CALCULATE FLAMES", tone="primary")
        self.calc_button.bind(on_release=self.calculate)
        clear = AppButton(text="Clear", tone="secondary", size_hint_x=.34)
        clear.bind(on_release=lambda *_: self.clear())
        actions.add_widget(self.calc_button)
        actions.add_widget(clear)
        outer.add_widget(actions)
        self.add_widget(outer)

    def go_settings(self):
        App.get_running_app().play_sound("navigation")
        self.manager.current = "settings"

    def calculate(self, *_):
        app = App.get_running_app()
        try:
            p1 = self.card1.collect()
            p2 = self.card2.collect()
            result = app.calculator.calculate(p1, p2)
            scenarios = app.generator.generate(p1, p2, result)
        except FieldError:
            self.status.text = "Please complete both profiles with valid details."
            self.status.color = PALETTE["error"]
            app.play_sound("click")
            return
        except Exception as exc:
            self.status.text = "Could not calculate: " + str(exc)
            self.status.color = PALETTE["error"]
            return
        self.status.text = "Your fictional result is ready."
        self.status.color = PALETTE["success"]
        app.current_result = (p1, p2, result)
        app.current_scenarios = scenarios
        app.play_sound("calculate")
        app.show_result(reveal=True)

    def clear(self):
        self.card1.clear()
        self.card2.clear()
        self.status.text = "Profiles cleared. Ready for another calculation."
        self.status.color = PALETTE["muted"]
        App.get_running_app().play_sound("click")


class ResultScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical", padding=(dp(16), dp(10)), spacing=dp(10))
        top = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(8))
        back = AppButton(text="Back", tone="quiet", size_hint_x=None, width=dp(88), height=dp(42))
        back.bind(on_release=lambda *_: self.go_home())
        top.add_widget(back)
        top.add_widget(make_label("YOUR RESULT", 17, "text", True, "center"))
        settings = AppButton(text="Settings", tone="quiet", size_hint_x=None, width=dp(82), height=dp(42))
        settings.bind(on_release=lambda *_: self.go_settings())
        top.add_widget(settings)
        outer.add_widget(top)
        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(11), padding=(0, 0, 0, dp(14)))
        self.body.bind(minimum_height=self.body.setter("height"))
        self.scroll.add_widget(self.body)
        outer.add_widget(self.scroll)
        self.add_widget(outer)
        self.scenario_holder = None

    def go_home(self):
        App.get_running_app().play_sound("navigation")
        self.manager.current = "home"

    def go_settings(self):
        App.get_running_app().play_sound("navigation")
        self.manager.current = "settings"

    def populate(self, p1: Person, p2: Person, result, scenarios, reveal=False):
        self.body.clear_widgets()
        card = Surface(padding=dp(18), spacing=dp(6))
        self.letter_label = make_label(result.letter, 70, LETTER_COLORS[result.letter], True, "center")
        card.add_widget(self.letter_label)
        card.add_widget(make_label(result.relationship, 24, "text", True, "center"))
        card.add_widget(make_label(result.tagline, 13, "muted", False, "center"))
        card.add_widget(make_label(f"{p1.name}  ·  {p2.name}", 15, "violet", True, "center"))
        card.add_widget(make_label(f"{p1.gender}, {p1.age} · {p1.country}\n{p2.gender}, {p2.age} · {p2.country}", 12, "muted", False, "center"))
        extra = " (full lap used for identical names)" if result.remaining_count != result.counting_number else ""
        card.add_widget(make_label(f"Common letters: {result.common_letters}   ·   Remaining: {result.remaining_count}{extra}\nElimination: {result.elimination_text()}", 11, "muted", False, "center"))
        self.body.add_widget(card)

        action_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(7))
        copy = AppButton(text="Copy", tone="secondary")
        copy.bind(on_release=lambda *_: App.get_running_app().copy_result())
        share = AppButton(text="Share", tone="secondary")
        share.bind(on_release=lambda *_: App.get_running_app().share_result())
        again = AppButton(text="Generate again", tone="primary")
        again.bind(on_release=lambda *_: App.get_running_app().regenerate())
        action_row.add_widget(copy)
        action_row.add_widget(share)
        action_row.add_widget(again)
        self.body.add_widget(action_row)
        self.feedback = make_label("", 11, "success", False, "center")
        self.feedback.height = 0
        self.feedback.opacity = 0
        self.body.add_widget(self.feedback)

        self.body.add_widget(make_label("10 FICTIONAL FUTURE SCENARIOS", 15, "text", True))
        self.body.add_widget(make_label(DISCLAIMER, 11, "muted"))
        self.scenario_holder = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8))
        self.scenario_holder.bind(minimum_height=self.scenario_holder.setter("height"))
        self.body.add_widget(self.scenario_holder)
        self._render_scenarios(scenarios)
        if reveal:
            self.letter_label.opacity = 0
            self.letter_label.font_size = sp(54)
            Clock.schedule_once(
                lambda _dt: Animation(opacity=1, font_size=sp(70), duration=.55, transition="out_back").start(self.letter_label),
                .06,
            )

    def _render_scenarios(self, scenarios):
        self.scenario_holder.clear_widgets()
        for index, scenario in enumerate(scenarios, 1):
            item = Surface(padding=(dp(14), dp(11)), spacing=dp(5))
            item.add_widget(make_label(f"{index:02d}  {scenario.title}", 13, "violet", True))
            item.add_widget(make_label(scenario.text, 12, "text"))
            self.scenario_holder.add_widget(item)

    def set_feedback(self, message):
        self.feedback.text = message
        self.feedback.height = dp(24) if message else 0
        self.feedback.opacity = 1 if message else 0


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical", padding=(dp(18), dp(12)), spacing=dp(14))
        top = BoxLayout(size_hint_y=None, height=dp(46))
        back = AppButton(text="Back", tone="quiet", size_hint_x=None, width=dp(90), height=dp(42))
        back.bind(on_release=lambda *_: self.go_home())
        top.add_widget(back)
        top.add_widget(make_label("SETTINGS", 18, "text", True, "center"))
        top.add_widget(WidgetSpacer())
        outer.add_widget(top)
        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(12), padding=(0, 0, 0, dp(16)))
        content.bind(minimum_height=content.setter("height"))
        sound_card = Surface()
        sound_card.add_widget(make_label("Sound effects", 17, "text", True))
        sound_card.add_widget(make_label("Short, original tones for startup, buttons, calculation and results.", 12, "muted"))
        self.sound_toggle = ToggleRow("Enable sound effects", active=True)
        self.sound_toggle.bind(active=lambda _o, value: App.get_running_app().set_setting("sound_enabled", value))
        sound_card.add_widget(self.sound_toggle)
        sound_card.add_widget(make_label("Volume", 11, "muted", True))
        self.volume = Slider(min=0, max=1, value=.35, size_hint_y=None, height=dp(36))
        self.volume.bind(value=lambda _o, value: App.get_running_app().set_setting("volume", round(value, 2)))
        sound_card.add_widget(self.volume)
        content.add_widget(sound_card)

        app_card = Surface()
        app_card.add_widget(make_label("Startup animation", 17, "text", True))
        self.animation_toggle = ToggleRow("Show startup animation", active=True)
        self.animation_toggle.bind(active=lambda _o, value: App.get_running_app().set_setting("startup_animation", value))
        app_card.add_widget(self.animation_toggle)
        app_card.add_widget(make_label("About MAX FLAMES", 15, "violet", True))
        app_card.add_widget(make_label("A fully offline FLAMES game with randomized fictional stories. It is entertainment only, not a real prediction.", 12, "muted"))
        app_card.add_widget(make_label("Version 1.0.0  ·  Max Studios", 12, "muted"))
        app_card.add_widget(make_label("Privacy: profile details are processed on this device and are not uploaded. No account or internet connection is needed.", 12, "muted"))
        content.add_widget(app_card)
        scroll.add_widget(content)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def go_home(self):
        App.get_running_app().play_sound("navigation")
        self.manager.current = "home"

    def on_pre_enter(self, *_):
        self.refresh()

    def refresh(self):
        app = App.get_running_app()
        self.sound_toggle.active = bool(app.get_setting("sound_enabled", True))
        self.animation_toggle.active = bool(app.get_setting("startup_animation", True))
        self.volume.value = float(app.get_setting("volume", .35))


class WidgetSpacer(Label):
    def __init__(self, **kwargs):
        super().__init__(text="", **kwargs)


class ToggleRow(BoxLayout):
    active = BooleanProperty(True)
    caption = StringProperty("")

    def __init__(self, caption, active=True, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None, height=dp(46), **kwargs)
        self.caption = caption
        self.active = active
        self.add_widget(make_label(caption, 13, "text"))
        self.switch = AppButton(
            text="ON" if active else "OFF", tone="primary" if active else "secondary",
            size_hint_x=None, width=dp(62), height=dp(38), font_size=sp(11),
        )
        self.switch.bind(on_release=self._toggle)
        self.add_widget(self.switch)

    def _toggle(self, *_):
        self.active = not self.active

    def on_active(self, _obj, value):
        if hasattr(self, "switch"):
            self.switch.text = "ON" if value else "OFF"
            self.switch.tone = "primary" if value else "secondary"
            if hasattr(self.switch, "_tone_color"):
                self.switch._tone_color.rgba = self.switch._tone()


class MaxFlamesApp(App):
    title = "MAX FLAMES"

    def build(self):
        Window.clearcolor = PALETTE["bg"]
        Window.softinput_mode = "below_target"
        self.calculator = FlamesCalculator()
        self.generator = ScenarioGenerator()
        self.current_result = None
        self.current_scenarios = []
        self.store = JsonStore(os.path.join(self.user_data_dir, "settings.json"))
        self._sounds = {}
        self.manager = ScreenManager(transition=FadeTransition(duration=.22))
        self.splash = SplashScreen(name="splash")
        self.home = MainScreen(name="home")
        self.result_screen = ResultScreen(name="result")
        self.settings_screen = SettingsScreen(name="settings")
        for screen in (self.splash, self.home, self.result_screen, self.settings_screen):
            self.manager.add_widget(screen)
        if self.get_setting("startup_animation", True):
            self.manager.current = "splash"
        else:
            self.manager.current = "home"
        return self.manager

    def on_start(self):
        if self.manager.current == "splash":
            self.splash.animate()
            self.play_sound("startup")
            Clock.schedule_once(lambda _dt: self._finish_splash(None), 2.35)

    def _finish_splash(self, _dt):
        if self.manager.current == "splash":
            self.manager.current = "home"
            self.play_sound("navigation")

    def on_resume(self):
        return True

    def get_setting(self, key, default):
        return self.store.get(key).get("value", default) if self.store.exists(key) else default

    def set_setting(self, key, value):
        self.store.put(key, value=value)

    def play_sound(self, name):
        if not self.get_setting("sound_enabled", True):
            return
        try:
            from kivy.core.audio import SoundLoader
            path = os.path.join(BASE_DIR, "sounds", name + ".wav")
            sound = self._sounds.get(name)
            if sound is None:
                sound = SoundLoader.load(path)
                if sound:
                    self._sounds[name] = sound
            if sound:
                sound.stop()
                sound.volume = max(0, min(1, float(self.get_setting("volume", .35))))
                sound.play()
        except Exception:
            # Audio is optional on devices that do not expose a compatible backend.
            return

    def show_result(self, reveal=False):
        p1, p2, result = self.current_result
        self.result_screen.populate(p1, p2, result, self.current_scenarios, reveal)
        self.manager.current = "result"
        if reveal:
            Clock.schedule_once(lambda _dt: self.play_sound("result"), .35)

    def report(self):
        if not self.current_result:
            return ""
        p1, p2, result = self.current_result
        return format_report(p1, p2, result, self.current_scenarios)

    def copy_result(self):
        text = self.report()
        if text:
            Clipboard.copy(text)
            self.result_screen.set_feedback("Results copied to clipboard.")
            self.play_sound("click")

    def share_result(self):
        text = self.report()
        if not text:
            return
        try:
            from plyer import share
            share.share(title="MAX FLAMES results", text=text)
            self.result_screen.set_feedback("Share sheet opened.")
        except Exception:
            Clipboard.copy(text)
            self.result_screen.set_feedback("Sharing unavailable; results copied instead.")
        self.play_sound("navigation")

    def regenerate(self):
        if not self.current_result:
            return
        p1, p2, result = self.current_result
        self.current_scenarios = self.generator.generate(p1, p2, result)
        self.play_sound("calculate")
        self.show_result(reveal=True)

    def on_stop(self):
        self._sounds.clear()


if __name__ == "__main__":
    MaxFlamesApp().run()
