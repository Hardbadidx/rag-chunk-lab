"""Template pool A: used to build the DEV set that the configurations were compared on.

Three invented domains: product sheets, staff handbooks and IT runbooks. All
names, numbers and companies are made up.
"""
from builder import DocBuilder, Fact


def pick(rng, xs):
    return xs[rng.randrange(len(xs))]


def ref(rng, name, pronouns, p_name=0.45):
    """How a sentence refers to the entity: by name, or by a pronoun-like phrase."""
    return (name, True) if rng.random() < p_name else (pick(rng, pronouns), False)


def fact(rng, sentences, questions, value, name, pronouns, p_name=0.45):
    who, named = ref(rng, name, pronouns, p_name)
    return Fact(pick(rng, sentences).replace("{E}", who), value, pick(rng, questions), named)


def fill(b, rng, pool, k_max=2):
    for line in rng.sample(pool, rng.randrange(k_max + 1)):
        b.sentence(line)


# ---------------------------------------------------------------- product sheets
BRANDS = ["Orbit", "Kestrel", "Lumo", "Brisa", "Tandem", "Novaline", "Halcyon", "Pebble"]
KINDS = {
    "air purifier": [
        ("Filters", ["Replace the main filter every {V} of daily use.", "{E} needs a new filter every {V}."],
         ["How often should the filter in the {N} be replaced?", "How often do I need to change the {N} filter?",
          "What is the filter replacement interval for the {N}?"], lambda r: f"{r.choice([3, 6, 9, 12])} months"),
        ("Performance", ["{E} cleans rooms of up to {V}.", "{E} is rated for spaces up to {V}."],
         ["What room size can the {N} handle?", "How big a room is the {N} suitable for?",
          "What is the maximum coverage area of the {N}?"], lambda r: f"{r.choice([20, 25, 30, 40, 55])} square metres"),
    ],
    "robot vacuum": [
        ("Battery", ["{E} runs for {V} on a full battery.", "On one charge, {e} cleans for {V}."],
         ["How long does the {N} battery last?", "What is the run time of the {N}?",
          "How many minutes can the {N} clean before it needs charging?"], lambda r: f"{r.choice([60, 75, 90, 120, 150])} minutes"),
        ("Battery", ["A full recharge takes {V}.", "{E} recharges fully in {V}."],
         ["How long does the {N} take to charge?", "What is the charging time for the {N}?",
          "How long until the {N} is back at full power?"], lambda r: f"{r.choice([2, 3, 4, 5])} hours"),
    ],
    "dehumidifier": [
        ("Performance", ["{E} removes up to {V} of moisture per day.", "{E} can extract {V} of water a day."],
         ["How much water can the {N} remove each day?", "What is the daily extraction rate of the {N}?",
          "How much moisture does the {N} pull out of the air per day?"], lambda r: f"{r.choice([10, 12, 16, 20, 25])} litres"),
        ("Water tank", ["The tank holds {V} and switches the unit off when full.", "{E} has a {V} water tank."],
         ["How big is the water tank on the {N}?", "What is the tank capacity of the {N}?",
          "How much water fits in the {N} before I must empty it?"], lambda r: f"{r.choice([2, 3, 4.5, 6])} litres"),
    ],
    "cordless kettle": [
        ("Capacity", ["{E} holds {V} of water.", "The jug has a capacity of {V}."],
         ["How much water does the {N} hold?", "What is the capacity of the {N}?",
          "How many litres fit in the {N}?"], lambda r: f"{r.choice([1.0, 1.2, 1.5, 1.7])} litres"),
        ("Performance", ["{E} boils a full jug in about {V}.", "Boiling a full load takes around {V}."],
         ["How quickly does the {N} boil?", "How long does the {N} take to boil a full jug?",
          "What is the boil time of the {N}?"], lambda r: f"{r.choice([3, 4, 5])} minutes"),
    ],
}
PRODUCT_COMMON = [
    ("Specifications", ["{E} weighs {V}.", "{E} has a weight of {V}.", "Without accessories, {e} weighs {V}."],
     ["How much does the {N} weigh?", "How heavy is the {N}?", "What is the weight of the {N}?"],
     lambda r: f"{r.randint(12, 89) / 10:.1f} kg"),
    ("Specifications", ["{E} draws {V} at full power.", "Power consumption is {V} on the highest setting."],
     ["How much power does the {N} use?", "What is the wattage of the {N}?", "How many watts does the {N} consume?"],
     lambda r: f"{r.choice([18, 25, 40, 65, 300, 1200, 2200])} W"),
    ("Specifications", ["{E} produces {V} on its quietest setting.", "The noise level is {V} in night mode."],
     ["How loud is the {N} on its lowest setting?", "What is the noise level of the {N}?",
      "How quiet is the {N} at night?"], lambda r: f"{r.choice([24, 28, 32, 36, 41])} dB"),
    ("Warranty", ["{E} is covered by a {V} warranty on parts and labour.", "The {V} warranty starts on the date of purchase."],
     ["What warranty does the {N} come with?", "How long is the {N} guaranteed for?",
      "How many years of warranty cover does the {N} have?"], lambda r: f"{r.choice([1, 2, 3, 5])}-year"),
]
PRODUCT_FILL = ["Keep the original packaging for at least the first month.", "Always unplug the unit before cleaning it.",
                "Use only accessories approved by the manufacturer.", "Do not place the unit near open flames or heaters.",
                "See the quick-start card in the box for the first-time setup.", "Register your product online to receive updates."]
