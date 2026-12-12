#!/usr/bin/env python3
"""Build a throwaway Thunderbird profile with invented mail + calendar data and
the Walnut3 theme/userChrome pre-installed, for taking clean screenshots.

All names, addresses and events are fictional (example.com / example.org).

Usage: make_demo_profile.py <profile_dir> [<walnut3.xpi>]
Run it with:  thunderbird -no-remote -profile <profile_dir>
"""
import datetime as dt
import email.utils
import json
import pathlib
import shutil
import sys

PROFILE = pathlib.Path(sys.argv[1]).expanduser().resolve()
XPI = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
REPO = pathlib.Path(__file__).resolve().parent.parent
NOW = dt.datetime.now().astimezone().replace(second=0, microsecond=0)

if PROFILE.exists():
    shutil.rmtree(PROFILE)
(PROFILE / "chrome").mkdir(parents=True)
(PROFILE / "extensions").mkdir()
mail = PROFILE / "Mail" / "Local Folders"
mail.mkdir(parents=True)

# ---------------------------------------------------------------- theme + css
shutil.copy(REPO / "userchrome" / "userChrome.css", PROFILE / "chrome")
shutil.copy(REPO / "userchrome" / "walnut3-wood.png", PROFILE / "chrome")
if XPI:
    shutil.copy(XPI, PROFILE / "extensions" / "walnut3@ludnix.local.xpi")

# ---------------------------------------------------------------- mail
PEOPLE = [
    ("Mara Ellison", "mara.ellison@example.com"),
    ("Thistle & Fern Nursery", "orders@example.org"),
    ("Jonas Albrecht", "jonas@example.com"),
    ("Priya Nair", "priya.nair@example.org"),
    ("Harbor Credit Union", "statements@example.com"),
    ("Coastline Rail", "tickets@example.org"),
    ("Oakline Library", "holds@example.org"),
    ("Dev Weekly", "editor@example.com"),
    ("Sam Okafor", "sam.okafor@example.com"),
    ("Lena Vasquez", "lena@example.org"),
    ("Brightwater Fitness", "hello@example.com"),
    ("Tomas Reyes", "tomas.reyes@example.com"),
]
ME = ("Alex Morgan", "alex@example.com")

