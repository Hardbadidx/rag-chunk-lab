"""Template pool B: the HELD-OUT set. Written after the code and the selection rule were frozen.

New domains (course handbooks, travel insurance plans, town council FAQs),
new wording, and layouts the dev set never had: bullet lists, 'label: value'
lines, Q&A pairs, abbreviations such as 'approx.' and 'e.g.', and longer
paragraphs. All names and numbers are invented.
"""
from builder import DocBuilder, Fact


def pick(rng, xs):
    return xs[rng.randrange(len(xs))]


def fill(b, rng, pool, k_max=3):
    for line in rng.sample(pool, rng.randrange(k_max + 1)):
        b.sentence(line)


# ---------------------------------------------------------------- course handbooks
SUBJECTS = ["Applied Statistics", "Database Systems", "Marketing Analytics", "Organic Chemistry", "Urban Design",
            "Machine Learning", "Corporate Finance", "Cell Biology", "Software Testing", "Public Health",
            "Media Law", "Thermodynamics", "Human Geography", "Business Ethics", "Computer Networks",
            "Sports Science", "Cognitive Psychology", "Supply Chain Management", "Linear Algebra", "Game Design"]
PREFIX = ["STA", "DBS", "MKT", "CHM", "URB", "MLG", "FIN", "BIO", "SWT", "PHL", "LAW", "THD", "GEO", "BET", "NET",
          "SPS", "PSY", "SCM", "MAT", "GMD"]
LECTURERS = ["Dr Aisha Rahman", "Prof. Daniel Okafor", "Dr Mei Lin Tan", "Dr Rajesh Pillai", "Prof. Sofia Brandt",
             "Dr Tomas Novak", "Dr Nur Izzati Hamid", "Prof. Grace Mensah"]
COURSE_FILL = ["Slides are posted on the learning portal after each lecture.", "Bring a laptop to every lab session.",
               "Reading lists are updated at the start of each semester.", "Questions about marks go to the course tutor first.",
               "Academic integrity rules apply to all assessed work, e.g. reports, code and posters.",
               "The schedule may change slightly; check the portal weekly.", "Group work is assessed on both process and result.",
               "Recordings are available for approx. two weeks after each session.", "Feedback is returned within fifteen working days.",
               "Students with a learning plan should contact the disability office early."]


def courses(rng, n):
    docs = []
    for i in range(n):
        code = f"{PREFIX[i]} {rng.randint(1, 4)}{rng.randint(0, 9)}{rng.randint(0, 9)}{rng.randint(1, 9)}"
        subject, lect = SUBJECTS[i], pick(rng, LECTURERS)
        name = f"{code} {subject}"
        b = DocBuilder(f"course-{i + 1:02d}", f"Course handbook: {name}", code, "course handbook")
        b.section("Course summary")
        b.sentence(f"{subject} introduces the core ideas of the field through lectures, labs and a project.")
        b.sentence(f"The course is led by {lect}.")
        fill(b, rng, COURSE_FILL)
        b.section("Key facts")
        credits = str(rng.choice([2, 3, 4, 6]))
        b.raw_fact("\n- Credits: ", credits, "", pick(rng, [f"How many credits is {code} worth?",
                   f"What is the credit value of {code}?", f"How many credit hours do I earn for passing {code}?"]), False)
        pre = pick(rng, ["none", f"{pick(rng, PREFIX)} 1{rng.randint(10, 99)}", "Introductory Mathematics"])
        b.raw_fact("\n- Prerequisite: ", pre, "", pick(rng, [f"What do I need to have passed before taking {code}?",
                   f"Does {code} have a prerequisite?", f"Which course must be completed before {code}?"]), False)
        b.raw_fact("\n- Contact hours per week: ", str(rng.choice([3, 4, 5, 6])), "",
                   pick(rng, [f"How many hours of teaching per week does {code} have?",
                              f"How much class time is there each week in {code}?"]), False)
        b.section("Assessment")
        exam = rng.choice([40, 50, 60, 70])
        b.fact(Fact(pick(rng, ["The final exam is worth {V} of the overall mark, and the rest comes from coursework.",
                               "A closed-book exam at the end of term counts for {V} of the grade."]),
                    f"{exam}%", pick(rng, [f"How much is the final exam worth in {code}?",
                                           f"What percentage of the {subject} grade comes from the exam?",
                                           f"What is the weighting of the {code} exam?"]), False))
        fill(b, rng, COURSE_FILL, 2)
        b.fact(Fact("Late submissions lose {V} per day, up to a maximum of five days.", f"{rng.choice([5, 10, 15])}% of the mark",
                    pick(rng, [f"What is the penalty for handing in {code} coursework late?",
                               f"How many marks do I lose per day if my {subject} assignment is overdue?"]), False))
        b.fact(Fact(pick(rng, ["Project teams have at most {V}.", "Students work in teams of no more than {V}."]),
                    f"{rng.choice([3, 4, 5])} members", pick(rng, [f"How big can a project group be in {code}?",
                    f"What is the maximum team size for the {subject} project?"]), False))
        b.section("Attendance")
        b.fact(Fact(pick(rng, ["You must attend at least {V} of lab sessions to sit the exam.",
                               "Attendance below {V} of labs means you cannot take the final exam."]),
                    f"{rng.choice([70, 75, 80, 85])}%", pick(rng, [f"What is the minimum attendance for {code}?",
                    f"How many labs can I miss in {subject} and still sit the exam?"]), False))
        fill(b, rng, COURSE_FILL, 2)
        b.section("Office hours")
        b.fact(Fact(f"{lect.split()[0]} {lect.split()[-1]} meets students on {{V}} in the department office.",
                    pick(rng, ["Tuesdays 14:00-16:00", "Mondays 10:00-12:00", "Thursdays 15:00-17:00", "Fridays 09:00-11:00"]),
                    pick(rng, [f"When are the office hours for {code}?", f"When can I see the {subject} lecturer?"]), False))
        docs.append(b.build())
    return docs


