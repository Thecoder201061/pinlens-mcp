"""Compile owner decisions from known reference IDs. Never accept CSS from a client."""

import re
from pydantic import BaseModel, ConfigDict, Field

ROLES = {
    "surface": "Page background",
    "accent": "Action colour",
    "type": "Headline",
    "body": "Body text",
    "gap": "Grid gap",
    "radius": "Button radius",
    "inset": "Button padding",
    "motion": "Reveal duration",
}


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    picks: dict[str, str] = Field(default_factory=dict, max_length=len(ROLES))
    reason: str = Field(default="", max_length=240)


def options(cards):
    result = {role: {} for role in ROLES}
    for card in cards:
        if not card["keep"]:
            continue

        def add(role, key, label, patch, kind):
            result[role][card["id"] + "/" + key] = dict(
                source=card["id"], label=label, patch=patch, kind=kind
            )

        for i, color in enumerate(card["colors"]):
            for role, field in (("surface", "surface"), ("accent", "accent")):
                add(role, str(i), color, {field: color}, "Palette")
        for i, row in enumerate(card["styles"]):
            role = row["role"]
            key = "css" + str(i)
            if role == "heading":
                size = max(32, min(84, row["size"]))
                add(
                    "type",
                    key,
                    f"{row['family']} · {size:g}px",
                    dict(
                        family=row["family"],
                        weight=row["weight"],
                        heading=size,
                        tracking=max(-2, min(4, row["tracking"])),
                        fluid=f"clamp(32px,6vw,{size}px)",
                    ),
                    "CSS-based proposal",
                )
            if role == "body":
                size = max(16, min(21, row["size"]))
                add(
                    "body",
                    key,
                    f"{size:g}px",
                    dict(
                        body=size,
                        leading=round(
                            max(1.4, min(1.8, (row["leading"] or 25) / row["size"])), 2
                        ),
                    ),
                    "CSS-based proposal",
                )
            if role == "panel" and row["gap"] and row["gap"] <= 64:
                add("gap", key, f"{row['gap']:g}px", dict(gap=row["gap"]), "CSS")
            if role == "action":
                if row["background"]:
                    add(
                        "accent",
                        key,
                        row["background"],
                        dict(accent=row["background"]),
                        "Action CSS",
                    )
                for name, prop, lo in [
                    ("radius", "radius", 0),
                    ("inset", "padding", 8),
                ]:
                    value = row[prop]
                    if lo <= value <= 48:
                        add(name, key, f"{value:g}px", {name: value}, "Action CSS")
            if 80 <= row["motion"] <= 1000:
                add(
                    "motion",
                    key,
                    f"{row['motion']:g}ms",
                    dict(
                        motion=row["motion"],
                        easing=(
                            row["easing"] if row["easing"] != "custom" else "ease-out"
                        ),
                    ),
                    "CSS-based proposal",
                )
        # Only exact, bounded units have a direct interpretation on this prototype.
        for i, phrase in enumerate(card.get("study", {}).get("candidates", [])):
            match = re.fullmatch(
                r"(gap|padding|radius|duration|transition) (\d+(?:\.\d+)?)(px|s|ms)",
                phrase,
            )
            if not match:
                continue
            prop, num, unit = match.groups()
            field, low, high = {
                "gap": ("gap", 4, 64),
                "padding": ("inset", 8, 48),
                "radius": ("radius", 0, 48),
                "duration": ("motion", 80, 1000),
                "transition": ("motion", 80, 1000),
            }[prop]
            value = round(float(num) * (1000 if unit == "s" else 1), 3)
            if (field == "motion") == (unit in ("s", "ms")) and low <= value <= high:
                add(field, "cue" + str(i), phrase, {field: value}, "Caption hypothesis")
    return result


def compile_review(s, base, review):
    from pinlens import check_contrast

    choices = options(s["cards"])
    model = {**base, "sources": dict(base["sources"])}
    approved = {}
    for role, key in review.picks.items():
        item = choices.get(role, {}).get(key)
        if not item:
            raise ValueError("Choice unavailable. Refresh and select a kept reference.")
        approved[role] = item
        model.update(item["patch"])
        if role == "surface":
            model["lead"] = item["source"]
        if role in ("type", "body"):
            model["sources"]["heading" if role == "type" else "body"] = item["source"]
    repairs = []
    for surface, text, ratio in [
        ("surface", "ink", "bodyContrast"),
        ("accent", "on", "actionContrast"),
    ]:

        def measure(c):
            return check_contrast(c, model[surface])["ratio"]

        if measure(model[text]) < 4.51:
            model[text] = max(["#000000", "#ffffff"], key=measure)
            label = "Body text" if text == "ink" else "Button text"
            repairs.append(f"{label} changed to {model[text]} for readability")
        model[ratio] = measure(model[text])
    model["decisions"] = approved
    model["repairs"] = repairs
    return model


def compare(s, review):
    from .render import defaults

    base = defaults(s)
    proposed = compile_review(s, base, review)
    fields = [
        "surface",
        "ink",
        "accent",
        "on",
        "family",
        "heading",
        "weight",
        "body",
        "leading",
        "gap",
        "radius",
        "inset",
        "motion",
        "easing",
        "tracking",
        "fluid",
    ]
    return dict(
        rev=s["rev"],
        options=options(s["cards"]),
        proposed=proposed,
        changes={k: [base[k], proposed[k]] for k in fields if base[k] != proposed[k]},
        baseline=base,
        review=review.model_dump(),
    )
