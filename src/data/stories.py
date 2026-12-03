"""Verified news dataset for Thursday 3 December 2026.

Every story was cross-checked against wire or official reporting on the day.
Tiers: CONFIRMED (two or more independent outlets), OFFICIAL (institutional
source), REPORTED (single strong source), CLAIM (one side's assertion).
"""

MASTHEAD = {
    "title": "THE WORLD IN ONE DAY",
    "date": "Thursday 3 December 2026",
    "deck": "Kyiv burns in daylight \u00b7 100+ feared lost at sea \u00b7 the planet's first 2C month",
    "edition": "44 STORIES \u00b7 10 REGIONS \u00b7 13 SOURCES \u00b7 15 FIELDS \u00b7 THU 3 DEC 2026",
}

KPIS = [
    ("24+", "killed in Ukraine strike wave"),
    ("100+", "feared dead off Mauritania"),
    ("+2.05C", "November heat, a world first"),
    ("9 YRS", "Kim Keon Hee total jail term"),
    ("EUR 70BN", "NATO aid track for Ukraine"),
    ("3,200 KM", "Clipper's Earth flyby today"),
]

TIMELINE = [
    ("DAWN", "Kyiv toll rises: 24+ dead"),
    ("MORNING", "Bus station: 6 dead"),
    ("11:00 SEOUL", "Court seals Kim verdict"),
    ("BRUSSELS", "NATO ministers meet"),
    ("EVENING", "Kim train leaves Tianjin"),
    ("20:14 UTC", "Clipper swings past Earth"),
]

LEADS = [
    {
        "n": 1, "kind": "kyiv", "flag": "ua", "tier": "CONFIRMED",
        "place": "KYIV, UKRAINE",
        "headline": "Daylight drones pound Kyiv: 24+ dead, embassy & opera hit",
        "body": "A day-long wave of Russian jet drones and missiles killed at least 24 people "
                "across Ukraine - 10 in Kyiv, 59 wounded - shattering windows at the German "
                "embassy and damaging the National Opera, where bassist Oleksandr Melnyk, 80, died.",
        "why": "Why it matters: the deadliest capital strike in months, timed as NATO met in Brussels.",
        "source": "Reuters - AFP - Interior Ministry",
    },
    {
        "n": 2, "kind": "boat", "flag": "mr", "tier": "OFFICIAL",
        "place": "NOUADHIBOU, MAURITANIA",
        "headline": "Atlantic boat horror: 100+ feared dead, 224 unaccounted",
        "body": "A boat that left Bargny, Senegal on 19 Nov with up to 395 people reached "
                "Nouadhibou with 176 aboard after running out of food and water. The IOM says "
                "100+ are feared dead; a two-year-old died on arrival.",
        "why": "Why it matters: the Atlantic route has already claimed 870+ lives in 2026.",
        "source": "UN / IOM - BBC - Xinhua",
    },
    {
        "n": 3, "kind": "climate", "flag": "eu", "tier": "OFFICIAL",
        "place": "READING / GLOBAL",
        "headline": "November was the first month above 2C in recorded history",
        "body": "Copernicus data put November at +2.05C over pre-industrial levels - smashing "
                "the old monthly record by 0.27C. Fifteen days hit 2C; 28 Nov peaked at +2.3C, "
                "fired by a monster El Nino on top of human warming.",
        "why": "Why it matters: heat models did not expect a 2C month until the 2030s.",
        "source": "Copernicus C3S - CNN - NPR",
    },
]

SECONDARY = [
    {"n": 4, "kind": "court", "flag": "kr", "tier": "CONFIRMED", "place": "SEOUL",
     "headline": "Kim Keon Hee: 5 years upheld, 9 in all",
     "body": "Supreme Court seals the ex-first lady's gifts-for-favours sentence; gold turtle, jewels, $100k painting.",
     "source": "Reuters"},
    {"n": 5, "kind": "train", "flag": "cn", "tier": "CONFIRMED", "place": "BEIJING / TIANJIN",
     "headline": "Kim Jong Un ends first state visit to China",
     "body": "Tea with Xi at Zhongnanhai, a Tianjin city tour, then the armoured train home. No word on nukes.",
     "source": "AP - Reuters - KCNA"},
    {"n": 6, "kind": "nato", "flag": "eu", "tier": "OFFICIAL", "place": "BRUSSELS",
     "headline": "NATO nears EUR 70bn for Ukraine",
     "body": "Foreign ministers meet with Rubio in Brussels; Rutte pledges support 'for as long as it takes'.",
     "source": "NATO - Reuters"},
    {"n": 7, "kind": "clipper", "flag": "us", "tier": "OFFICIAL", "place": "SPACE / EARTH FLYBY",
     "headline": "Europa Clipper swings past Earth tonight, 20:14 UTC",
     "body": "NASA's largest deep-space probe steals a gravity boost 3,200 km up, bound for Jupiter in 2030.",
     "source": "NASA"},
    {"n": 8, "kind": "bus", "flag": "ua", "tier": "CONFIRMED", "place": "KHARKIV",
     "headline": "Bus station missile kills 6",
     "body": "A Banderol-type missile wrecked 13 buses and 23 vehicles at Kharkiv's main station; 13 wounded.",
     "source": "Reuters - AP"},
    {"n": 9, "kind": "apart", "flag": "ua", "tier": "CONFIRMED", "place": "ZAPORIZHZHIA",
     "headline": "Flats strike kills 4; three children among hurt",
     "body": "A three-storey apartment block was destroyed in the south-eastern city; 14 people were injured.",
     "source": "DSNS - Reuters"},
    {"n": 10, "kind": "un", "flag": "un", "tier": "REPORTED", "place": "BEIRUT / NEW YORK",
     "headline": "Israel & US attack UN Lebanon war-crimes report",
     "body": "Israel calls the report biased; Washington slams 'anti-American rhetoric' as the UN rights chief urges action.",
     "source": "UN - agencies"},
    {"n": 11, "kind": "westbank", "flag": "il", "tier": "REPORTED", "place": "WEST BANK",
     "headline": "Israel tears down six settler outposts",
     "body": "An unusual military crackdown after a wave of settler attacks on Palestinians in the occupied territory.",
     "source": "Israeli military"},
    {"n": 12, "kind": "obolon", "flag": "ua", "tier": "REPORTED", "place": "KYIV - OBOLON",
     "headline": "3 found dead at struck shopping centre",
     "body": "Thursday morning brought fresh loss: a roof strike and fire at a mall in Kyiv's Obolonskyi district.",
     "source": "Mayor Klitschko"},
    {"n": 13, "kind": "unesco", "flag": "un", "tier": "REPORTED", "place": "PARIS - UNESCO",
     "headline": "Jerusalem ka'ak wins heritage listing",
     "body": "The sesame bagel is inscribed as Palestinian heritage; Ukrainian Christmas Eve customs also listed.",
     "source": "UNESCO"},
]

