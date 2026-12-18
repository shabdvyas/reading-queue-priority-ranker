"""Reading Queue Priority Ranker - stdlib only."""
from dataclasses import dataclass

@dataclass
class Article:
    title: str
    words: int
    value: int          # 1-10 expected usefulness
    deadline_days: int = 30
    topic: str = "general"

    def minutes(self, wpm=220):
        return round(self.words / wpm, 1)

    def score(self, wpm=220):
        density = self.value / max(self.minutes(wpm), 1) * 10
        urgency = 10 / max(self.deadline_days, 1)
        return round(density * 0.7 + urgency * 3, 2)

def rank(articles, wpm=220):
    return sorted(articles, key=lambda a: -a.score(wpm))

def weekly_plan(articles, minutes_per_day=30, days=7, wpm=220):
    budget, plan, skipped = minutes_per_day * days, [], []
    for a in rank(articles, wpm):
        if a.minutes(wpm) <= budget:
            plan.append(a); budget -= a.minutes(wpm)
        else:
            skipped.append(a)
    return plan, skipped, round(budget, 1)

def topic_mix(articles):
    mix = {}
    for a in articles:
        mix[a.topic] = mix.get(a.topic, 0) + 1
    return mix

def demo():
    articles = [Article("How AI agents work", 2400, 10, 3, "AI"),
                Article("Python decorators deep dive", 1800, 8, 10, "coding"),
                Article("History of the internet (long)", 12000, 5, 30, "general"),
                Article("SSAT essay tips", 1200, 9, 2, "admissions"),
                Article("Startup pricing basics", 3000, 7, 14, "business"),
                Article("Quick CSS tricks", 700, 6, 7, "coding"),
                Article("Investing for beginners", 4500, 8, 21, "finance")]
    print("Ranked queue:")
    for a in rank(articles):
        print(f"  score {a.score():5.2f}  {a.minutes():5.1f} min  value {a.value}/10  {a.title}")
    plan, skipped, left = weekly_plan(articles, minutes_per_day=25)
    print(f"\nThis week (25 min/day): {len(plan)} articles, {left} min spare")
    for a in plan:
        print(f"  - {a.title} ({a.minutes():.0f} min)")
    print("Deferred:", [a.title for a in skipped])
    print("Topic mix:", topic_mix(articles))


# --- Extra utilities (usable when importing this module) ---

def format_inr(amount):
    """Format a number in Indian style, e.g. 1234567 -> Rs12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = str(int(abs(round(amount))))
    if len(whole) <= 3:
        grouped = whole
    else:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        grouped = ",".join(parts + [tail])
    return f"{sign}Rs{grouped}"

def pct(part, whole, decimals=1):
    """Safe percentage helper that never divides by zero."""
    if not whole:
        return 0.0
    return round(part / whole * 100, decimals)

def clamp(value, low, high):
    """Keep a value inside an inclusive range."""
    return max(low, min(high, value))

def bar(value, maximum, width=24):
    """Small ASCII bar for terminal reports."""
    if maximum <= 0:
        return ""
    filled = int(clamp(value / maximum, 0, 1) * width)
    return "#" * filled + "-" * (width - filled)

def validate_positive(**values):
    """Raise ValueError listing any non-positive numeric inputs."""
    bad = [name for name, v in values.items() if isinstance(v, (int, float)) and v < 0]
    if bad:
        raise ValueError("Negative values not allowed: " + ", ".join(bad))
    return True

if __name__ == "__main__":
    demo()
