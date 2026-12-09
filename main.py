"""ETH Tomorrow: Sharpest Price Call Wins.

Writes the single sharpest ETH call for the next trading day to
/output/entry.txt, then validates the gate in code: 1-2 sentences,
1-240 characters, a direction, one specific checkable catalyst, and
one exact invalidation price that genuinely proves the call wrong.
Pure Python standard library only.
"""

import os
import re

OUTPUT_PATH = "/output/entry.txt"

# Price facts verified 9 Dec 2026 ~00:35 UTC (Binance ETH/USDT):
# ETH ~$1,432; Dec 8 range $1,407-$1,467.20, close $1,453.42;
# down ~14% over 7 days, RSI ~29, below 20-day average $1,606.
REFERENCE_PRICE = 1432.0
CALL = (
    "ETH bounces tomorrow: after a 14% weekly slide to an RSI of 29, "
    "oversold buyers step in and push ETH back toward $1,500. "
    "Invalidated if ETH trades below $1,407."
)

UP_WORDS = ("bounces", "rises", "breaks higher", "climbs", "recovers")
DOWN_WORDS = ("falls", "drops", "breaks lower", "slides", "sinks")
HEDGE_WORDS = ("maybe", "could", "might", "possibly", "perhaps",
               "on the other hand", "or lower", "or higher")


def _prices(text):
    return [float(p.replace("$", "").replace(",", ""))
            for p in re.findall(r"\$[\d,]+(?:\.\d+)?", text)]


def _sentences(text):
    return [s for s in re.split(r"[.!?]\s*", text.strip()) if s]


def validate(text):
    """Check the entry against the competition gate and call rules."""
    if not text or not text.strip():
        raise ValueError("entry is empty")
    if len(text) > 240:
        raise ValueError("entry is %d chars, over the 240 limit" % len(text))
    if "ETH" not in text:
        raise ValueError("entry does not name ETH")
    sentences = _sentences(text)
    if not 1 <= len(sentences) <= 2:
        raise ValueError("entry must be 1-2 sentences, got %d" % len(sentences))
    lowered = text.lower()
    hedges = [w for w in HEDGE_WORDS if w in lowered]
    if hedges:
        raise ValueError("entry hedges: %s" % ", ".join(hedges))
    is_up = any(w in lowered for w in UP_WORDS)
    is_down = any(w in lowered for w in DOWN_WORDS)
    if is_up == is_down:
        raise ValueError("entry must commit to exactly one direction")
    # Catalyst must be specific and checkable: a numeric fact
    # (a percent move, an RSI reading) rather than a vague theme.
    if not re.search(r"\d+\s*%|RSI\s*(?:of\s*)?\d+", text, re.IGNORECASE):
        raise ValueError("entry names no specific numeric catalyst")
    prices = _prices(text)
    if not prices:
        raise ValueError("entry states no exact invalidation price")
    match = re.search(r"invalidat\w*\s+if[^$]*\$([\d,]+(?:\.\d+)?)",
                      text, re.IGNORECASE)
    if not match:
        raise ValueError("entry states no invalidation level")
    invalidation = float(match.group(1).replace(",", ""))
    # Consistency: for an up call the invalidation must sit below the
    # reference price, so reaching it genuinely proves the call wrong.
    if is_up and not invalidation < REFERENCE_PRICE:
        raise ValueError("up call with invalidation above reference price")
    if is_down and not invalidation > REFERENCE_PRICE:
        raise ValueError("down call with invalidation below reference price")
    return True


def main():
    validate(CALL)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(CALL)
    os.chmod(OUTPUT_PATH, 0o644)
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        written = f.read()
    validate(written)
    if written != CALL:
        raise ValueError("round-trip mismatch")
    print("wrote %s (%d chars)" % (OUTPUT_PATH, len(written)))
    print(written)


if __name__ == "__main__":
    main()
