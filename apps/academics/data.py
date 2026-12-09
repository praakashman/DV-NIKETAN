"""Default public curriculum content for DV Niketan School."""

ACADEMIC_STAGES = [
    {
        "name": "Pre-Primary",
        "levels": "Pre-Nursery – UKG",
        "category": "pre-primary",
        "icon": "bi-balloon",
        "summary": "A warm, play-based start that builds language, confidence, curiosity and readiness for school.",
    },
    {
        "name": "Primary",
        "levels": "Class 1 – 5",
        "category": "primary",
        "icon": "bi-pencil",
        "summary": "Strong foundations in literacy, numeracy and the habits that help children learn independently.",
    },
    {
        "name": "Middle",
        "levels": "Class 6 – 8",
        "category": "middle",
        "icon": "bi-lightbulb",
        "summary": "Growing subject knowledge through inquiry, practical work, collaboration and responsible choices.",
    },
    {
        "name": "Secondary / SEE",
        "levels": "Class 9 – 10",
        "category": "see",
        "icon": "bi-mortarboard",
        "summary": "Focused subject learning, regular practice and guidance as learners prepare for the SEE.",
    },
    {
        "name": "Higher Secondary / +2",
        "levels": "Class 11 – 12",
        "category": "plus-two",
        "icon": "bi-journal-richtext",
        "summary": "A choice of Science, Management or Humanities/Education pathways for further study and careers.",
    },
]

ACADEMIC_PROGRAMS = [
    {
        "name": "Early Childhood / Montessori Program",
        "levels": "Pre-Nursery, Nursery, LKG & UKG",
        "category": "pre-primary",
        "icon": "bi-puzzle",
        "overview": (
            "A nurturing beginning built around purposeful play, hands-on discovery and age-appropriate routines. "
            "Children grow communication, coordination, independence and social confidence at their own pace."
        ),
        "focus": ["Language and early literacy", "Number sense and discovery", "Creative play and self-help skills"],
        "pathway": "Builds readiness for a confident transition into Class 1.",
        "eca": "Storytelling, music, movement, art and guided group play.",
    },
    {
        "name": "Foundational & Basic Education Program",
        "levels": "Class 1 – 8",
        "category": "basic",
        "icon": "bi-book-half",
        "overview": (
            "A broad learning journey that strengthens core skills and connects classroom learning with everyday "
            "life. Lessons encourage questions, practice, teamwork and steady progress."
        ),
        "focus": ["Reading, writing and mathematical thinking", "Science and social understanding", "Digital, creative and life skills"],
        "pathway": "Prepares learners for the subject choices and study habits of secondary school.",
        "eca": "Project work, reading, sports, arts, presentations and collaborative activities.",
    },
    {
        "name": "Secondary Education Examination (SEE) Preparation Program",
        "levels": "Class 9 – 10",
        "category": "see",
        "icon": "bi-award",
        "overview": (
            "A structured secondary program that supports subject mastery, revision and examination readiness "
            "while keeping learning practical, balanced and connected to future choices."
        ),
        "focus": ["Compulsory and optional subject learning", "Practice, feedback and revision", "Study planning and exam skills"],
        "pathway": "Supports progression to NEB +2 and other further-study pathways.",
        "eca": "Subject projects, sports, clubs and opportunities to present and collaborate.",
    },
    {
        "name": "NEB +2 Science",
        "levels": "Class 11 – 12 · Science",
        "category": "plus-two",
        "stream": "Science",
        "icon": "bi-atom",
        "overview": (
            "A science-focused pathway for learners who enjoy investigation, evidence, mathematics and applying "
            "ideas to questions about the natural and technical world."
        ),
        "focus": ["Physics, Chemistry and Biology or Computer Science", "Mathematical and analytical thinking", "Practical investigation and problem-solving"],
        "careers": "Possible further study in health sciences, engineering, information technology, agriculture and research.",
        "eca": "Science projects, demonstrations, quizzes, technology activities and team sports.",
    },
    {
        "name": "NEB +2 Management",
        "levels": "Class 11 – 12 · Management",
        "category": "plus-two",
        "stream": "Management",
        "icon": "bi-briefcase",
        "overview": (
            "A business and organization pathway exploring how people, resources and ideas come together in "
            "enterprises and communities."
        ),
        "focus": ["Accounting and business concepts", "Economics and organizational understanding", "Communication, numeracy and decision-making"],
        "careers": "Possible further study in business, accounting, banking, entrepreneurship, hospitality and public administration.",
        "eca": "Enterprise projects, presentations, financial-literacy activities, clubs and sports.",
    },
    {
        "name": "NEB +2 Humanities / Education",
        "levels": "Class 11 – 12 · Humanities / Education",
        "category": "plus-two",
        "stream": "Humanities / Education",
        "icon": "bi-people",
        "overview": (
            "A people-centred pathway for learners interested in society, culture, communication, learning and "
            "the ideas that shape communities."
        ),
        "focus": ["Social sciences and humanities", "Communication and critical thinking", "Education and community perspectives"],
        "careers": "Possible further study in education, social sciences, media, law, development and public service.",
        "eca": "Debate, writing, cultural activities, community projects, presentations and sports.",
    },
]

