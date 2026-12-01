# src/jarvis/meals/groups.py
"""R9 builder D (docs/plans/r9-kitchen.md v9.0.1 section 4.7, row 251; port `FoodGroups`): an
item (a word read on a packet, a receipt's item line, a COCO label such as banana or carrot, or
a product he scanned) to its food group, from the plate table's group list
(`jarvis.meals.models.FOOD_GROUPS`: ICMR-NIN's "My Plate for the Day" groups, D9) and the
groceries key (`jarvis.groceries.items.norm_key`: plurals and its synonyms, curd = yogurt).

How an item is read: its words (letters only, lower case; at most `TOKENS_MAX`, so a long line
costs nothing), then the LONGEST phrase of `KEY` found in them (up to `NGRAM_MAX` words: "gram
flour" beats "flour", "peanut butter" beats "butter"), and among phrases of one length the LAST
(the head word of an English grocery name: "milk bread" is bread, "coconut oil" is oil). Each
phrase is compared through the groceries key, so "Tomatoes" is tomato and "Dahi" is curd.

`KEY` names the five groups and `other`: things that are food (or groceries) but on no plate
group, such as sugar, salt, tea or a sauce. `GroupKey.group_of` answers a group, or None for
"Other" (the port's contract); `known` tells a listed "Other" (no question) from an item nothing
names (the basket asks him). The console's basket (`console-coach-basket.js`) carries the same
table between its GROUPKEY markers and reads it the same way; tests/test_r9_d_coaches.py holds
the two equal. Pure: no I/O, no logging, no state.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from jarvis.groceries.items import norm_key
from jarvis.meals.models import FOOD_GROUPS

OTHER = "other"
GROUP_IDS: tuple[str, ...] = (*FOOD_GROUPS, OTHER)
NGRAM_MAX = 3  # the longest phrase in KEY, in words
TOKENS_MAX = 24  # only an item's first words are read
ITEM_CHARS = 400  # and only its first characters
# the mockups' words for each group (docs/plans/r9-mockups/, the plate card)
LABELS: Mapping[str, str] = MappingProxyType(
    {
        "veg_fruit": "Vegetables and fruit",
        "cereals": "Cereals and millets",
        "pulses_meat": "Pulses, egg, meat, fish",
        "milk_curd": "Milk and curd",
        "fats": "Nuts, seeds, fats, oils",
        "other": "Other",
    }
)


def _words(text: str) -> tuple[str, ...]:
    return tuple(sorted(set(text.split(","))))


# The group table: plain English and common Indian names across the regions (North, South with
# Kerala, East with Odisha and Bengal, West); sorted, one phrase per entry, letters and spaces.
KEY: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "veg_fruit": _words(
            "amaranth,amla,apple,arbi,ash gourd,aubergine,avocado,baby corn,banana,bean,beet,"
            "beetroot,bell pepper,berry,bhindi,bitter gourd,bottle gourd,brinjal,broad bean,"
            "broccoli,cabbage,capsicum,carrot,cauliflower,celery,cherry tomato,chikoo,chili,chilli,"
            "cilantro,cluster bean,colocasia,coriander,coriander leaves,corn,cucumber,"
            "curry leaves,custard apple,drumstick,eggplant,elephant yam,fenugreek leaves,fig,"
            "french bean,fruit,garlic,ginger,gooseberry,gourd,grape,green chili,green chilli,"
            "green pea,guava,ivy gourd,jackfruit,jamun,kale,karela,kiwi,lady finger,"
            "ladyfinger,lauki,leafy greens,lemon,lettuce,lime,litchi,mango,melon,methi,mint,"
            "mosambi,mushroom,muskmelon,okra,onion,orange,palak,papaya,parwal,pea,peach,pear,"
            "pineapple,plantain,plum,pomegranate,potato,pudina,pumpkin,radish,raw banana,raw mango,"
            "ridge gourd,salad,sapota,shallot,small onion,snake gourd,spinach,spring onion,"
            "strawberry,sweet corn,sweet lime,sweet potato,tapioca,tindora,tomato,turnip,"
            "vegetable,watermelon,yam,zucchini"
        ),
        "cereals": _words(
            "all purpose flour,appam,atta,aval,bajra,barley,basmati,basmati rice,boiled rice,"
            "bread,broken wheat,brown rice,bun,cereal,chapati,chuda,chura,corn flakes,corn flour,"
            "cornflakes,dalia,dosa batter,finger millet,flattened rice,flour,foxtail millet,"
            "idiyappam,idli batter,idli rava,jowar,kodo millet,kulcha,little millet,macaroni,maida,"
            "maize,matta rice,millet,muesli,muri,murmura,naan,noodle,oat,paratha,pasta,pav,"
            "pearl millet,poha,puffed rice,puttu podi,quinoa,ragi,ragi flour,rava,raw rice,red rice,"
            "rice,rice flour,roti,rusk,semiya,semolina,sevai,sona masoori,sooji,sorghum,spaghetti,"
            "suji,vermicelli,wheat,wheat flour"
        ),
        "pulses_meat": _words(
            "anchovy,arhar,beef,bengal gram,besan,black eyed pea,black gram,chana,chana dal,"
            "chicken,chickpea,cowpea,crab,dal,dhal,egg,fish,goat,gram,gram flour,green gram,"
            "horse gram,kabuli chana,kala chana,keema,kidney bean,kulthi,lamb,lentil,lobia,"
            "mackerel,masoor,masoor dal,meat,mince,moong,moong dal,moong sprout,mung,mutton,"
            "pomfret,pork,prawn,rajma,red lentil,salmon,sardine,sattu,seer fish,shrimp,soy,"
            "soya,soya bean,soya chunk,soybean,sprout,squid,tofu,toor,toor dal,tuna,tuvar,urad,"
            "urad dal"
        ),
        "milk_curd": _words(
            "butter milk,buttermilk,cheese,chhena,cottage cheese,curd,dahi,full cream milk,khoa,"
            "khoya,lassi,milk,milk powder,paneer,skimmed milk,toned milk,yoghurt,yogurt"
        ),
        "fats": _words(
            "almond,badam,butter,cashew,chia seed,coconut,coconut milk,coconut oil,cooking oil,"
            "copra,cream,desiccated coconut,flax seed,flaxseed,fresh cream,ghee,gingelly oil,"
            "grated coconut,groundnut,groundnut oil,makhana,malai,mayonnaise,melon seed,"
            "mustard oil,nut,oil,olive oil,palm oil,peanut,peanut butter,peanut oil,pistachio,"
            "posto,pumpkin seed,rice bran oil,seed,sesame,sesame oil,sesame seed,sunflower oil,"
            "sunflower seed,til,vanaspati,walnut"
        ),
        "other": _words(
            "agarbatti,asafoetida,baking powder,baking soda,bay leaf,biscuit,black pepper,"
            "brown sugar,bhujia,burger,cake,candle,cardamom,chili powder,chilli powder,chip,"
            "chocolate,cinnamon,cleaner,clove,cocoa,coconut water,coffee,coffee bean,cola,"
            "condensed milk,cookie,cookies,coriander powder,cumin,cumin seed,curry powder,"
            "custard powder,detergent,dishwash,donut,doughnut,elaichi,fennel,fennel seed,"
            "fenugreek,foil,garam masala,green tea,gur,hing,honey,hot dog,ice cream,incense,jaggery,"
            "jam,jeera,juice,kasundi,ketchup,kokum,masala,mineral water,mithai,mixture,mustard,"
            "mustard seed,namkeen,papad,pastry,pepper,pickle,pizza,popcorn,rock salt,salt,"
            "sandwich,sauce,saunf,shampoo,soap,soda,soft drink,spice,squash,sugar,sweet,syrup,"
            "tamarind,tea,tissue,toothpaste,turmeric,vinegar,water,yeast"
        ),
    }
)
_LETTERS = re.compile(r"[^a-z]+")


def tokens(text: str) -> tuple[str, ...]:
    """An item's words: letters only, lower case, at most `TOKENS_MAX` of them."""
    return tuple(_LETTERS.sub(" ", text[:ITEM_CHARS].lower()).split()[:TOKENS_MAX])


