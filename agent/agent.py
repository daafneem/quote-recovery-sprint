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

# --- Lead intake v0.2 ---
@dataclass
class Enquiry:
    name: str
    message: str
    channel: str = "WhatsApp"
    language: str = "en"

def qualify(enquiry: Enquiry) -> dict:
    text = enquiry.message.lower()
    urgent = any(w in text for w in ["leak", "burst", "emergency", "urgent", "fuga", "urgente"])
    has_job = any(w in text for w in ["bathroom", "kitchen", "renovation", "paint", "terrace", "baño", "cocina"])
    return {"urgent": urgent, "job_identified": has_job, "needs_photos": True, "needs_location": "in " not in text}

def first_reply(enquiry: Enquiry) -> str:
    q = qualify(enquiry)
    if q["urgent"]:
        return f"Hi {enquiry.name}, that sounds urgent — I'm alerting the owner now. Send a photo and your address, please."
    return (f"Hi {enquiry.name}, thanks for reaching out. Two quick things so we can quote fast: "
            f"where is the job, and can you send 2-3 photos? We reply with next steps today.")

if __name__ == "__main__":
    print("\n--- Lead intake (reply in under 5 minutes) ---")
    for e in [Enquiry("Mikael", "Hi, need a bathroom renovation quote. Can someone come this week?"),
              Enquiry("Lucia", "Emergency, pipe leak in kitchen!", language="en")]:
        print(f"\n{e.channel} from {e.name}: \"{e.message}\"")
        print(f"Agent reply (<5 min): \"{first_reply(e)}\"")
        print(f"Qualified: {qualify(e)}")
