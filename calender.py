# A rotating cleaning schedule as an .ics calendar file for Google Calendar
# Tasks:
# - 3 people: "Alex", "Palina", "Vanessa"
# - Start date: next Monday from today (Europe/Berlin timezone); if today is Monday, start today
# - Duration: 12 weeks
# - Main weekly task ("Hauptaufgabe: Bad + Boden") is an all-day event on Mondays, indicating responsibility for the whole week
# - Rotating day tasks ("Küchentheke + Müll") are all-day events on Mon, Wed, Sat with rotating assignment each week
#


from datetime import datetime, timedelta, timezone
import pytz 
import uuid
import os

berlin = pytz.timezone("Europe/Berlin")
today_berlin = datetime.now(berlin).date()

# Find next Monday (including today if Monday)
days_ahead = (0 - today_berlin.weekday()) % 7  # Monday=0
start_date = today_berlin + timedelta(days=days_ahead)

people = ["Alex", "Palina", "Vanessa"]
weeks = 12  # generate 12 weeks (~3 months)

def format_date_ics(d: datetime.date) -> str:
    # All-day event date format
    return d.strftime("%Y%m%d")

def make_vevent(date, summary, description):
    uid = str(uuid.uuid4()) + "@putzplan"
    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    vevent = []
    vevent.append("BEGIN:VEVENT")
    vevent.append(f"UID:{uid}")
    vevent.append(f"DTSTAMP:{dtstamp}")
    vevent.append(f"DTSTART;VALUE=DATE:{format_date_ics(date)}")
    vevent.append(f"SUMMARY:{summary}")
    # Fold long DESCRIPTION lines at 75 octets per ICS spec (simple fold here at 70 chars)
    def fold(text):
        lines = []
        line = ""
        for word in text.split():
            if len(line) + 1 + len(word) > 70:
                lines.append(line)
                line = " " + word  # subsequent lines start with a space (folding)
            else:
                if line:
                    line += " " + word
                else:
                    line = word
        if line:
            lines.append(line)
        return "\n".join(lines)
    if description:
        vevent.append("DESCRIPTION:" + fold(description))
    vevent.append("END:VEVENT")
    return "\n".join(vevent)

events = []

# Descriptions
haupt_desc = (
    "Hauptaufgabe für die ganze Woche:\n"
    "- Bad: Dusche, Toilette, Waschbecken\n"
    "- Boden wischen: Küche, Flur, Bad\n"
    "Hinweis: Zuständigkeit wechselt wöchentlich."
)

day_desc = "Zusatzaufgabe an diesem Tag: Küchentheke sauber machen und Müll rausbringen."

# Generate events week by week
for w in range(weeks):
    week_monday = start_date + timedelta(weeks=w)
    # Weekly main task: person rotates weekly
    main_person = people[w % 3]
    events.append(
        make_vevent(
            week_monday,
            f"Hauptaufgabe: Bad + Boden — {main_person} (Woche {w+1})",
            haupt_desc
        )
    )
    # Day tasks on Mon, Wed, Sat with rotation across people within each week
    day_offsets = {"Mo":0, "Mi":2, "Sa":5}
    persons_for_days = {
        "Mo": people[(w + 0) % 3],
        "Mi": people[(w + 1) % 3],
        "Sa": people[(w + 2) % 3],
    }
    for label, offset in day_offsets.items():
        date = week_monday + timedelta(days=offset)
        p = persons_for_days[label]
        events.append(
            make_vevent(
                date,
                f"{label}: Küchentheke + Müll — {p}",
                day_desc
            )
        )

ical = []
ical.append("BEGIN:VCALENDAR")
ical.append("VERSION:2.0")
ical.append("PRODID:-//Putzplan Generator//DE")
ical.append("CALSCALE:GREGORIAN")
ical.append("METHOD:PUBLISH")
ical.append("\n".join(events))
ical.append("END:VCALENDAR")

ics_text = "\n".join(ical)


# Folder, where the script is
current_dir = os.path.dirname(os.path.abspath(__file__))

# Name of the file
path = os.path.join(current_dir, "Putzplan.ics")

with open(path, "w", encoding="utf-8") as f:
    f.write(ics_text)

path