def phrase_key(words: Sequence[str]) -> str:
    """The groceries key of a phrase: its last word singular, the synonyms joined."""
    return norm_key(" ".join(words))


def _index() -> Mapping[str, str]:
    found: dict[str, str] = {}
    for group, phrases in KEY.items():
        for phrase in phrases:
            found.setdefault(phrase_key(phrase.split()), group)
    return MappingProxyType(found)


INDEX: Mapping[str, str] = _index()


@dataclass(frozen=True)
class Match:
    """The key phrase an item holds (normalised: the basket's item key) and its group."""

    phrase: str
    group: str  # one of GROUP_IDS


def match(item: str) -> Match | None:
    """The longest key phrase in `item`, the last one among equals; None: nothing names it."""
    if not isinstance(item, str):
        return None
    words = tokens(item)
    for size in range(min(NGRAM_MAX, len(words)), 0, -1):
        for start in range(len(words) - size, -1, -1):
            key = phrase_key(words[start : start + size])
            group = INDEX.get(key)
            if group is not None:
                return Match(key, group)
    return None


class GroupKey:
    """`FoodGroups` over the plate table's groups and the groceries key."""

    def group_of(self, item: str) -> str | None:
        """An item's food group (`FOOD_GROUPS`); None is "Other" (listed or unknown)."""
        found = match(item)
        return None if found is None or found.group == OTHER else found.group

    def known(self, item: str) -> bool:
        """Whether the key names the item at all (an unknown one is asked about)."""
        return match(item) is not None


__all__ = [
    "GROUP_IDS",
    "INDEX",
    "ITEM_CHARS",
    "KEY",
    "LABELS",
    "NGRAM_MAX",
    "OTHER",
    "TOKENS_MAX",
    "GroupKey",
    "Match",
    "match",
    "phrase_key",
    "tokens",
]
