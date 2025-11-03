# vampirism.py
import time, random

def _effective_vamp_prob(v):
    """
    Normalize without persisting:
    - ints like 10 -> 0.10
    - floats in [0,1] -> as-is
    - floats > 1: treat as (int part)% + (fractional part as prob)
      e.g., 2.08 -> 0.02 + 0.08 = 0.10
    """
    try:
        v = float(v)
    except (TypeError, ValueError):
        return 0.0
    if v <= 0:
        return 0.0
    if v <= 1.0:
        return v
    i = int(v)
    frac = v - i
    p = (i / 100.0) + frac
    return 1.0 if p > 1.0 else p

def try_vampirism_heal(source, amount_weights=(1,), weight_probs=(1.0,), icd_default=0.15, allow_multiple=False):
    """
    Accumulator-based vampirism proc with internal cooldown.
    Returns total HP healed this call (int). Side-effect: updates source.health.
    """
    p = _effective_vamp_prob(getattr(source, "vampirism", 0))
    if p <= 0.0 or source.health >= source.max_hp:
        return 0

    pool = float(getattr(source, "_vamp_pool", 0.0))
    last = float(getattr(source, "_vamp_last_heal", 0.0))
    icd  = float(getattr(source, "_vamp_icd", icd_default))
    now  = time.time()

    # accumulate per hit
    pool += p

    # respect ICD; still keep accumulation
    if icd > 0.0 and (now - last) < icd:
        source._vamp_pool = pool
        return 0

    # normalize heal distribution
    total = sum(weight_probs) or 1.0
    norm_probs = tuple(w/total for w in weight_probs)

    def draw_amount():
        r, acc = random.random(), 0.0
        for amt, prob in zip(amount_weights, norm_probs):
            acc += prob
            if r <= acc:
                return int(amt)
        return int(amount_weights[-1])

    healed_total = 0
    proc_count = 0
    while pool >= 1.0 and source.health < source.max_hp:
        heal_amt = draw_amount()
        new_hp = min(source.health + heal_amt, source.max_hp)
        healed = new_hp - source.health
        source.health = new_hp
        healed_total += healed
        pool -= 1.0
        proc_count += 1
        if not allow_multiple:
            break

    if proc_count > 0:
        last = now

    source._vamp_pool = pool
    source._vamp_last_heal = last
    source._vamp_icd = icd
    return healed_total
