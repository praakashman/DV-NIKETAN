"""
Seed the website with clearly-marked placeholder content so the site is
fully browsable before the school provides official information.

Everything created here is EDITABLE from Django Admin (the whole point of
the CMS). No official phone numbers, emails, fees or historical claims are
invented — placeholder tokens such as "+977-XXXXXXXXXX" and
"info@example.com" are used so the administrator replaces them deliberately.

Usage:  python manage.py seed_placeholders
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from apps.academics.models import Program, SchoolClass, Subject
from apps.admissions.models import AdmissionFaq, AdmissionInformation
from apps.downloads.models import Document
from apps.events.models import Event
from apps.gallery.models import GalleryAlbum, GalleryImage
from apps.news.models import News
from apps.notices.models import Notice
from apps.school.models import (
    Achievement,
    ContactInformation,
    Department,
    Infrastructure,
    MissionVision,
    PrincipalMessage,
    SchoolProfile,
    SiteSettings,
    SocialLink,
    Staff,
    Teacher,
)
from apps.accounts.models import UserProfile

PLACEHOLDER_PHONE = "+977-XXXXXXXXXX"
PLACEHOLDER_EMAIL = "info@example.com"


class Command(BaseCommand):
    help = "Seed editable placeholder content (idempotent — skips what already exists)."

    def add_arguments(self, parser):
        parser.add_argument("--admin-user", default="admin", help="Username for the Django admin account.")
        parser.add_argument("--admin-password", default="ChangeMe#2025", help="Password for the Django admin account.")

    def handle(self, *args, **options):
        self.stdout.write("Seeding placeholder content…")
        self.school_profile()
        self.site_settings()
        self.principal()
        self.mission_vision()
        self.infrastructure()
        self.achievements()
        self.socials()
        self.contact_info()
        self.departments_and_academics()
        self.people()
        self.notices()
        self.events()
        self.news()
        self.gallery()
        self.documents()
        self.admission_content()
        self.admin_user(options)
        self.demo_profiles(options)
        self.stdout.write(self.style.SUCCESS("Seed complete. All content is editable in Django Admin."))

    def school_profile(self):
        if SchoolProfile.objects.exists():
            return
        SchoolProfile.objects.create(
            name="DV Niketan School",
            tagline="Learning · Character · Community — Birendranagar, Surkhet",
            description=(
                "PLACEHOLDER — DV Niketan School is an educational community in Birendranagar, "
                "Surkhet, Nepal. Replace this description with the school's official introduction."
            ),
            about_summary=(
                "PLACEHOLDER — A short official introduction of the school will appear here. "
                "The administrator can update it from Django Admin under School Content → School Profile."
            ),
            history=(
                "PLACEHOLDER — The official history of the school will be published here once "
                "approved by school management: founding year, growth milestones and key moments."
            ),
            address="Birendranagar, Surkhet, Nepal",
            phone=PLACEHOLDER_PHONE,
            email=PLACEHOLDER_EMAIL,
            map_embed_url="https://www.google.com/maps?q=Birendranagar,%20Surkhet,%20Nepal&output=embed",
        )
        self.stdout.write("  ✓ School profile")

    def site_settings(self):
        if SiteSettings.objects.exists():
            return
        SiteSettings.objects.create(
            meta_description=(
                "DV Niketan School, Birendranagar, Surkhet, Nepal — official website with notices, "
                "events, news, admissions, academics and school information."
            ),
            footer_about="PLACEHOLDER — short description of the school for the footer, editable from Django Admin.",
            footer_copyright="All rights reserved.",
            admission_open=True,
            admission_banner_text="Admission open for the new academic session — apply online today!",
        )
        self.stdout.write("  ✓ Site settings")

    def principal(self):
        if PrincipalMessage.objects.exists():
            return
        PrincipalMessage.objects.create(
            person_name="[Principal Name]",
            designation="Principal",
            photo="school/principal/principal.jpg",
            message=(
                "PLACEHOLDER MESSAGE — Dear students, parents and well-wishers, welcome to our school. "
                "Replace this text with the official principal's message: a warm welcome, the school's "
                "educational philosophy, commitment to students and an invitation to visit or contact the office."
            ),
        )
        self.stdout.write("  ✓ Principal's message")

    def mission_vision(self):
        if MissionVision.objects.exists():
            return
        MissionVision.objects.create(
            kind=MissionVision.KIND_MISSION, title="Our Mission",
            body=("PLACEHOLDER — To provide quality education that develops knowledge, skills and "
                  "character in every student, in partnership with parents and the community."),
            icon="bi-bullseye",
        )
        MissionVision.objects.create(
            kind=MissionVision.KIND_VISION, title="Our Vision",
            body=("PLACEHOLDER — To be a leading centre of learning in Surkhet that nurtures confident, "
                  "responsible and lifelong learners."),
            icon="bi-eye",
        )
        for title, body, icon in [
            ("Academic Excellence", "PLACEHOLDER — high standards in teaching and learning.", "bi-award"),
            ("Discipline & Respect", "PLACEHOLDER — a safe, respectful learning environment.", "bi-shield-check"),
            ("Community", "PLACEHOLDER — strong bonds among students, parents and teachers.", "bi-people"),
        ]:
            MissionVision.objects.create(kind=MissionVision.KIND_VALUES, title=title, body=body, icon=icon)
        self.stdout.write("  ✓ Mission / Vision / Values")

    def infrastructure(self):
        if Infrastructure.objects.exists():
            return
        items = [
            ("Science Laboratory", "PLACEHOLDER — description of the school science labs.", "bi-flask"),
            ("Computer Lab", "PLACEHOLDER — description of computer and ICT facilities.", "bi-pc-display"),
            ("Library", "PLACEHOLDER — description of the library and reading resources.", "bi-book"),
            ("Playground & Sports", "PLACEHOLDER — description of sports facilities and activities.", "bi-dribbble"),
            ("Transport", "PLACEHOLDER — description of school transport service.", "bi-bus-front"),
            ("Safe Campus", "PLACEHOLDER — description of campus safety and care.", "bi-shield-lock"),
        ]
        for i, (title, desc, icon) in enumerate(items):
            Infrastructure.objects.create(title=title, description=desc, icon=icon, order=i)
        self.stdout.write("  ✓ Infrastructure / Why-choose-us")

    def achievements(self):
        if Achievement.objects.exists():
            return
        year = timezone.localdate().year - 1
        Achievement.objects.create(
            title="[Sample] SEE Toppers Recognition",
            description="PLACEHOLDER — describe an official academic achievement of the school.", year=year, order=1,
        )
        Achievement.objects.create(
            title="[Sample] District Sports Meet Winners",
            description="PLACEHOLDER — describe an official sports achievement of the school.", year=year, order=2,
        )
        self.stdout.write("  ✓ Achievements")

    def socials(self):
        if SocialLink.objects.exists():
            return
        SocialLink.objects.create(platform="facebook", url="https://www.facebook.com/dv.niketan", label="Facebook", order=1)
        self.stdout.write("  ✓ Social links (Facebook reference page)")

    def contact_info(self):
        if ContactInformation.objects.exists():
            return
        ContactInformation.objects.create(
            label="School Office",
            address="Birendranagar, Surkhet, Nepal",
            phone=PLACEHOLDER_PHONE,
            email=PLACEHOLDER_EMAIL,
            office_hours="PLACEHOLDER — e.g. Sun–Fri, 9:00 AM – 4:00 PM",
            order=1,
        )
        self.stdout.write("  ✓ Contact information")

    def departments_and_academics(self):
        if Department.objects.exists():
            return
        dep_science = Department.objects.create(name="Science", description="PLACEHOLDER — science department.")
        dep_lang = Department.objects.create(name="Languages", description="PLACEHOLDER — languages department.")
        dep_social = Department.objects.create(name="Social Studies", description="PLACEHOLDER — social studies department.")
        Department.objects.create(name="Administration", description="PLACEHOLDER — administration and office.")

        p_pre = Program.objects.create(name="Pre-Primary (ECD)",
                                       description="PLACEHOLDER — early childhood development program introduction.",
                                       display_order=1)
        p_basic = Program.objects.create(name="Basic Education (Grades 1–8)",
                                         description="PLACEHOLDER — basic level program introduction.",
                                         display_order=2)
        p_sec = Program.objects.create(name="Secondary Education (Grades 9–10)",
                                       description="PLACEHOLDER — secondary level program introduction (SEE).",
                                       display_order=3)

        class_rows = [("Nursery", p_pre, 1), ("Lower KG", p_pre, 2), ("Upper KG", p_pre, 3)]
        class_rows += [(f"Grade {g}", p_basic if g <= 8 else p_sec, g) for g in range(1, 11)]
        for name, program, order in class_rows:
            SchoolClass.objects.create(name=name, program=program, display_order=order)

        subject_rows = [
            ("English", "ENG", dep_lang, None), ("Nepali", "NEP", dep_lang, None),
            ("Mathematics", "MATH", dep_science, p_sec), ("Science", "SCI", dep_science, p_sec),
            ("Social Studies", "SOC", dep_social, p_sec), ("Computer Science", "CS", dep_science, p_sec),
            ("Health & Physical Education", "HPE", None, p_basic),
        ]
        for name, code, dept, program in subject_rows:
            Subject.objects.create(name=name, code=code, department=dept, program=program)
        self.stdout.write("  ✓ Departments, programs, classes, subjects")

    def people(self):
        if not Teacher.objects.exists():
            t1 = Teacher.objects.create(
                name="[Sample] Anita Sharma", designation="Secondary Science Teacher",
                department=Department.objects.filter(name="Science").first(),
                qualification="M.Sc. (placeholder)", experience="8 years (placeholder)",
                bio="PLACEHOLDER — short biography of the teacher will be published by the school.",
                display_order=1,
            )
            t2 = Teacher.objects.create(
                name="[Sample] Ram Bahadur Thapa", designation="Mathematics Teacher",
                department=Department.objects.filter(name="Science").first(),
                qualification="M.A. (placeholder)",
                bio="PLACEHOLDER — short biography of the teacher will be published by the school.",
                display_order=2,
            )
            t3 = Teacher.objects.create(
                name="[Sample] Sita Karki", designation="English Teacher",
                department=Department.objects.filter(name="Languages").first(),
                qualification="B.Ed. (placeholder)",
                bio="PLACEHOLDER — short biography of the teacher will be published by the school.",
                display_order=3,
            )
            eng = Subject.objects.filter(code="ENG").first()
            if eng:
                t3.subjects.add(eng)
        if not Staff.objects.exists():
            Staff.objects.create(
                name="[Sample] Gita Adhikari", position="Office Administrator",
                department=Department.objects.filter(name="Administration").first(),
                bio="PLACEHOLDER — short biography of the staff member.", display_order=1,
            )
        self.stdout.write("  ✓ Sample teachers & staff")

    def notices(self):
        if Notice.objects.exists():
            return
        today = timezone.localdate()
        rows = [
            ("Admission Open for the New Academic Session",
             "PLACEHOLDER NOTICE — Applications are invited for the new academic session. "
             "Eligibility, required documents and the application form are available on the admission page. "
             "Replace with official admission notice text.", True),
            ("First Terminal Examination Routine Published",
             "PLACEHOLDER NOTICE — The examination routine for the first terminal examination has been "
             "published. Students are requested to check the routine and prepare accordingly.", False),
            ("Parent–Teacher Meeting Announcement",
             "PLACEHOLDER NOTICE — A parent–teacher meeting will be held to discuss student progress. "
             "Date and time will be confirmed by the class teachers.", False),
        ]
        for i, (title, desc, featured) in enumerate(rows):
            Notice.objects.create(
                title=title, slug=f"sample-notice-{i+1}", description=desc,
                published_date=today - timedelta(days=i * 3), is_featured=featured, is_published=True,
            )
        self.stdout.write("  ✓ Sample notices")

    def events(self):
        if Event.objects.exists():
            return
        today = timezone.localdate()
        Event.objects.create(
            title="Annual Sports Week", slug="annual-sports-week",
            description="PLACEHOLDER EVENT — a week of inter-house sports competitions, athletics and team games.",
            event_date=today + timedelta(days=21), start_time="09:00", end_time="15:00",
            location="School Ground (placeholder)", is_published=True,
        )
        Event.objects.create(
            title="Annual Cultural Program & Prize Distribution", slug="annual-cultural-program",
            description="PLACEHOLDER EVENT — cultural performances by students and distribution of academic prizes.",
            event_date=today + timedelta(days=45), start_time="11:00", end_time="16:00",
            location="School Hall (placeholder)", is_published=True,
        )
        Event.objects.create(
            title="Science Exhibition", slug="science-exhibition",
            description="PLACEHOLDER EVENT — students present science projects and experiments to visitors.",
            event_date=today - timedelta(days=30), start_time="10:00", end_time="14:00",
            location="Science Lab (placeholder)", is_published=True,
        )
        self.stdout.write("  ✓ Sample events")

    def news(self):
        if News.objects.exists():
            return
        today = timezone.localdate()
        News.objects.create(
            title="New Academic Session Begins", slug="new-academic-session-begins",
            summary="PLACEHOLDER — short teaser for the news article.",
            content=("PLACEHOLDER NEWS — The school warmly welcomed students to the new academic session. "
                     "Replace with official news content, photos and details from the admin panel."),
            author_name="School Office", published_date=today - timedelta(days=2),
            is_featured=True, is_published=True,
        )
        News.objects.create(
            title="Students Participate in Inter-School Quiz", slug="inter-school-quiz-participation",
            summary="PLACEHOLDER — short teaser for the news article.",
            content="PLACEHOLDER NEWS — details of student participation and results in the inter-school quiz.",
            author_name="School Office", published_date=today - timedelta(days=10), is_published=True,
        )
        self.stdout.write("  ✓ Sample news")

    def gallery(self):
        if GalleryAlbum.objects.exists():
            return
        albums = [
            ("Annual Sports Week", "sports", "PLACEHOLDER — photos from the annual sports week.", "images/gallery-sports.jpg"),
            ("Cultural Program", "cultural", "PLACEHOLDER — photos from the cultural program.", "images/gallery-cultural.jpg"),
            ("Library & Reading", "library", "PLACEHOLDER — students reading in the library.", "images/gallery-library.jpg"),
            ("Computer Lab", "computer-lab", "PLACEHOLDER — ICT classes in the computer lab.", "images/gallery-computer.jpg"),
            ("Annual Program & Awards", "annual-program", "PLACEHOLDER — awards and celebration photos.", "images/gallery-annual.jpg"),
            ("Campus", "campus", "PLACEHOLDER — around our campus.", "images/campus.jpg"),
        ]
        for title, slug, desc, img in albums:
            album = GalleryAlbum.objects.create(title=title, slug=slug, description=desc, is_published=True)
            GalleryImage.objects.create(album=album, image=img, caption=f"{title} (placeholder photo)")
            GalleryImage.objects.create(album=album, image=img, caption="Placeholder photo — replace with real photos")
        self.stdout.write("  ✓ Sample gallery albums")

    def documents(self):
        if Document.objects.exists():
            return
        Document.objects.create(
            title="Admission Application Form (Sample)", slug="admission-application-form",
            description="PLACEHOLDER — replace with the official admission form file.",
            category=Document.CATEGORY_ADMISSION, file="documents/sample-admission-form.txt",
            published_date=timezone.localdate(), is_public=True,
        )
        Document.objects.create(
            title="Academic Calendar (Sample)", slug="academic-calendar",
            description="PLACEHOLDER — replace with the official academic calendar.",
            category=Document.CATEGORY_ACADEMIC, file="documents/sample-academic-calendar.txt",
            published_date=timezone.localdate(), is_public=True,
        )
        self.stdout.write("  ✓ Sample documents")

    def admission_content(self):
        if not AdmissionInformation.objects.exists():
            rows = [
                ("info", "PLACEHOLDER — The school admits students subject to seat availability and the official admission procedure."),
                ("eligibility", "PLACEHOLDER — Age criteria and prior-class completion requirements will be published by the school."),
                ("documents", "• Birth certificate\n• Previous mark-sheet / transfer certificate\n• Passport-size photographs\n(PLACEHOLDER — confirm with the office)"),
                ("dates", "PLACEHOLDER — admission opening date, deadline and interaction schedule will be published here."),
                ("process", "1. Submit the application form\n2. School interaction / entrance step\n3. Confirmation by the office\n(PLACEHOLDER — confirm official steps)"),
                ("fees", "PLACEHOLDER — official fee structure is available from the school office and will be published after approval."),
            ]
            for section, body in rows:
                AdmissionInformation.objects.create(section=section, body=body)
        if not AdmissionFaq.objects.exists():
            faqs = [
                ("When does admission open?", "PLACEHOLDER — the official admission period will be announced here and in the notices section."),
                ("Which documents are required?", "PLACEHOLDER — a list of required documents will be published; typically a birth certificate and previous school records."),
                ("Is there an entrance test?", "PLACEHOLDER — the school will publish its official interaction or entrance requirements."),
                ("How do I check my application status?", "Keep your reference number and contact the school office; the office can check the status of your application."),
            ]
            for i, (q, a) in enumerate(faqs):
                AdmissionFaq.objects.create(question=q, answer=a, order=i)
        self.stdout.write("  ✓ Admission content & FAQs")

    def admin_user(self, options):
        User = get_user_model()
        if not User.objects.filter(username=options["admin_user"]).exists():
            User.objects.create_superuser(options["admin_user"], "admin@example.com", options["admin_password"])
            self.stdout.write(f"  ✓ Superuser '{options['admin_user']}' created")
        else:
            self.stdout.write("  • Superuser already exists")

    def demo_profiles(self, options):
        """Demo role profiles bound to local login users (development
        convenience only — in production, roles are assigned via Admin after
        a real Clerk sign-in)."""
        User = get_user_model()
        demo = [
            ("student1", "Demo Student", UserProfile.ROLE_STUDENT),
            ("teacher1", "Demo Teacher", UserProfile.ROLE_TEACHER),
            ("staff1", "Demo Staff", UserProfile.ROLE_STAFF),
            ("principal1", "Demo Principal", UserProfile.ROLE_PRINCIPAL),
        ]
        for username, full_name, role in demo:
            if User.objects.filter(username=username).exists():
                continue
            first, last = full_name.split()[0], full_name.split()[-1]
            user = User.objects.create_user(username=username, password="Demo#12345",
                                            first_name=first, last_name=last, email=f"{username}@example.com")
            user.is_staff = role == UserProfile.ROLE_PRINCIPAL
            user.save()
            UserProfile.objects.create(user=user, full_name=full_name,
                                       email=f"{username}@example.com", role=role)
        self.stdout.write("  ✓ Demo dashboard accounts: student1 / teacher1 / staff1 / principal1 (password Demo#12345)")
