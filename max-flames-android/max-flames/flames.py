"""FLAMES logic for MAX FLAMES.

This module contains everything that is *not* user interface:
  * data models (Person, FlamesResult)
  * input validation
  * the traditional FLAMES elimination algorithm
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import List, Tuple

FLAMES_LETTERS = "FLAMES"

RELATIONSHIPS = {
    "F": "Friends",
    "L": "Lovers",
    "A": "Affection",
    "M": "Marriage",
    "E": "Enemies",
    "S": "Siblings",
}

TAGLINES = {
    "F": "A bond built on laughter, loyalty and shared snacks.",
    "L": "Sparks are flying - this one has real chemistry.",
    "A": "Warm, caring and quietly devoted to each other.",
    "M": "Wedding bells are ringing in this fictional universe.",
    "E": "Fierce rivals - the drama will be legendary.",
    "S": "A family-style bond that nothing can break.",
}

GENDERS = ("Boy", "Girl", "Other")

MIN_AGE = 1
MAX_AGE = 120
MAX_NAME_LENGTH = 40

COUNTRIES = [
    "Afghanistan", "Albania", "Algeria", "Argentina", "Armenia", "Australia",
    "Austria", "Azerbaijan", "Bahrain", "Bangladesh", "Belarus", "Belgium",
    "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil",
    "Bulgaria", "Cambodia", "Cameroon", "Canada", "Chile", "China", "Colombia",
    "Costa Rica", "Croatia", "Cuba", "Cyprus", "Czech Republic", "Denmark",
    "Dominican Republic", "Ecuador", "Egypt", "El Salvador", "Estonia",
    "Ethiopia", "Fiji", "Finland", "France", "Georgia", "Germany", "Ghana",
    "Greece", "Guatemala", "Haiti", "Honduras", "Hungary", "Iceland", "India",
    "Indonesia", "Iran", "Iraq", "Ireland", "Israel", "Italy", "Jamaica",
    "Japan", "Jordan", "Kazakhstan", "Kenya", "Kuwait", "Laos", "Latvia",
    "Lebanon", "Libya", "Lithuania", "Luxembourg", "Madagascar", "Malaysia",
    "Maldives", "Malta", "Mauritius", "Mexico", "Moldova", "Mongolia",
    "Morocco", "Mozambique", "Myanmar", "Namibia", "Nepal", "Netherlands",
    "New Zealand", "Nicaragua", "Nigeria", "North Korea", "North Macedonia",
    "Norway", "Oman", "Pakistan", "Palestine", "Panama", "Paraguay", "Peru",
    "Philippines", "Poland", "Portugal", "Qatar", "Romania", "Russia", "Rwanda",
    "Saudi Arabia", "Senegal", "Serbia", "Singapore", "Slovakia", "Slovenia",
    "Somalia", "South Africa", "South Korea", "Spain", "Sri Lanka", "Sudan",
    "Sweden", "Switzerland", "Syria", "Taiwan", "Tanzania", "Thailand",
    "Tunisia", "Turkey", "Uganda", "Ukraine", "United Arab Emirates",
    "United Kingdom", "United States", "Uruguay", "Uzbekistan", "Venezuela",
    "Vietnam", "Yemen", "Zambia", "Zimbabwe", "Other",
]

_COUNTRY_LOOKUP = {c.lower(): c for c in COUNTRIES}


# --------------------------------------------------------------------------
# Models
# --------------------------------------------------------------------------
class FieldError(ValueError):
    """Raised when a single input field is invalid."""


@dataclass(frozen=True)
class Person:
    name: str
    gender: str
    age: int
    country: str

    @property
    def first_name(self) -> str:
        return self.name.split()[0]

    def describe(self) -> str:
        return f"{self.name} ({self.gender}, age {self.age}, {self.country})"


@dataclass(frozen=True)
class FlamesResult:
    letter: str                      # F, L, A, M, E or S
    relationship: str                # e.g. "Lovers", "Brothers", "Sisters"
    cleaned_name1: str               # letters only, lowercase
    cleaned_name2: str
    common_letters: str              # e.g. "A, M, N"
    cancelled_pairs: int
    remaining_count: int             # letters left after cancelling
    counting_number: int             # number actually used for elimination
    elimination_order: Tuple[str, ...]   # letters removed, in order

    @property
    def tagline(self) -> str:
        return TAGLINES[self.letter]

    def elimination_text(self) -> str:
        removed = " -> ".join(self.elimination_order)
        return f"{removed}  =>  {self.letter}" if removed else self.letter


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------
def validate_name(raw: str) -> str:
    name = re.sub(r"\s+", " ", (raw or "").strip())
    if not name:
        raise FieldError("Please enter a name.")
    if len(name) > MAX_NAME_LENGTH:
        raise FieldError(f"Name must be at most {MAX_NAME_LENGTH} characters.")
    if not any(ch.isalpha() for ch in name):
        raise FieldError("Name must contain letters.")
    if any(not (ch.isalpha() or ch in " .'-") for ch in name):
        raise FieldError("Use only letters, spaces, . ' or - in names.")
    if name.islower():
        name = name.title()
    return name


def validate_gender(raw: str) -> str:
    if raw not in GENDERS:
        raise FieldError("Please select a gender.")
    return raw


def validate_age(raw: str) -> int:
    text = (raw or "").strip()
    if not text:
        raise FieldError("Please enter an age.")
    if not re.fullmatch(r"[0-9]+", text):
        raise FieldError("Age must be a whole number.")
    age = int(text)
    if not MIN_AGE <= age <= MAX_AGE:
        raise FieldError(f"Age must be between {MIN_AGE} and {MAX_AGE}.")
    return age


def validate_country(raw: str) -> str:
    text = (raw or "").strip()
    if not text:
        raise FieldError("Please select a country.")
    country = _COUNTRY_LOOKUP.get(text.lower())
    if country is None:
        raise FieldError("Pick a country from the list (or choose 'Other').")
    return country


# --------------------------------------------------------------------------
# Algorithm
# --------------------------------------------------------------------------
def sibling_label(gender1: str, gender2: str) -> str:
    """Special S rules: Boy+Boy = Brothers, Girl+Girl = Sisters, else Siblings."""
    if gender1 == "Boy" and gender2 == "Boy":
        return "Brothers"
    if gender1 == "Girl" and gender2 == "Girl":
        return "Sisters"
    return "Siblings"


class FlamesCalculator:
    """Implements the traditional FLAMES elimination game."""

    @staticmethod
    def clean_name(name: str) -> str:
        return "".join(ch for ch in name.lower() if ch.isalpha())

    @staticmethod
    def count_remaining(name1: str, name2: str) -> Tuple[int, List[str]]:
        """Cancel common letters (multiset style) and return the leftover count
        together with the list of cancelled letters."""
        c1, c2 = Counter(name1), Counter(name2)
        common = c1 & c2
        cancelled = sorted(common.elements())
        remaining = (len(name1) - len(cancelled)) + (len(name2) - len(cancelled))
        return remaining, cancelled

    @staticmethod
    def eliminate(count: int) -> Tuple[str, Tuple[str, ...]]:
        """Run the circular elimination with the given counting number.

        Returns (winning letter, letters in the order they were removed).
        """
        if count < 1:
            raise ValueError("Counting number must be at least 1.")
        letters = list(FLAMES_LETTERS)
        removed: List[str] = []
        start = 0
        while len(letters) > 1:
            index = (start + count - 1) % len(letters)
            removed.append(letters.pop(index))
            start = index % len(letters)
        return letters[0], tuple(removed)

    def calculate(self, person1: Person, person2: Person) -> FlamesResult:
        n1 = self.clean_name(person1.name)
        n2 = self.clean_name(person2.name)
        if not n1 or not n2:
            raise ValueError("Both names must contain at least one letter.")

        remaining, cancelled = self.count_remaining(n1, n2)

        # Identical names cancel completely (0 left). Tradition has no answer
        # for that, so we use one full lap (6) around the FLAMES circle.
        counting_number = remaining if remaining > 0 else len(FLAMES_LETTERS)

        letter, removed = self.eliminate(counting_number)

        relationship = RELATIONSHIPS[letter]
        if letter == "S":
            relationship = sibling_label(person1.gender, person2.gender)

        return FlamesResult(
            letter=letter,
            relationship=relationship,
            cleaned_name1=n1,
            cleaned_name2=n2,
            common_letters=", ".join(ch.upper() for ch in cancelled) or "none",
            cancelled_pairs=len(cancelled),
            remaining_count=remaining,
            counting_number=counting_number,
            elimination_order=removed,
        )