CLASS_DIRECTORY = [
    {
        "name": "Pre-Nursery", "age": "About 2½–3½ years", "stage": "Early childhood",
        "category": "pre-primary", "focus": "Settling in, sensory exploration, language, movement and play.",
    },
    {
        "name": "Nursery", "age": "About 3–4 years", "stage": "Early childhood",
        "category": "pre-primary", "focus": "Communication, social play, early concepts and growing independence.",
    },
    {
        "name": "LKG", "age": "About 4–5 years", "stage": "Early childhood",
        "category": "pre-primary", "focus": "Early literacy and numeracy through guided, hands-on activities.",
    },
    {
        "name": "UKG", "age": "About 5–6 years", "stage": "Early childhood",
        "category": "pre-primary", "focus": "School readiness, confidence, early reading and number sense.",
    },
]

for class_number in range(1, 11):
    if class_number <= 5:
        category, stage = "primary", "Primary"
        focus = "Core literacy, numeracy, science, social learning and age-appropriate projects."
    elif class_number <= 8:
        category, stage = "middle", "Middle"
        focus = "Broader subject learning, inquiry, practical work and independent study habits."
    else:
        category, stage = "see", "Secondary / SEE"
        focus = "Subject depth, assessment practice, revision and preparation for the SEE."

    CLASS_DIRECTORY.append(
        {
            "name": f"Class {class_number}",
            "age": f"About {class_number + 5}–{class_number + 6} years",
            "stage": stage,
            "category": category,
            "focus": focus,
        }
    )

for class_number in (11, 12):
    for stream_name in ("Science", "Management", "Humanities / Education"):
        CLASS_DIRECTORY.append(
            {
                "name": f"Class {class_number}",
                "stream": stream_name,
                "age": f"About {class_number + 5}–{class_number + 6} years",
                "stage": "Higher Secondary / +2",
                "category": "plus-two",
                "focus": f"Stream-specific learning, subject choices and preparation for {stream_name.lower()} pathways.",
            }
        )