PRON_P = ["It", "The unit", "This model"]
PRODUCT_FILL += ["The control panel locks after thirty seconds without input.", "A soft chime confirms each button press.",
                 "The display dims automatically in a dark room.", "Settings are kept in memory after a power cut.",
                 "Wipe the outer casing with a dry cloth once a week.", "Spare parts can be ordered from authorised dealers.",
                 "Leave at least thirty centimetres of space around the unit.", "The indicator light turns amber when service is due.",
                 "Firmware updates are installed through the companion app.", "Stand the unit on a flat, stable surface."]
PRODUCT_INTRO = ["It was designed with feedback from more than two hundred early testers.",
                 "The housing is made from recycled plastic and brushed aluminium.",
                 "A companion app lets you set schedules and check the status from your phone.",
                 "The design focuses on simple controls and easy cleaning.",
                 "Three preset modes cover everyday use, quiet nights and a short boost.",
                 "This sheet lists the main specifications, care steps and warranty terms."]
EXTRA_SECTIONS = {
    "Cleaning and care": ["Switch off and unplug the unit before any cleaning.", "Never use solvents or abrasive pads on the casing.",
                          "Dry every part fully before you put it back together.", "Check the vents for dust every few weeks.",
                          "Store the unit in a cool, dry place when it is not in use."],
    "Troubleshooting": ["If the unit does not start, check that the plug is pushed in fully.",
                        "A flashing red light means the unit has detected a fault.",
                        "Unusual noise usually means a part is loose or blocked.",
                        "Restart the unit by holding the power button for ten seconds.",
                        "Contact support if a problem continues after a restart."],
    "Safety": ["Keep children and pets away from the unit while it is running.", "Do not cover the air inlet or outlet.",
               "Use the unit only with the supplied power adapter.", "Do not use the unit if the cable is damaged."],
}