DIGEST = [
    (14, "Poland asks NATO to down Russian missiles", "REPORTED"),
    (15, "Rubio warns Ukraine war could spread", "OFFICIAL"),
    (16, "Kushner claims progress in peace talks", "CLAIM"),
    (17, "Kremlin approves record $609bn defence budget", "REPORTED"),
    (18, "Moscow stops reporting space launches to UN", "REPORTED"),
    (19, "US oil reserves lowest since 1982", "REPORTED"),
    (20, "Euro-area jobless rate rises to 6.6%", "OFFICIAL"),
    (21, "EU approves Cyprus for Schengen area", "REPORTED"),
    (22, "Brussels scraps winter gas-storage rules", "REPORTED"),
    (23, "Syria's Ankara embassy reopens after 14 years", "REPORTED"),
    (24, "Lebanon hands ex-Assad aide to France", "REPORTED"),
    (25, "Guterres condemns Myanmar airstrikes, 40 dead", "OFFICIAL"),
    (26, "UN warns of hunger crisis in South Sudan", "OFFICIAL"),
    (27, "UN: Houthis besiege 1m people in Taiz, Yemen", "OFFICIAL"),
    (28, "UN Assembly backs end to Golan occupation", "OFFICIAL"),
    (29, "LNG tanker hit by projectile in Hormuz - UKMTO", "REPORTED"),
    (30, "EU seizes Russian shadow-fleet ship, a first", "REPORTED"),
    (31, "France poverty rate highest since 1996", "OFFICIAL"),
    (32, "UK warns festive markets could be targets", "OFFICIAL"),
    (33, "US air traffic system 'is breaking' - minister", "OFFICIAL"),
    (34, "Shutdown-averting talks under way in US", "REPORTED"),
    (35, "Fort Hood gunman execution may proceed", "REPORTED"),
    (36, "Bad Bunny tops Spotify year-end lists again", "REPORTED"),
    (37, "Espinosa quits race to lead the United Nations", "REPORTED"),
    (38, "Nobel Peace institute head not extended", "REPORTED"),
    (39, "Lithuania sends troops to Kaliningrad border", "REPORTED"),
    (40, "Russian spy plane flies 25 miles from Poland", "REPORTED"),
    (41, "Planet Labs opens Berlin satellite factory", "REPORTED"),
    (42, "Three Indian nationals arrested in London", "REPORTED"),
    (43, "Ukraine Vilkha-M rocket completes trials", "CLAIM"),
    (44, "Still to come: Clipper closest approach 20:14", "OFFICIAL"),
]

MAP_NOTE = "Pin 7 is in space \u2014 Earth flyby tonight"

# lon, lat for terrestrial pins 1-13 (pin 7 is the Clipper flyby: space, unmapped)
PINS = [
    (1, 30.5, 50.4), (2, -17.0, 20.9), (3, -1.0, 51.4), (4, 127.0, 37.5),
    (5, 117.2, 39.1), (6, 4.4, 50.8), (7, -25.0, 12.0), (8, 36.2, 49.9),
    (9, 35.2, 47.8), (10, 35.5, 33.9), (11, 35.2, 31.9), (12, 33.5, 51.5),
    (13, 35.2, 31.8),
]

DATE_CHECK = (
    "DATE CHECK - verified against Thu 3 Dec 2026 wires before press. EXCLUDED: the boat's Saturday arrival "
    "(IOM, 2 Dec - carried only as a follow-up, toll updated 3 Dec) - 28 Nov heat peak (context only) - "
    "US Thanksgiving parade (26 Nov) - Geminids peak (13-14 Dec, still to come)."
)

FOOTER = "Sources on every card. Tiers: CONFIRMED = 2+ outlets - OFFICIAL = institutional source - REPORTED = single strong source - CLAIM = one side's assertion."