# (folder, sender idx, subject, body, hours_ago, unread, starred)
MSGS = [
    ("Inbox", 0, "Saturday hike - are you in?",
     "Hi Alex,\n\nThe forecast looks clear for Saturday. We're meeting at the north trailhead at 8:30.\nBring layers and plenty of water - the ridge section is exposed.\n\nLet me know if you're in so I can confirm the carpool.\n\nMara", 1, True, True),
    ("Inbox", 1, "Your spring order has shipped",
     "Thanks for your order!\n\nYour bare-root saplings (6x serviceberry, 3x witch hazel) shipped today and should arrive within 3-5 business days.\nPlant as soon as the ground is workable.\n\n- Thistle & Fern Nursery", 3, True, False),
    ("Inbox", 2, "Re: Draft of the Q1 roadmap",
     "Looks good overall. Two small comments:\n\n1. The migration milestone feels tight - can we add a buffer week?\n2. Let's move the accessibility review earlier.\n\nHappy to talk it through on Monday.\n\nJonas", 5, True, False),
    ("Inbox", 3, "Lunch Thursday?",
     "Hey! I'll be near your side of town Thursday. Free for lunch around 12:30?\nThere's a new noodle place on Alder Street I've been meaning to try.\n\nPriya", 7, False, False),
    ("Inbox", 4, "Your December statement is ready",
     "Your statement for the period ending December 1 is now available in online banking.\n\nFor your security, we never include account numbers in email.", 9, False, False),
    ("Inbox", 5, "Booking confirmation: Coastline Rail, Dec 19",
     "Your trip is confirmed.\n\nOutbound: Fri Dec 19, 09:14 - 11:02\nSeat: Car 4, 12A\nReference: CR-48213\n\nHave a pleasant journey!", 14, False, True),
    ("Inbox", 6, "Hold ready for pickup: \"The Overstory\"",
     "Good news - your hold is ready at the Main Street branch.\nPlease pick it up within 7 days.\n\nOakline Library", 20, True, False),
    ("Inbox", 7, "Dev Weekly #412: CSS nesting, tiny databases, and more",
     "This week:\n\n* A gentle tour of CSS nesting\n* Why your next database might be a single file\n* Notes on keeping side projects small\n\nRead online or unsubscribe at the bottom of this message.", 26, False, False),
    ("Inbox", 8, "Photos from the lake",
     "Finally sorted the pictures! I put the best ones in the shared album.\nThe sunset one is my favourite - you can see the whole ridge.\n\nSam", 30, False, False),
    ("Inbox", 9, "Book club: next pick",
     "Votes are in! We're reading \"Braiding Sweetgrass\" in January.\nWe'll meet at my place on the 14th - bring a snack to share.\n\nLena", 38, False, False),
    ("Inbox", 10, "Your class schedule for next week",
     "Here's your schedule:\n\nMon 6:30 pm - Strength\nWed 7:00 am - Yoga\nSat 9:00 am - Spin\n\nSee you there!", 44, False, False),
    ("Inbox", 11, "Quick question about the build",
     "Hey Alex - the nightly build failed twice on the packaging step.\nCould you take a look when you get a chance? No rush, just want to make sure it isn't something on my end.\n\nTomas", 52, True, False),
    ("Inbox", 2, "Notes from Tuesday's sync",
     "Summary:\n- Design freeze moves to the 12th\n- Docs review is assigned to Priya\n- We'll revisit the pricing page copy after the holidays\n\nJonas", 70, False, False),
    ("Inbox", 3, "Recipe you asked about",
     "Here's the soup I mentioned: roast the squash first, then blend with stock, a little cream, and nutmeg.\nIt freezes really well.\n\nPriya", 96, False, False),
    ("Projects", 2, "Roadmap v3 (final)", "Attached is the final version. Thanks all for the feedback.\n", 120, False, False),
    ("Projects", 11, "Packaging notes", "Notes on the packaging pipeline and where each artifact ends up.\n", 150, False, False),
    ("Receipts", 1, "Order #20418 receipt", "Receipt for your order. Total: $64.20.\n", 200, False, False),
    ("Receipts", 10, "Membership renewal receipt", "Thanks for renewing your membership.\n", 260, False, False),
    ("Travel", 5, "Itinerary: Coastline Rail, Dec 19", "Your itinerary is attached.\n", 300, False, False),
    ("Travel", 8, "Cabin reservation details", "Check-in is after 3 pm. The key is in the lockbox.\n", 340, False, False),
    ("Sent", None, "Re: Lunch Thursday?",
     "Thursday works - 12:30 at the noodle place sounds great. See you there!\n\nAlex", 6, False, False),
    ("Sent", None, "Re: Draft of the Q1 roadmap",
     "Thanks Jonas - I'll add the buffer week and move accessibility earlier. New draft by Monday.\n\nAlex", 4, False, False),
    ("Drafts", None, "Thank-you note",
     "Thanks so much for the lovely dinner last weekend -", 80, False, False),
]

FOLDERS = ["Inbox", "Drafts", "Sent", "Archives", "Trash", "Projects", "Receipts", "Travel"]
boxes = {f: [] for f in FOLDERS}

for i, (folder, who, subject, body, hours, unread, star) in enumerate(MSGS):
    when = NOW - dt.timedelta(hours=hours)
    name, addr = ME if who is None else PEOPLE[who]
    to_name, to_addr = (PEOPLE[3] if who is None else ME)
    status = 0x0000 if unread else 0x0001
    if star:
        status |= 0x0004
    msg = (
        f"From - {when.strftime('%a %b %d %H:%M:%S %Y')}\n"
        f"X-Mozilla-Status: {status:04x}\n"
        "X-Mozilla-Status2: 00000000\n"
        f"Message-ID: <demo{i:04d}@example.com>\n"
        f"Date: {email.utils.format_datetime(when)}\n"
        f"From: {name} <{addr}>\n"
        f"To: {to_name} <{to_addr}>\n"
        f"Subject: {subject}\n"
        "MIME-Version: 1.0\n"
        "Content-Type: text/plain; charset=UTF-8\n"
        "Content-Transfer-Encoding: 8bit\n\n"
        f"{body}\n\n"
    )
    boxes[folder].append(msg)

for folder in FOLDERS:
    (mail / folder).write_text("".join(boxes[folder]), encoding="utf-8")

# ---------------------------------------------------------------- calendar (.ics)
monday = (NOW - dt.timedelta(days=NOW.weekday())).replace(hour=0, minute=0)