# ---------------------------------------------------------------- travel insurance
PLANS = ["Wayfarer Silver", "Wayfarer Gold", "Compass Basic", "Compass Plus", "Nomad Lite", "Nomad Max", "Harbour Saver",
         "Harbour Premier", "Skyline Essential", "Skyline Elite", "Atlas Family", "Atlas Solo", "Meridian Student",
         "Meridian Senior", "Trailhead Adventure", "Trailhead Classic", "Lantern Weekend", "Lantern Annual",
         "Bluewave Cruise", "Bluewave Coastal"]
INS_FILL = ["Read the full policy wording before you travel.", "Pre-existing conditions must be declared, e.g. asthma or diabetes.",
            "Keep receipts for every expense you want to claim.", "Cover starts on the date shown on your certificate.",
            "Some activities, e.g. skydiving, need an add-on.", "Call the 24-hour helpline before you pay for treatment if you can.",
            "Amounts are in Malaysian ringgit (RM) unless stated otherwise.", "Claims are assessed within approx. ten working days.",
            "Cover does not apply to trips booked against medical advice.", "Your policy number is on the first page of the certificate."]


def insurance(rng, n):
    docs = []
    for i, plan in enumerate(PLANS[:n]):
        b = DocBuilder(f"ins-{i + 1:02d}", f"{plan} travel insurance: summary of cover", plan, "insurance plan")
        b.section("Who this plan is for")
        b.sentence(f"{plan} is a travel insurance plan for trips that start and end in Malaysia.")
        fill(b, rng, INS_FILL)
        b.section("Benefit limits")
        b.raw_fact("\nMedical expenses abroad .......... ", f"RM {rng.choice([100, 250, 500, 1000]) * 1000:,}", "",
                   pick(rng, [f"What is the medical cover limit on {plan}?",
                              f"How much will {plan} pay for hospital treatment overseas?"]), False)
        b.raw_fact("\nTrip cancellation .......... ", f"RM {rng.choice([3, 5, 10, 15]) * 1000:,}", "",
                   pick(rng, [f"How much does {plan} pay if I have to cancel my trip?",
                              f"What is the cancellation benefit under {plan}?"]), False)
        b.raw_fact("\nBaggage, per item .......... ", f"RM {rng.choice([500, 800, 1000, 1500])}", "",
                   pick(rng, [f"What is the most {plan} pays for one lost bag or item?",
                              f"What is the single-item baggage limit on {plan}?"]), False)
        b.section("Excess")
        b.fact(Fact(pick(rng, ["You pay the first {V} of each claim (the excess).", "An excess of {V} applies to every claim."]),
                    f"RM {rng.choice([0, 100, 150, 250, 300])}", pick(rng, [f"What is the excess on {plan}?",
                    f"How much of each claim do I pay myself with {plan}?"]), False))
        fill(b, rng, INS_FILL, 2)
        b.section("Eligibility")
        b.fact(Fact(pick(rng, ["Travellers must be aged {V} on the start date.", "The plan is open to people aged {V}."]),
                    pick(rng, ["18 to 65", "18 to 70", "16 to 35", "60 to 85", "0 to 75"]),
                    pick(rng, [f"What is the age limit for {plan}?", f"Who is old enough to buy {plan}?",
                               f"Can a 72-year-old buy {plan}?"]), False))
        b.fact(Fact("Each trip can last up to {V}.", f"{rng.choice([30, 45, 60, 90, 180])} days",
                    pick(rng, [f"What is the longest trip {plan} covers?", f"How many days abroad does {plan} allow per trip?"]), False))
        b.section("Making a claim")
        b.fact(Fact(pick(rng, ["Send your claim within {V} of returning home.", "Claims must reach us no later than {V} after the trip ends."]),
                    f"{rng.choice([30, 60, 90])} days", pick(rng, [f"How long do I have to claim on {plan}?",
                    f"What is the claim deadline for {plan}?"]), False))
        fill(b, rng, INS_FILL, 2)
        docs.append(b.build())
    return docs


