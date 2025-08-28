from icalendar import Calendar, Event, Alarm
from datetime import datetime, timedelta
import uuid
import os

def create_ics(summary: str, start_dt: datetime, duration_minutes: int = 60, location: str = "N/A", filename: str = None):
    """
    创建单个 ICS 日历事件（带提醒）
    """
    cal = Calendar()
    cal.add("prodid", "-//Maintenance Manager//gmail.com//")
    cal.add("version", "2.0")

    event = Event()
    event.add("summary", summary)
    event.add("dtstart", start_dt)
    event.add("dtend", start_dt + timedelta(minutes=duration_minutes))
    event.add("description", summary)
    event.add("location", location)
    event.add("uid", str(uuid.uuid4()))
    event.add("dtstamp", datetime.now())

    # === 新增提醒 (提前 30 分钟) ===
    alarm = Alarm()
    alarm.add("action", "DISPLAY")
    alarm.add("description", "Reminder")
    alarm.add("trigger", timedelta(minutes=-30))
    event.add_component(alarm)

    cal.add_component(event)

    if not filename:
        safe_summary = "".join(c if c.isalnum() else "_" for c in summary)
        filename = f"{safe_summary}_{start_dt.strftime('%Y%m%d_%H%M')}.ics"
    filepath = os.path.join("uploads", filename)

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(cal.to_ical())

    return filepath