def vevent(uid, summary, day, start_h, start_m, dur_min, loc=""):
    s = monday + dt.timedelta(days=day, hours=start_h, minutes=start_m)
    e = s + dt.timedelta(minutes=dur_min)
    f = lambda d: d.strftime("%Y%m%dT%H%M%S")
    lines = ["BEGIN:VEVENT", f"UID:{uid}@example.com", f"DTSTAMP:{f(NOW)}Z",
             f"DTSTART:{f(s)}", f"DTEND:{f(e)}", f"SUMMARY:{summary}"]
    if loc:
        lines.append(f"LOCATION:{loc}")
    lines.append("END:VEVENT")
    return "\n".join(lines)


work = [
    vevent("w1", "Team standup", 0, 9, 30, 15), vevent("w2", "Team standup", 1, 9, 30, 15),
    vevent("w3", "Team standup", 2, 9, 30, 15), vevent("w4", "Team standup", 3, 9, 30, 15),
    vevent("w5", "Team standup", 4, 9, 30, 15),
    vevent("w6", "Roadmap review", 0, 13, 0, 60, "Room 4"),
    vevent("w7", "Design critique", 1, 14, 0, 90),
    vevent("w8", "1:1 with Jonas", 2, 11, 0, 30),
    vevent("w9", "Release planning", 3, 10, 30, 60),
    vevent("w10", "Demo day", 4, 15, 0, 60, "Main hall"),
]
life = [
    vevent("l1", "Yoga", 2, 7, 0, 60), vevent("l2", "Lunch with Priya", 3, 12, 30, 60, "Alder St"),
    vevent("l3", "Dentist", 1, 8, 0, 60), vevent("l4", "Plant saplings", 5, 10, 0, 120),
    vevent("l5", "Hike - north trailhead", 5, 8, 30, 240), vevent("l6", "Book club", 0, 18, 30, 120),
    vevent("l7", "Spin class", 4, 7, 30, 45),
]
for name, evs in (("work", work), ("life", life)):
    (PROFILE / f"{name}.ics").write_text(
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//walnut3-demo//EN\n" + "\n".join(evs) + "\nEND:VCALENDAR\n")

# ---------------------------------------------------------------- prefs
home = pathlib.Path.home()  # host path; same string inside the snap's real-home view
prefs = {
    # accounts: a single Local Folders account holding the demo mail
    "mail.accountmanager.accounts": "account1",
    "mail.accountmanager.defaultaccount": "account1",
    "mail.accountmanager.localfoldersserver": "server1",
    "mail.account.account1.server": "server1",
    "mail.server.server1.type": "none",
    "mail.server.server1.hostname": "Local Folders",
    "mail.server.server1.userName": "nobody",
    "mail.server.server1.name": "Alex Morgan",
    "mail.server.server1.directory-rel": "[ProfD]Mail/Local Folders",
    "mail.server.server1.storeContractID": "@mozilla.org/msgstore/berkeleystore;1",
    "mail.root.none-rel": "[ProfD]Mail",
    # theme + userChrome
    "extensions.autoDisableScopes": 0,
    "extensions.enabledScopes": 15,
    "xpinstall.signatures.required": False,
    "extensions.activeThemeID": "walnut3@ludnix.local",
    "toolkit.legacyUserProfileCustomizations.stylesheets": True,
    # quiet first-run noise
    "mail.shell.checkDefaultClient": False,
    "mailnews.start_page.enabled": False,
    "mail.rights.version": 1,
    "mail.provider.enabled": False,
    "app.update.auto": False,
    "app.update.enabled": False,
    "datareporting.policy.dataSubmissionEnabled": False,
    "datareporting.policy.dataSubmissionPolicyBypassNotification": True,
    "toolkit.telemetry.enabled": False,
    "mail.chat.enabled": False,
    "mail.spotlight.firstRunDone": True,
    "mail.ab_remote_content.migrated": 1,
    "browser.startup.homepage_override.mstone": "ignore",
    "mailnews.display.prefer_plaintext": True,
}
cals = [("work", "Work", "#c0653b"), ("life", "Personal", "#7fae8a")]
for key, label, color in cals:
    p = f"calendar.registry.demo_{key}"
    prefs.update({
        f"{p}.name": label, f"{p}.type": "ics", f"{p}.color": color,
        f"{p}.uri": (PROFILE / f"{key}.ics").as_uri(),
        f"{p}.readOnly": True, f"{p}.cache.enabled": False,
        f"{p}.suppressAlarms": True,
    })

def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'

(PROFILE / "user.js").write_text("".join(f'user_pref({json.dumps(k)}, {fmt(v)});\n' for k, v in prefs.items()))
print(f"demo profile written to {PROFILE}")