SUBJECT_GROUPS = [
    {
        "name": "Pre-Primary Activities",
        "levels": "Pre-Nursery – UKG",
        "category": "pre-primary",
        "description": "Integrated, play-based experiences rather than a formal subject timetable.",
        "subjects": [
            {"name": "Language, stories & early literacy", "kind": "Learning area"},
            {"name": "Numbers, shapes & early maths", "kind": "Learning area"},
            {"name": "Nature, senses & discovery", "kind": "Learning area"},
            {"name": "Art, music & movement", "kind": "Creative activity"},
            {"name": "Social skills & practical life", "kind": "Learning area"},
        ],
    },
    {
        "name": "Primary Core Subjects",
        "levels": "Class 1 – 5",
        "category": "primary",
        "description": "Core learning is supported by creative, physical and practical activities.",
        "subjects": [
            {"name": "English", "kind": "Core"},
            {"name": "Nepali", "kind": "Core"},
            {"name": "Mathematics", "kind": "Core"},
            {"name": "Science", "kind": "Core"},
            {"name": "Social Studies", "kind": "Core"},
            {"name": "Health & Physical Education", "kind": "Core"},
            {"name": "Computer / Digital Learning", "kind": "Learning area"},
            {"name": "Art, creative work & local learning", "kind": "Learning area"},
        ],
    },
    {
        "name": "Middle School Subjects",
        "levels": "Class 6 – 8",
        "category": "middle",
        "description": "A wider subject mix develops knowledge, reasoning and practical application.",
        "subjects": [
            {"name": "English", "kind": "Core"},
            {"name": "Nepali", "kind": "Core"},
            {"name": "Mathematics", "kind": "Core"},
            {"name": "Science & Technology", "kind": "Core"},
            {"name": "Social Studies & Human Values", "kind": "Core"},
            {"name": "Health & Physical Education", "kind": "Core"},
            {"name": "Computer / Digital Learning", "kind": "Learning area"},
            {"name": "Creative and practical learning", "kind": "Learning area"},
        ],
    },
    {
        "name": "SEE Compulsory & Optional Subjects",
        "levels": "Class 9 – 10",
        "category": "see",
        "description": "Compulsory learning is complemented by optional subjects; options can vary by school and current curriculum.",
        "subjects": [
            {"name": "English", "kind": "Compulsory"},
            {"name": "Nepali", "kind": "Compulsory"},
            {"name": "Mathematics", "kind": "Compulsory"},
            {"name": "Science & Technology", "kind": "Compulsory"},
            {"name": "Social Studies", "kind": "Compulsory"},
            {"name": "Health / Population / Environment Education", "kind": "Compulsory area"},
            {"name": "Optional Mathematics", "kind": "Possible optional"},
            {"name": "Computer Science", "kind": "Possible optional"},
            {"name": "Accountancy or Economics", "kind": "Possible optional"},
        ],
    },
    {
        "name": "+2 Science Subjects",
        "levels": "Class 11 – 12 · Science",
        "category": "science",
        "description": "Stream combination and subject availability are confirmed by the school against current NEB provisions.",
        "subjects": [
            {"name": "English and Nepali", "kind": "Language"},
            {"name": "Physics", "kind": "Science"},
            {"name": "Chemistry", "kind": "Science"},
            {"name": "Biology or Computer Science", "kind": "Stream choice"},
            {"name": "Mathematics", "kind": "Stream subject"},
        ],
    },
    {
        "name": "+2 Management Subjects",
        "levels": "Class 11 – 12 · Management",
        "category": "management",
        "description": "Subject combination and availability are confirmed by the school against current NEB provisions.",
        "subjects": [
            {"name": "English and Nepali", "kind": "Language"},
            {"name": "Accountancy", "kind": "Stream subject"},
            {"name": "Economics", "kind": "Stream subject"},
            {"name": "Business Studies", "kind": "Stream subject"},
            {"name": "Mathematics or Computer Science", "kind": "Possible choice"},
        ],
    },
    {
        "name": "+2 Humanities / Education Subjects",
        "levels": "Class 11 – 12 · Humanities / Education",
        "category": "humanities",
        "description": "Subject combination and availability are confirmed by the school against current NEB provisions.",
        "subjects": [
            {"name": "English and Nepali", "kind": "Language"},
            {"name": "Sociology", "kind": "Possible stream subject"},
            {"name": "Education", "kind": "Possible stream subject"},
            {"name": "Economics or Population Studies", "kind": "Possible stream subject"},
            {"name": "Mass Communication / other humanities subjects", "kind": "Possible choice"},
        ],
    },
]

SUBJECT_FILTERS = [
    {"label": "All levels", "value": "all"},
    {"label": "Pre-Primary", "value": "pre-primary"},
    {"label": "Primary", "value": "primary"},
    {"label": "Middle", "value": "middle"},
    {"label": "SEE", "value": "see"},
    {"label": "+2 Science", "value": "science"},
    {"label": "+2 Management", "value": "management"},
    {"label": "+2 Humanities", "value": "humanities"},
]