# ---------------------------------------------------------------- town council FAQs
TOWNS = ["Port Arlen", "Kembang Hill", "Westmere", "Sungai Lima", "Ashby Vale", "Tanjung Rimba", "Elmsworth",
         "Bukit Sena", "Corran Bay", "Lowfield", "Seri Aman", "Hollin Cross", "Batu Indah", "Marlow Green", "Pantai Jaya"]
FAQ_FILL = ["Opening hours may change on public holidays.", "You can also ask at any council service counter.",
            "Most forms can be completed online.", "Payments can be made by card or online banking.",
            "Please have your account number ready when you call.", "Large items need a separate booking."]
FAQ = [
    ("Waste and recycling", "When is household rubbish collected?", "General waste is collected every {V}.",
     lambda r: pick(r, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]),
     ["Which day are the bins emptied in {T}?", "When does rubbish collection happen in {T}?"]),
    ("Waste and recycling", "How often is recycling picked up?", "Recycling goes out {V}.",
     lambda r: pick(r, ["every week", "every two weeks", "twice a month"]),
     ["How frequently is recycling collected in {T}?", "How often do {T} recycling bins get collected?"]),
    ("Parking", "How much is a resident parking permit?", "A permit costs {V} per year.",
     lambda r: f"RM {r.choice([60, 80, 120, 150])}", ["What does a resident parking permit cost in {T}?",
                                                       "How much do I pay to park outside my house in {T}?"]),
    ("Building and renovation", "How long does a renovation permit take?", "Most applications are decided within {V}.",
     lambda r: f"{r.choice([14, 21, 30, 45])} working days", ["How long does {T} take to approve a renovation permit?",
                                                             "How soon will I hear back about my building application in {T}?"]),
    ("Libraries", "When is the central library open?", "It opens {V}.",
     lambda r: pick(r, ["9am to 6pm, Monday to Saturday", "10am to 8pm every day", "8am to 5pm on weekdays"]),
     ["What are the opening hours of the {T} central library?", "When can I visit the library in {T}?"]),
    ("Pets", "Do I need a dog licence?", "Yes, a licence costs {V} and must be renewed yearly.",
     lambda r: f"RM {r.choice([10, 15, 20, 25])}", ["How much is a dog licence in {T}?", "What is the fee to license a dog in {T}?"]),
    ("Noise", "Who do I call about noise at night?", "Call the council hotline, which takes noise reports {V}.",
     lambda r: pick(r, ["from 6pm to 2am", "24 hours a day", "from 8pm to midnight"]),
     ["When can I report loud neighbours to {T} council?", "What hours does the {T} noise hotline run?"]),
]


def councils(rng, n):
    docs = []
    for i, town in enumerate(TOWNS[:n]):
        b = DocBuilder(f"town-{i + 1:02d}", f"{town} Council: frequently asked questions", town, "council FAQ")
        b.section("About these answers")
        b.sentence(f"These answers cover the most common questions from {town} residents.")
        fill(b, rng, FAQ_FILL, 2)
        current = None
        for head, faq_q, ans, val, qs in FAQ:
            if head != current:
                b.section(head)
                current = head
            b.raw("\nQ: " + faq_q)
            b.raw("\nA:")
            b.fact(Fact(ans, val(rng), pick(rng, qs).replace("{T}", town), False))
            fill(b, rng, FAQ_FILL, 1)
        docs.append(b.build())
    return docs


def build(rng):
    return courses(rng, 20) + insurance(rng, 20) + councils(rng, 15)