def products(rng, n):
    docs, used = [], set()
    kinds = list(KINDS)
    while len(docs) < n:
        brand, num = pick(rng, BRANDS), rng.randint(1, 9) * 100
        letter = pick(rng, "XSKMR")
        name = f"{brand} {letter}{num}"
        if name in used:
            continue
        used.add(name)
        kind = kinds[len(docs) % len(kinds)]
        b = DocBuilder(f"prod-{len(docs) + 1:02d}", f"{name} {kind}: product sheet", name, "product sheet")
        b.section("Overview")
        b.sentence(f"The {name} is {'an' if kind[0] in 'aeiou' else 'a'} {kind} for homes and small offices.")
        fill(b, rng, PRODUCT_INTRO, 3)
        b.fact(fact(rng, ["{E} was launched in {V} and is sold in three colours.", "{E} first went on sale in {V}."],
                    [f"When was the {name} launched?", f"What year did the {name} come out?",
                     f"When did the {name} first go on sale?"], str(rng.randint(2018, 2026)), name, PRON_P, 0.3))
        fill(b, rng, PRODUCT_FILL)
        sections = {}
        for head, sents, qs, val in KINDS[kind] + PRODUCT_COMMON:
            sections.setdefault(head, []).append((sents, qs, val))
        for head, items in sections.items():
            b.section(head)
            for sents, qs, val in items:
                sents = [s.replace("{e}", "{E}") if s.startswith("{e}") else s for s in sents]
                f = fact(rng, sents, [q.replace("{N}", name) for q in qs], val(rng), name, PRON_P)
                f.sentence = f.sentence.replace("{e}", "the " + name if rng.random() < 0.45 else "it")
                b.fact(f)
                fill(b, rng, PRODUCT_FILL, 3)
        for head in rng.sample(list(EXTRA_SECTIONS), 2):
            b.section(head)
            for line in rng.sample(EXTRA_SECTIONS[head], rng.randint(3, 4)):
                b.sentence(line)
        docs.append(b.build())
    return docs


# ---------------------------------------------------------------- staff handbooks
COMPANIES = ["Harbourline Logistics", "Quillstone Media", "Verdant Labs", "Tessellate Foods", "Brightwater Clinics",
             "Copperleaf Insurance", "Nimbus Freight", "Silverbirch Schools", "Kairo Analytics", "Pinecrest Hotels",
             "Redfern Engineering", "Saltmarsh Retail", "Amberfield Energy", "Lattice Robotics", "Oakhaven Care",
             "Tidewater Shipping", "Glimmer Games", "Northgate Legal", "Fernhill Bakeries", "Cobalt Telecom"]
HR_FACTS = [
    ("Annual leave", ["{E} receive {V} of paid annual leave per calendar year."],
     ["How many days of annual leave do full-time staff at {C} get?", "What is the yearly holiday allowance at {C}?",
      "How much paid vacation does {C} give each year?"], lambda r: f"{r.randint(14, 25)} days",
     ["Full-time employees at {C}"], ["Full-time employees", "All permanent staff"]),
    ("Annual leave", ["Up to {V} of unused leave can be carried into the next year."],
     ["How much unused leave can {C} employees carry over?", "How many holiday days roll over to next year at {C}?"],
     lambda r: f"{r.choice([3, 5, 8, 10])} days", None, None),
    ("Probation", ["{E} complete a probation period of {V}."],
     ["How long is the probation period at {C}?", "How long is the trial period for new staff at {C}?"],
     lambda r: f"{r.choice([3, 4, 6])} months", ["New hires at {C}"], ["New hires", "New employees"]),
    ("Probation", ["After probation, the notice period is {V} for either side."],
     ["What notice period applies at {C} after probation?", "How much warning must I give before leaving {C}?"],
     lambda r: f"{r.choice([4, 6, 8, 12])} weeks", None, None),
    ("Working from home", ["{E} may work from home up to {V} per week with manager approval."],
     ["How many remote days per week are allowed at {C}?", "How often can {C} staff work from home?",
      "Can I work remotely at {C}, and how many days?"], lambda r: pick(r, ["1 day", "2 days", "3 days"]),
     ["Staff at {C}"], ["Staff", "Office-based employees"]),
    ("Expenses", ["Expense claims must be submitted within {V} of the purchase."],
     ["What is the deadline for expense claims at {C}?", "How soon do I need to file receipts for reimbursement at {C}?"],
     lambda r: f"{r.choice([14, 30, 45, 60])} days", None, None),
    ("Parental leave", ["{E} receive {V} of fully paid parental leave."],
     ["How many weeks of paid parental leave does {C} offer?", "How long is maternity leave at {C}?",
      "What does {C} provide for new parents?"], lambda r: f"{r.choice([12, 16, 18, 20, 26])} weeks",
     ["Primary carers at {C}"], ["Primary carers", "Eligible parents"]),
]
HR_FILL = ["Managers should respond to requests within five working days.",
           "Exceptions need written approval from a director.", "This section applies to all locations unless stated otherwise.",
           "Keep a copy of any approval you receive.", "Unpaid leave may be granted in special circumstances.",
           "Records are kept for the period required by law.", "Public holidays are listed separately on the intranet.",
           "Contractors are covered by their own agreements, not this handbook.",
           "Speak to your line manager first if you have questions about this policy.",
           "The People team reviews this policy every year.", "Requests are handled in the HR portal.",
           "Part-time staff receive a pro-rata share of these entitlements.", "Local law takes priority if it gives you more."]


