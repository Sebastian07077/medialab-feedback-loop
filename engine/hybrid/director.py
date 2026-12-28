"""Hybrid shot director: decides how each shot is made and why.

A  local            our engine as it is: talk, reactions, places, displays, simple movement
B  enhanced local   our engine with effects, drawn poses and the clean cel look
C  premium          a video model redraws our guide video

A shot is a dict: id, a, b (seconds), text, and grades
  contact 0-3   bodies that touch or hit each other
  speed   0-3   how fast and complex the body movement is
  change  0-3   transformation, destruction or a body that changes shape
  power   0-3   supernatural effects (our engine is good at these, so they never justify C alone)
  weight  0-5   what the audience loses if this shot is weak
  words         True when a character speaks on screen. Video models break mouth timing, so these stay local
"""
NEED = 2      # body movement our engine cannot draw well enough yet
WEIGHT = 4    # only moments the episode is remembered for


def classify(shot):
    need = max(shot.get("contact", 0), shot.get("speed", 0), shot.get("change", 0))
    weight, power = shot.get("weight", 0), shot.get("power", 0)
    if shot.get("words"):
        kind = "B" if power or need else "A"
        return kind, "speaks on screen, so mouth and voice stay in our engine"
    if need >= NEED and weight >= WEIGHT:
        return "C", f"movement grade {need} of 3 is beyond our engine and the moment matters ({weight} of 5)"
    if need >= NEED:
        return "B", f"hard movement but only {weight} of 5 for the story: stage it with framing, poses and effects"
    if power or need:
        return "B", "effects or controlled movement our engine can draw"
    return "A", "simple shot, no reason to pay"


def value(shot):
    """Priority among premium shots: story weight first, then how far our engine falls short, less for very short shots."""
    need = max(shot.get("contact", 0), shot.get("speed", 0), shot.get("change", 0))
    return shot.get("weight", 0) * (1 + need) * min(1.0, (shot["b"] - shot["a"]) / 1.0)
