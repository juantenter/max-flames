"""Randomized fictional future scenarios for MAX FLAMES.

Pure logic - no UI imports. Everything generated here is fictional
entertainment and is clearly labelled as such.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional

from flames import FlamesResult, Person

DISCLAIMER = (
    "FICTIONAL ENTERTAINMENT ONLY - these stories are randomly generated for "
    "fun and are NOT real predictions about anyone's future."
)

CATEGORIES = [
    ("marriage", "Future Marriage Prediction"),
    ("travel", "Travel Adventures"),
    ("wealth", "Wealth & Lifestyle"),
    ("friendship", "Friendship Moments"),
    ("argument", "Funny Arguments"),
    ("career", "Career Possibilities"),
    ("meeting", "Unexpected Meetings"),
    ("celebration", "Future Celebrations"),
    ("situation", "Funny Fictional Situations"),
    ("story", "Final Future Story"),
]

CITIES = [
    "Lisbon", "Kyoto", "Cape Town", "Reykjavik", "Buenos Aires", "Istanbul",
    "Vancouver", "Marrakech", "Singapore", "Prague", "Bali", "Sydney",
    "Cairo", "Rio de Janeiro", "Edinburgh", "Seoul", "Santorini", "Nairobi",
    "Hanoi", "Havana", "Venice", "Dubai", "Banff", "Queenstown",
]
FOODS = [
    "street-food noodles", "a suspiciously huge pizza", "mango ice cream",
    "spicy tacos", "buttery croissants", "a mountain of dumplings",
    "midnight pancakes", "mystery curry", "chocolate fondue", "giant samosas",
]
PETS = [
    "a one-eyed parrot", "a grumpy goat", "a very dramatic cat",
    "a tiny dragon-shaped lizard", "a chess-playing hamster",
    "a golden retriever with a passport", "a philosophical tortoise",
]
JOBS = [
    "a space-tourism guide", "a professional taste tester", "a robotics inventor",
    "a travelling chef", "a best-selling novelist", "a film director",
    "a game designer", "a marine biologist", "a stand-up comedian",
    "a cloud-architecture wizard", "a museum curator", "a drone photographer",
]
VENTURES = [
    "Snack Orbit", "Cloud Nine Bakery", "Lucky Llama Labs", "Pixel Pirates",
    "Moonlight Noodles", "Turbo Tortoise Travel", "The Giggle Factory",
    "Quantum Quesadillas",
]
GADGETS = [
    "a self-folding laundry robot", "talking sneakers", "a pocket-sized hologram",
    "a coffee machine that gives life advice", "a solar-powered skateboard",
    "an umbrella that predicts moods",
]
HOBBIES = [
    "pottery", "salsa dancing", "rock climbing", "baking disasters",
    "karaoke battles", "stargazing", "board-game tournaments", "kite flying",
]

# Neutral templates -----------------------------------------------------------
GENERIC: Dict[str, List[str]] = {
    "travel": [
        "In {year}, {a} and {b} get hopelessly lost in {city} and end up co-hosting a street party with {food} as the guest of honour.",
        "A spontaneous trip to {city} turns epic when {a} and {b} accidentally board a hot-air balloon with {pet} as the co-pilot.",
        "{origins}, so their first big adventure is a mega road trip ending in {city} - with a playlist both of them swear is the best ever.",
        "{a} and {b} decide to visit {city} for a weekend and stay for a year after discovering the best {food} on Earth.",
        "A sunrise hike near {city} goes wrong in the funniest way: the map is upside down, the snacks are gone, and the view is still perfect.",
        "{a} and {b} win a lucky draw and travel to {city}, where a local festival crowns them honorary mayors for one day.",
    ],
    "wealth": [
        "By {year}, {a} and {b} launch '{venture}', and {gadget} becomes their first surprise bestseller.",
        "The fictional pair end up owning a cosy home in {city} with a rooftop garden, a library wall and {pet} ruling the sofa.",
        "A viral idea about {gadget} makes {a} and {b} comfortably rich - and they celebrate by buying an absurd amount of {food}.",
        "{a} and {b} live a balanced, comfortable life: weekend farmers' markets, a tiny private cinema and a legendary snack cupboard.",
        "After years of clever saving, {a} and {b} build a dream workspace in {city} where every meeting includes {food}.",
        "Their startup '{venture}' nearly collapses, then is rescued by one very lucky tweet and {gadget}.",
    ],
    "career": [
        "{a} becomes {job_a} while {b} turns into {job_b}, and together they pitch the strangest-yet-brilliant project of {year}.",
        "At age {future_age_a}, {a} switches careers to become {job_a} and finally feels truly happy at work.",
        "At age {future_age_b}, {b} is invited to give a talk as {job_b} in {city} and opens with a joke about {food}.",
        "{a} and {b} collaborate on a project that mixes {job_a} skills with {job_b} talent - critics call it 'wonderfully weird'.",
        "A surprise promotion lands {a} a dream role as {job_a}; {b} celebrates by designing a ridiculous trophy shaped like {food}.",
        "In a plot twist, {b} and {a} swap careers for a day and discover that being {job_b} is much harder than it looks.",
    ],
    "meeting": [
        "In {year}, {a} and {b} bump into each other in {city} - both holding the very last jar of {food}.",
        "A delayed flight forces {a} and {b} to share a tiny airport table, and a three-hour conversation changes the story.",
        "{a} and {b} meet again at a friend's wedding and realise they have been wearing the same lucky colours for years.",
        "While walking {pet} in a park, {a} meets {b}, who is chasing the very same {pet}. Chaos and laughter follow.",
        "A mysterious message in a library book leads {a} and {b} to meet in {city}; the 'treasure' is a coupon for {food}.",
        "In the middle of a rainstorm, {a} shares an umbrella with a stranger who turns out to be a friend of {b}'s cousin.",
    ],
    "celebration": [
        "In {year}, {a} and {b} throw a surprise party in {city} where the cake is shaped like {gadget} and {pet} steals the spotlight.",
        "A giant lantern festival fills the sky; {a} and {b} dance until sunrise, then eat {food} on the rooftop.",
        "{a} turns {future_age_a} and {b} organises a treasure hunt across {city} that ends in a mountain of {food}.",
        "The two co-host a festival of {hobby} that grows from ten guests to ten thousand in a single summer.",
        "A big family reunion turns into a talent show where {a} and {b} perform a heroic duet that nobody will ever forget.",
        "At a new-year countdown in {city}, {a} and {b} make a hilarious pledge to stop arguing about {food} (they fail by January 2nd).",
    ],
    "situation": [
        "{a} and {b} accidentally become mascots for a snack brand after a photo of them with {food} goes viral.",
        "A time-travelling postman delivers a letter from {year} to {a}: it's from {b} and it just says 'Don't forget {food}!'",
        "{a} and {b} get locked in a bookshop overnight in {city} and organise a midnight {hobby} tournament with {pet} as referee.",
        "A robot mistakes {a} and {b} for celebrities and refuses to stop taking their pictures all day long.",
        "{a} and {b} join a cooking contest in {city}, and their experimental {food} recipe is declared 'dangerously delicious'.",
        "A lost parrot in {city} repeats {a}'s favourite joke to {b} - and now nobody can stop laughing about it.",
        "At the supermarket, {a} and {b} race for the last pack of {food} and end up forming an unofficial fan club.",
    ],
}

# Tone-specific templates (keyed by FLAMES letter) ----------------------------
TONED: Dict[str, Dict[str, List[str]]] = {
    "marriage": {
        "F": [
            "In this story {a} and {b} never marry each other - they're 'friends for life' and show up at each other's weddings as the loudest guests in {city}.",
            "A fortune-teller in {city} says {a} and {b} will be best friends forever; their only 'wedding' is a joint friendship party in {year}.",
            "In {year}, someone mistakes {a} and {b} for newlyweds at a {city} cafe. They laugh so hard that the café gives them free {food}.",
        ],
        "L": [
            "A fictional proposal on a {city} rooftop in {year}: {a} asks, {b} says yes, and {pet} somehow ends up wearing the ring.",
            "In {year}, {a} and {b} announce an engagement with fireworks, a very bad rhyme and a cake shaped like {food}.",
            "A dreamy {city} sunset, a hidden ring in a bowl of {food} - the fictional proposal of {year} goes down in legend.",
        ],
        "A": [
            "{a} and {b} take things slowly; in the story they exchange thoughtful letters for years, then marry quietly in {city} in {year}.",
            "A tender, low-key ceremony in {city}: {a} and {b} cook {food} for every guest and call it the happiest day of all.",
            "Affection grows into a lifetime pact: in {year} {a} and {b} adopt {pet} and celebrate with the smallest wedding with the biggest smiles.",
        ],
        "M": [
            "The stars align: in {year}, {a} and {b} walk down the aisle in {city} while {pet} acts as the world's most confused ring-bearer.",
            "A grand fictional wedding in {year}! {a} cries first, {b} cries second, and the DJ plays the one song they both secretly love.",
            "{origins} - yet destiny brings them together for a joyful wedding week in {city} with {food} for 300 guests.",
        ],
        "E": [
            "{a} and {b} swear they will never marry, which is exactly why a fortune-teller in {city} bets a year of {food} that they will.",
            "The rivals sign a 'peace treaty' in {year}. It is not a wedding, but guests keep throwing rice anyway.",
            "In this twisted tale, {a} and {b} only 'marry' in a school play in {year} and still argue over the script.",
        ],
        "S": [
            "As {rel}, {a} and {b} don't marry each other - but in {year} they give hilarious joint speeches at each other's weddings in {city}.",
            "The fictional {rel} plan each other's weddings so dramatically that a TV show in {city} offers to film it.",
            "In {year} {a} and {b} become the most chaotic wedding planners in the family, with {food} as the official snack of all events.",
        ],
    },
    "friendship": {
        "F": [
            "{a} and {b} start a 'secret handshake' that expands to 14 moves. By {year} they cannot remember the first six.",
            "A late-night call: {a} needs a ride, {b} arrives with {food} and a spare jacket. Classic best-friend energy.",
            "They create a group chat called 'The Legends' with only two members - and it still has 4,000 unread messages.",
        ],
        "L": [
            "{a} and {b} bond over {hobby} on the first date, then keep returning to the same table at the same cafe in {city}.",
            "A friendship-turned-romance moment: {a} waits in the rain with an umbrella and {food} for {b} - classic movie scene.",
            "They exchange playlists, then inside jokes, then matching bracelets. {pet} approves of everything.",
        ],
        "A": [
            "{a} remembers every tiny thing {b} loves and quietly leaves {food} on the desk before a big exam day.",
            "A small gesture, a big heart: {b} knits a lopsided scarf for {a}, who wears it proudly in {city}.",
            "They're the kind of pair who send each other a 'reached home safe?' message every single night.",
        ],
        "M": [
            "{a} and {b} become inseparable partners - sharing a calendar, a favourite bench, and a lifelong 'agree to disagree' rule about {food}.",
            "They learn each other's coffee order, favourite songs and silly fears - the foundation for a very stable fictional future.",
            "{pet} brings them together again and again, forcing {a} and {b} to team up for adventures in {city}.",
        ],
        "E": [
            "In a surprising twist, {a} and {b} team up against a common enemy: a stubborn vending machine that keeps eating coins.",
            "A 'rivalry' to find the best {food} in {city} ends with {a} and {b} secretly sharing the winning recipe.",
            "They compete in every game, but when {a} is down, {b} is the first to show up. Frenemies for life.",
        ],
        "S": [
            "As {rel}, {a} and {b} share a lifetime of inside jokes, borrowed clothes and exaggerated childhood stories.",
            "{a} and {b} have a fictional 'sibling code': never reveal each other's secrets - unless it's for a good laugh.",
            "At every holiday {a} and {b} perform the same silly tradition with {food}, even at age {future_age_a} and {future_age_b}.",
        ],
    },
    "argument": {
        "F": [
            "{a} and {b} spend three hours arguing whether {food} counts as a proper meal. Nobody wins, everybody eats.",
            "A fierce debate: is a hot dog a sandwich? {a} gets a PowerPoint ready; {b} brings a whiteboard. Friendship intact.",
            "They argue over the thermostat for a whole winter and finally settle it by buying a second blanket.",
        ],
        "L": [
            "{a} insists on a left-turn shortcut, {b} insists on the GPS. They arrive in {city} two hours late, laughing too hard to stay mad.",
            "An epic fight about who loves {food} more ends with a heartfelt apology and a double-size order.",
            "A dramatic quarrel over a movie ending: both storm out, both return with the same snack and the same sorry.",
        ],
        "A": [
            "{a} and {b} bicker softly over whose turn it is to cook, then end up cooking together anyway.",
            "A tiny argument over a lost sock turns into a fond ten-minute search party with {pet}.",
            "They argue about who cares more - and the debate ends in two matching thank-you notes.",
        ],
        "M": [
            "{a} vs {b}: The Great Dishwasher Debate of {year}. A neutral referee in the shape of {pet} watches in confusion.",
            "A grand dispute about where to hang a painting results in 14 new nail holes and a very modern-art wall.",
            "They argue about which of them snores louder. The recording proves it's {pet}.",
        ],
        "E": [
            "{a} and {b} duel with spoons over the last of {food}, and a neutral jury in {city} declares it a draw.",
            "A legendary shouting match about a parking space ends only when both realise they are both blocking the wrong car.",
            "The rivalry escalates to a 'who can stay quiet longest' contest. {pet} wins by default.",
        ],
        "S": [
            "As {rel}, {a} and {b} fight over the TV remote, then team up to defend it from a common enemy: their parents.",
            "A classic: 'He started it!' / 'No, YOU started it!' - repeated at ages {future_age_a} and {future_age_b} just for old times' sake.",
            "The {rel} argue about who was the favourite child, only to discover {pet} is actually the favourite.",
        ],
    },
    "story": {
        "F": [
            "Years later, {a} and {b} sit on a porch in {city} with {pet} and {food}, laughing about the old days. Some friendships don't need a label - they just last.",
            "The story ends where it began: two friends, one inside joke and an unbreakable bond. The world changes, but their group chat stays the same.",
            "By {year}, {a} and {b} have a tradition: every year they meet in {city}, share {food} and swap stories. Friends for life, forever and a day.",
        ],
        "L": [
            "{a} and {b} travel the world, collecting postcards and stories. In {city}, under a sky full of lanterns, they decide that this fiction should become their favourite chapter.",
            "From awkward first messages to inside jokes and shared dreams, {a} and {b} create a love story that makes even {pet} sigh with happiness.",
            "Years pass, {food} is eaten, adventures are survived, and {a} and {b} still choose each other every single day. The end... or just the start.",
        ],
        "A": [
            "In the quiet moments - a shared umbrella, a warm meal, a kind word - {a} and {b} build a gentle life in {city}. The most beautiful stories are often the softest.",
            "The credits roll over a cosy kitchen where {a} and {b} laugh, cook {food} and look after {pet}. Gentle, warm, perfect.",
            "{a} and {b} grow old in the best way: with kindness, sunlight and a drawer full of handwritten notes.",
        ],
        "M": [
            "{a} and {b} celebrate a golden anniversary in {city}, surrounded by cousins, friends, {pet} and enough {food} to feed a small town. Cue the happy-ending music.",
            "After a lifetime of adventures, laughter and a few legendary arguments, {a} and {b} look at each other and agree: they'd do it all again.",
            "The final scene: a rooftop in {city}, a soft breeze, and {a} and {b} planning their next adventure together. Happily ever after, with snacks.",
        ],
        "E": [
            "{a} and {b} spend decades as rivals, until a ridiculous misunderstanding forces them to team up. By {year}, nobody remembers who started it - they only remember who won the last round of {food}.",
            "The rivalry softens: a nod in {city}, a shared umbrella, a grudging 'well played'. The enemies of the story become its most legendary duo.",
            "In the final scene, {a} and {b} meet at a reunion, glare at each other, then burst out laughing. Some enemies are just friends in disguise.",
        ],
        "S": [
            "{a} and {b} remain {rel} through every storm and celebration. In {year}, they travel to {city} together and promise to never stop telling the same embarrassing stories.",
            "The credits roll with a family photo: {a}, {b}, {pet} and a table full of {food}. Blood or not, this bond is unbreakable.",
            "Decades later, the {rel} look back and agree: the best adventure was always growing up side by side.",
        ],
    },
}


@dataclass(frozen=True)
class Scenario:
    key: str
    title: str
    text: str


class ScenarioGenerator:
    """Builds ten randomized, fictional scenarios for a pair of people."""

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self._rng = rng or random.Random()
        self._last_choice: Dict[str, str] = {}

    # ------------------------------------------------------------------
    def generate(self, p1: Person, p2: Person, result: FlamesResult) -> List[Scenario]:
        ctx = self._build_context(p1, p2, result)
        scenarios: List[Scenario] = []
        for key, title in CATEGORIES:
            pool = TONED[key][result.letter] if key in TONED else GENERIC[key]
            template = self._pick(key, pool)
            scenarios.append(Scenario(key, title, template.format(**ctx)))
        return scenarios

    # ------------------------------------------------------------------
    def _pick(self, key: str, pool: List[str]) -> str:
        """Pick a template, avoiding the one used last time for this category."""
        choices = [t for t in pool if t != self._last_choice.get(key)] or pool
        choice = self._rng.choice(choices)
        self._last_choice[key] = choice
        return choice

    def _build_context(self, p1: Person, p2: Person, result: FlamesResult) -> Dict[str, object]:
        r = self._rng
        job_a, job_b = r.sample(JOBS, 2)
        if p1.country == p2.country:
            origins = f"{p1.first_name} and {p2.first_name} are both from {p1.country}"
        else:
            origins = (
                f"{p1.first_name} comes from {p1.country} and "
                f"{p2.first_name} from {p2.country}"
            )
        return {
            "a": p1.first_name,
            "b": p2.first_name,
            "ca": p1.country,
            "cb": p2.country,
            "origins": origins,
            "future_age_a": p1.age + r.randint(5, 20),
            "future_age_b": p2.age + r.randint(5, 20),
            "year": datetime.now().year + r.randint(2, 15),
            "city": r.choice(CITIES),
            "food": r.choice(FOODS),
            "pet": r.choice(PETS),
            "job_a": job_a,
            "job_b": job_b,
            "venture": r.choice(VENTURES),
            "gadget": r.choice(GADGETS),
            "hobby": r.choice(HOBBIES),
            "rel": result.relationship.lower(),
            "relationship": result.relationship,
        }


# --------------------------------------------------------------------------
# Report formatting (used for Copy / Save)
# --------------------------------------------------------------------------
def format_report(
    p1: Person, p2: Person, result: FlamesResult, scenarios: List[Scenario]
) -> str:
    line = "=" * 64
    thin = "-" * 64
    lines = [
        line,
        "MAX FLAMES - RESULTS",
        line,
        f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        "PEOPLE",
        f"  Person 1: {p1.name} | {p1.gender} | Age {p1.age} | {p1.country}",
        f"  Person 2: {p2.name} | {p2.gender} | Age {p2.age} | {p2.country}",
        "",
        "FLAMES RESULT",
        f"  Result: {result.relationship} ({result.letter})",
        f"  {result.tagline}",
        f"  Common letters cancelled: {result.common_letters}",
        f"  Letters remaining: {result.remaining_count}"
        + (
            ""
            if result.remaining_count == result.counting_number
            else f" (counting number used: {result.counting_number})"
        ),
        f"  Elimination: {result.elimination_text()}",
        "",
        thin,
        "FICTIONAL FUTURE SCENARIOS",
        DISCLAIMER,
        thin,
        "",
    ]
    for i, sc in enumerate(scenarios, start=1):
        lines.append(f"{i:02d}. {sc.title}")
        lines.append(f"    {sc.text}")
        lines.append("")
    lines.append(thin)
    lines.append(DISCLAIMER)
    lines.append(line)
    return "\n".join(lines)
