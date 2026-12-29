"""Never Ghosted agent v0.1 — quote follow-up logic, no API keys needed.
Run: python3 agent.py
Simulates enquiries, drafts follow-ups, owner approves before send.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

@dataclass
class Quote:
    customer: str
    job: str
    value_eur: int
    sent: date
    replied: bool = False
    followups_sent: list = field(default_factory=list)

    def due_followup(self, today: date):
        days = (today - self.sent).days
        for day in (10, 5, 2):
            if days >= day and day not in self.followups_sent and not self.replied:
                return day
        return None

TEMPLATES = {
    2: "Hi {name}, just checking you got the quote for {job} (€{value}). Happy to adjust scope if budget needs it.",
    5: "Hi {name}, quick note on {job}: we have a slot opening next week if you want to lock it in.",
    10: "Hi {name}, should I close the file on {job}, or is it still on your list?",
}

def draft(quote: Quote, day: int) -> str:
    return TEMPLATES[day].format(name=quote.customer, job=quote.job, value=f"{quote.value_eur:,}")

def morning_brief(quotes, today):
    lines = [f"Morning brief — {today}"]
    for q in quotes:
        day = q.due_followup(today)
        if day:
            lines.append(f"• {q.customer} ({q.job}, €{q.value_eur:,}) — day {day} follow-up drafted, needs your approval")
            lines.append(f"  \"{draft(q, day)}\"")
    if len(lines) == 1:
        lines.append("Nothing needs you today. Go build.")
    return "\n".join(lines)

if __name__ == "__main__":
    today = date.today()
    quotes = [
        Quote("Mikael", "bathroom renovation", 8400, today - timedelta(days=3)),
        Quote("Sofia", "kitchen cabinets", 5200, today - timedelta(days=6)),
        Quote("Jussi", "terrace build", 12000, today - timedelta(days=11)),
        Quote("Anna", "painting", 1800, today - timedelta(days=1), replied=True),
    ]
    print(morning_brief(quotes, today))
    leak = sum(q.value_eur for q in quotes if not q.replied)
    print(f"\nOpen quote value at risk: €{leak:,}")