HR_EXTRA = {
    "Sickness absence": ["Tell your manager before your usual start time if you are unwell.",
                         "A doctor's note is needed for longer absences.", "Return-to-work meetings are short and informal.",
                         "Repeated short absences may lead to a supportive review."],
    "Overtime": ["Overtime must be agreed in advance.", "Time off in lieu is recorded in the HR portal.",
                 "Night work is limited by local regulations.", "Managers review overtime totals every month."],
    "Public holidays": ["The public holiday calendar is published each December.",
                        "Staff who work on a public holiday receive a replacement day.",
                        "Regional offices follow their local calendar."],
}
IT_EXTRA = {
    "Dependencies": ["The service depends on the shared message queue and the main database cluster.",
                     "Outages in the identity provider can cause login errors downstream.",
                     "Third-party calls time out after a short wait and are retried twice.",
                     "Configuration is loaded from the central secrets store at start-up."],
    "Dashboards": ["The main dashboard shows request rate, error rate and latency.",
                   "Latency is shown as the 50th, 95th and 99th percentiles.",
                   "Saturation panels cover memory, disk and open connections.",
                   "Each panel links to the matching log search."],
}


def extra(b, rng, sections):
    for head in rng.sample(list(sections), 2):
        b.section(head)
        for line in rng.sample(sections[head], 3):
            b.sentence(line)


def handbooks(rng, n):
    docs = []
    for i, company in enumerate(COMPANIES[:n]):
        b = DocBuilder(f"hr-{i + 1:02d}", f"{company} employee handbook: leave and working time", company, "staff handbook")
        b.section("About this handbook")
        b.sentence(f"This handbook explains the leave and working-time rules at {company}.")
        fill(b, rng, HR_FILL, 4)
        current = None
        for head, sents, qs, val, named, pron in HR_FACTS:
            if head != current:
                b.section(head)
                current = head
            s = pick(rng, sents)
            mentions = False
            if "{E}" in s:
                if rng.random() < 0.4:
                    s, mentions = s.replace("{E}", pick(rng, named).replace("{C}", company)), True
                else:
                    s = s.replace("{E}", pick(rng, pron))
            b.fact(Fact(s, val(rng), pick(rng, qs).replace("{C}", company), mentions))
            fill(b, rng, HR_FILL, 4)
        extra(b, rng, HR_EXTRA)
        docs.append(b.build())
    return docs


# ---------------------------------------------------------------- IT runbooks
SERVICES = ["ledger-api", "orders-worker", "search-indexer", "billing-gateway", "auth-service", "media-transcoder",
            "notify-hub", "report-builder", "inventory-sync", "geo-lookup", "cart-service", "audit-log",
            "price-engine", "session-store", "image-resizer", "fraud-scorer", "email-relay", "catalog-api",
            "token-vault", "shipping-quotes"]
TEAMS = ["Payments Platform", "Core Data", "Identity", "Checkout", "Media", "Messaging", "Insights", "Supply Chain"]
IT_FACTS = [
    ("Ownership", ["{E} is owned by the {V} team."], ["Which team owns {S}?", "Who is responsible for {S}?"],
     lambda r: pick(r, TEAMS)),
    ("Ownership", ["{E} listens on port {V}."], ["What port does {S} use?", "Which port number is {S} on?"],
     lambda r: str(r.randint(8000, 9999))),
    ("Alerts", ["If an alert is not acknowledged within {V}, it escalates to the secondary on-call engineer."],
     ["After how many minutes does an unacknowledged {S} alert escalate?",
      "How long before {S} pages the backup on-call person?"], lambda r: f"{r.choice([5, 10, 15, 20, 30])} minutes"),
    ("Alerts", ["A warning fires when CPU usage stays above {V} for ten minutes."],
     ["At what CPU level does {S} raise a warning?", "What processor threshold triggers a {S} alert?"],
     lambda r: f"{r.choice([70, 75, 80, 85, 90])}%"),
    ("Backups", ["Database snapshots for {E} are kept for {V}."],
     ["How long are {S} backups retained?", "For how many days are {S} database snapshots kept?"],
     lambda r: f"{r.choice([7, 14, 30, 35, 90])} days"),
    ("Deployments", ["Deployments are allowed between {V} on weekdays."],
     ["When can {S} be deployed?", "What hours are releases of {S} permitted?"],
     lambda r: pick(r, ["09:00 and 17:00", "10:00 and 16:00", "08:00 and 14:00", "11:00 and 18:00"])),
    ("Deployments", ["To restart it safely, drain traffic first and wait {V} before stopping the old instance."],
     ["How long should you wait after draining {S} before stopping it?",
      "What is the drain wait time when restarting {S}?"], lambda r: f"{r.choice([30, 45, 60, 90, 120])} seconds"),
]
IT_FILL = ["Record every manual step in the change log.", "Escalate to the incident commander if customers are affected.",
           "Metrics are kept for thirteen months.", "Use the shared dashboard rather than ad hoc queries.",
           "Read-only access is enough for most checks.", "Keep the rollback plan open while you work.",
           "Confirm the change with the requester when you finish.", "Do not share credentials in chat messages.",
           "Check the status dashboard before you change anything.", "Post a short note in the incident channel when you start.",
           "All times are in UTC.", "Never edit production configuration by hand.", "Ask for a second reviewer on risky changes."]


def runbooks(rng, n):
    docs = []
    for i, svc in enumerate(SERVICES[:n]):
        b = DocBuilder(f"it-{i + 1:02d}", f"Runbook: the {svc} service", svc, "IT runbook")
        b.section("Purpose")
        b.sentence(f"This runbook covers day-to-day operation of {svc}.")
        fill(b, rng, IT_FILL, 4)
        current = None
        for head, sents, qs, val in IT_FACTS:
            if head != current:
                b.section(head)
                current = head
            s, mentions = pick(rng, sents), False
            if "{E}" in s:
                if rng.random() < 0.45:
                    s, mentions = s.replace("{E}", svc if not s.startswith("{E}") else f"The {svc} service"), True
                else:
                    s = s.replace("{E}", "the service" if not s.startswith("{E}") else "The service")
            b.fact(Fact(s, val(rng), pick(rng, qs).replace("{S}", svc), mentions))
            fill(b, rng, IT_FILL, 4)
        extra(b, rng, IT_EXTRA)
        docs.append(b.build())
    return docs


def build(rng):
    return products(rng, 30) + handbooks(rng, 20) + runbooks(rng, 20)
