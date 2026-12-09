"""Core test suite covering the DV Niketan School website.

Run with:  python manage.py test apps
Covers: models, publishing logic, forms, public views, search,
pagination, dashboards & permissions, API endpoints, file-upload
validation, admission and contact workflows, and security checks
(unauthorised dashboard access, CSRF, role escalation).
"""
from datetime import date, timedelta
from io import BytesIO, StringIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import OperationalError
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from apps.accounts.models import UserProfile
from apps.admissions.forms import AdmissionApplicationForm
from apps.admissions.models import AdmissionApplication, AdmissionFaq, AdmissionInformation
from apps.contact.forms import ContactForm
from apps.contact.models import ContactMessage
from apps.core.validators import validate_document_file, validate_image_file
from apps.core.views import error_500, search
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
from django.core.exceptions import ValidationError


def _enable_profiles(client):
    """Attach a profile to the test client request (simulating middleware)."""


class BaseDataTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profile = SchoolProfile.objects.create(
            name="DV Niketan School", address="Birendranagar, Surkhet, Nepal",
            phone="+977-XXXXXXXXXX", email="info@example.com",
        )
        cls.settings_row = SiteSettings.objects.create()
        cls.department = Department.objects.create(name="Science")
        cls.teacher = Teacher.objects.create(name="Test Teacher", slug="test-teacher", department=cls.department)
        cls.staff_member = Staff.objects.create(name="Test Staff", slug="test-staff")
        cls.notice = Notice.objects.create(
            title="Test Notice", slug="test-notice", description="A test notice body",
            published_date=date.today(), is_published=True,
        )
        cls.draft_notice = Notice.objects.create(
            title="Draft Notice", slug="draft-notice", description="Should not be public", is_published=False,
        )
        cls.event = Event.objects.create(
            title="Test Event", slug="test-event", description="Test event body",
            event_date=date.today() + timedelta(days=7), is_published=True,
        )
        cls.past_event = Event.objects.create(
            title="Past Event", slug="past-event", description="Old",
            event_date=date.today() - timedelta(days=7), is_published=True,
        )
        cls.news = News.objects.create(
            title="Test News", slug="test-news", content="Content of news",
            published_date=date.today(), is_published=True,
        )
        cls.album = GalleryAlbum.objects.create(title="Test Album", slug="test-album", is_published=True)
        cls.image = GalleryImage.objects.create(album=cls.album, image="images/hero.jpg")
        cls.document = Document.objects.create(
            title="Test Document", slug="test-document", file="documents/sample-admission-form.txt",
            is_public=True, published_date=date.today(),
        )
        cls.program_info = AdmissionInformation.objects.create(section="info", body="Admission info body")
        cls.faq = AdmissionFaq.objects.create(question="Q?", answer="A!")


class ModelTests(BaseDataTestCase):
    def test_school_profile_get_active_returns_none_when_no_profile_is_active(self):
        self.profile.is_active = False
        self.profile.save(update_fields=["is_active"])
        self.assertIsNone(SchoolProfile.get_active())

    def test_notice_is_public_only_when_published_and_dated(self):
        self.assertTrue(self.notice.is_public)
        self.draft_notice.is_published = True
        self.draft_notice.published_date = None
        self.assertFalse(self.draft_notice.is_public)

    def test_slug_autogeneration(self):
        n = Notice.objects.create(title="Slugless Notice", description="x")
        self.assertEqual(n.slug, "slugless-notice")
        n2 = Notice.objects.create(title="Slugless Notice", description="x")
        self.assertEqual(n2.slug, "slugless-notice-2")

    def test_teacher_slug_autogeneration_and_url(self):
        t = Teacher.objects.create(name="Another Teacher")
        self.assertTrue(t.slug.startswith("another-teacher"))
        self.assertEqual(t.get_absolute_url(), f"/teachers/{t.slug}/")

    def test_event_is_past(self):
        self.assertTrue(self.past_event.is_past)
        self.assertFalse(self.event.is_past)

    def test_mission_vision_kinds(self):
        mv = MissionVision.objects.create(kind=MissionVision.KIND_MISSION, title="T", body="B")
        self.assertEqual(mv.get_kind_display(), "Mission")

    def test_application_reference_no_generated(self):
        school_class = self._make_class()
        app = AdmissionApplication.objects.create(
            full_name="Applicant One", date_of_birth=date(2012, 5, 1), gender="male",
            address="Surkhet", guardian_name="Guardian", guardian_phone="9812345678",
            class_applied=school_class,
        )
        self.assertTrue(app.reference_no.startswith("DV"))
        self.assertIn("-", app.reference_no)

    def _make_class(self):
        from apps.academics.models import Program, SchoolClass

        program = Program.objects.create(name="P1")
        return SchoolClass.objects.create(name="Grade 1", program=program)


class ValidatorTests(TestCase):
    def test_document_extension_whitelist(self):
        bad = SimpleUploadedFile("evil.exe", b"MZ", content_type="application/octet-stream")
        with self.assertRaises(ValidationError):
            validate_document_file(bad)

    def test_document_extension_ok(self):
        ok = SimpleUploadedFile("file.pdf", b"%PDF-1.4", content_type="application/pdf")
        validate_document_file(ok)  # no exception

    def test_document_extension_rejects_mismatched_content(self):
        bad = SimpleUploadedFile("file.pdf", b"not a PDF", content_type="application/pdf")
        with self.assertRaises(ValidationError):
            validate_document_file(bad)

    def test_image_extension_whitelist(self):
        bad = SimpleUploadedFile("script.js", b"()", content_type="text/javascript")
        with self.assertRaises(ValidationError):
            validate_image_file(bad)

    def test_image_extension_rejects_invalid_image_content(self):
        bad = SimpleUploadedFile("image.jpg", b"not an image", content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_image_file(bad)

    def test_valid_image_content_is_accepted(self):
        image_buffer = BytesIO()
        Image.new("RGB", (1, 1)).save(image_buffer, format="PNG")
        upload = SimpleUploadedFile("image.png", image_buffer.getvalue(), content_type="image/png")
        validate_image_file(upload)

    def test_image_extension_must_match_image_format(self):
        image_buffer = BytesIO()
        Image.new("RGB", (1, 1)).save(image_buffer, format="PNG")
        upload = SimpleUploadedFile("image.jpg", image_buffer.getvalue(), content_type="image/jpeg")
        with self.assertRaises(ValidationError):
            validate_image_file(upload)


class PublicPageTests(BaseDataTestCase):
    def test_homepage_renders_sections(self):
        resp = self.client.get(reverse("core:home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Test Notice")
        self.assertContains(resp, "DV Niketan School")

    def test_about_pages(self):
        for url in ["school:about", "school:principal_message", "school:mission", "school:vision",
                    "school:history", "school:achievements", "school:teacher_list", "school:staff_list"]:
            resp = self.client.get(reverse(url))
            self.assertEqual(resp.status_code, 200, url)

    def test_academics_pages(self):
        for url in ["academics:academics", "academics:programs", "academics:classes", "academics:subjects"]:
            resp = self.client.get(reverse(url))
            self.assertEqual(resp.status_code, 200, url)

    def test_academics_pages_have_default_curriculum_without_database_entries(self):
        response_expectations = {
            "academics:academics": ["Pre-Nursery – UKG", "Higher Secondary / +2", "Apply for Admission"],
            "academics:programs": [
                "Early Childhood / Montessori Program",
                "Secondary Education Examination (SEE) Preparation Program",
                "NEB +2 Science",
            ],
            "academics:classes": ["Pre-Nursery", "Class 10", "Class 12", "Humanities / Education"],
            "academics:subjects": [
                "Pre-Primary Activities",
                "SEE Compulsory",
                "Optional Subjects",
                "+2 Management Subjects",
            ],
        }
        for url, expected_content in response_expectations.items():
            response = self.client.get(reverse(url))
            self.assertEqual(response.status_code, 200, url)
            for content in expected_content:
                self.assertContains(response, content, msg_prefix=url)
            self.assertNotContains(response, "Programs will appear here once published.", msg_prefix=url)
            if url == "academics:classes":
                self.assertEqual(len(response.context["classes"]), 20)

    def test_notice_list_excludes_drafts(self):
        resp = self.client.get(reverse("notices:list"))
        self.assertContains(resp, "Test Notice")
        self.assertNotContains(resp, "Draft Notice")

    def test_notice_detail_200_and_draft_404(self):
        resp = self.client.get(reverse("notices:detail", args=["test-notice"]))
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get(reverse("notices:detail", args=["draft-notice"]))
        self.assertEqual(resp.status_code, 404)

    def test_notice_search(self):
        resp = self.client.get(reverse("notices:list"), {"q": "Test"})
        self.assertContains(resp, "Test Notice")
        resp = self.client.get(reverse("notices:list"), {"q": "zzzz-no-match"})
        self.assertContains(resp, "No notices match")

    def test_events_upcoming_and_past(self):
        resp = self.client.get(reverse("events:list"))
        self.assertContains(resp, "Test Event")
        self.assertContains(resp, "Past Event")

    def test_event_and_news_detail(self):
        self.assertEqual(self.client.get(reverse("events:detail", args=["test-event"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("news:detail", args=["test-news"])).status_code, 200)

    def test_gallery_album(self):
        self.assertEqual(self.client.get(reverse("gallery:list")).status_code, 200)
        resp = self.client.get(reverse("gallery:album", args=["test-album"]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "lightbox")

    def test_downloads_list_and_download(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            self.document.file.save(
                "sample-admission-form.pdf",
                SimpleUploadedFile("sample-admission-form.pdf", b"test document"),
                save=True,
            )
            resp = self.client.get(reverse("downloads:list"))
            self.assertContains(resp, "Test Document")
            resp = self.client.get(reverse("downloads:download", args=["test-document"]))
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(b"".join(resp.streaming_content), b"test document")

    def test_admission_pages(self):
        self.assertEqual(self.client.get(reverse("admissions:info")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admissions:apply")).status_code, 200)
        self.assertContains(self.client.get(reverse("admissions:info")), "Q?")

    def test_contact_page(self):
        resp = self.client.get(reverse("contact:contact"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "form")

    def test_search_view(self):
        resp = self.client.get(reverse("core:search"), {"q": "Test"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "results for")

    def test_sitemap_and_robots(self):
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        resp = self.client.get("/robots.txt")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Sitemap")

    def test_teacher_detail(self):
        resp = self.client.get(reverse("school:teacher_detail", args=["test-teacher"]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Test Teacher")


class PaginationTests(BaseDataTestCase):
    def test_notice_pagination(self):
        for i in range(15):
            Notice.objects.create(
                title=f"Bulk Notice {i}", slug=f"bulk-notice-{i}", description="x",
                published_date=date.today(), is_published=True,
            )
        resp = self.client.get(reverse("notices:list"), {"page": 2})
        self.assertEqual(resp.status_code, 200)


class ContactFormTests(BaseDataTestCase):
    def test_valid_submission_creates_message(self):
        data = {"name": "Alice", "email": "alice@example.com", "subject": "Hello", "message": "A message long enough."}
        resp = self.client.post(reverse("contact:contact"), data)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertContains(resp, "Thank you")

    def test_invalid_submission_shows_errors(self):
        resp = self.client.post(reverse("contact:contact"), {"name": "", "email": "bad", "subject": "", "message": "hi"})
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(resp, "correct the errors")

    def test_form_validation_rules(self):
        form = ContactForm(data={"name": "A", "email": "x@example.com", "subject": "s", "message": "long enough message"})
        self.assertIn("name", form.errors)

    def test_contact_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        resp = client.post(reverse("contact:contact"), {"name": "Bob", "email": "b@e.com", "subject": "s", "message": "long enough message"})
        self.assertEqual(resp.status_code, 403)


class AdmissionFormTests(BaseDataTestCase):
    def setUp(self):
        from apps.academics.models import Program, SchoolClass

        self.school_class = SchoolClass.objects.create(name="Grade 2", program=Program.objects.create(name="P2"))
        self.valid = {
            "full_name": "Child Name", "date_of_birth": "2013-04-05", "gender": "female",
            "address": "Surkhet", "guardian_name": "Parent Name", "guardian_phone": "9812345678",
            "email": "parent@example.com", "class_applied": self.school_class.pk,
            "previous_school": "Old School", "message": "",
        }

    def test_apply_success(self):
        resp = self.client.post(reverse("admissions:apply"), self.valid)
        self.assertEqual(AdmissionApplication.objects.count(), 1)
        app = AdmissionApplication.objects.first()
        self.assertRedirects(resp, reverse("admissions:apply_success", args=[app.reference_no]))

    def test_phone_validation(self):
        data = dict(self.valid, guardian_phone="12")
        form = AdmissionApplicationForm(data)
        self.assertIn("guardian_phone", form.errors)

    def test_oversized_document_rejected(self):
        big = SimpleUploadedFile("big.pdf", b"x" * (11 * 1024 * 1024), content_type="application/pdf")
        data = dict(self.valid)
        files = {"documents": big}
        form = AdmissionApplicationForm(data, files)
        self.assertIn("documents", form.errors)

    def test_application_not_publicly_visible(self):
        """Applications must never be exposed through public pages/API."""
        school_class = self.school_class
        AdmissionApplication.objects.create(
            full_name="Secret Child", date_of_birth=date(2012, 1, 1), gender="male",
            address="X", guardian_name="G", guardian_phone="9800000000", class_applied=school_class,
        )
        resp = self.client.get(reverse("core:home"))
        self.assertNotContains(resp, "Secret Child")
        resp = self.client.get("/api/student/documents/")
        self.assertEqual(resp.status_code, 401)


class DashboardPermissionTests(BaseDataTestCase):
    def login_as(self, username, role, email="x@example.com"):
        from django.contrib.auth.models import User

        user = User.objects.create_user(username, email, "pass12345")
        if role:
            UserProfile.objects.create(user=user, full_name="T " + role, email=email, role=role)
        self.client.force_login(user)
        return user

    def test_dashboards_require_authentication(self):
        for url in ["accounts:dashboard_home", "accounts:dashboard_student", "accounts:dashboard_teacher",
                    "accounts:dashboard_staff", "accounts:dashboard_management", "accounts:profile"]:
            resp = self.client.get(reverse(url))
            self.assertEqual(resp.status_code, 302, url)

    def test_role_guards(self):
        self.login_as("stud", UserProfile.ROLE_STUDENT)
        self.assertEqual(self.client.get(reverse("accounts:dashboard_student")).status_code, 200)
        # A student must NOT reach teacher/staff/management dashboards
        self.assertEqual(self.client.get(reverse("accounts:dashboard_teacher")).status_code, 302)
        self.assertEqual(self.client.get(reverse("accounts:dashboard_management")).status_code, 302)

    def test_management_dashboard_visible_to_principal(self):
        self.login_as("prin", UserProfile.ROLE_PRINCIPAL)
        resp = self.client.get(reverse("accounts:dashboard_management"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Admission Applications")

    def test_pending_profile_cannot_enter_dashboard(self):
        self.login_as("pend", UserProfile.ROLE_PENDING)
        resp = self.client.get(reverse("accounts:dashboard_home"))
        self.assertContains(resp, "Pending Approval")

    def test_role_escalation_via_post_is_ignored(self):
        """Roles live in the DB — POSTing role data to profile must not elevate."""
        user = self.login_as("esc", UserProfile.ROLE_PENDING)
        resp = self.client.post(reverse("accounts:profile"), {"phone": "9812345678", "role": "admin"})
        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.role, UserProfile.ROLE_PENDING)
        self.assertEqual(profile.phone, "9812345678")

    def test_unauthorised_document_download_blocked(self):
        self.document.is_public = False
        self.document.save()
        resp = self.client.get(reverse("downloads:download", args=["test-document"]))
        self.assertEqual(resp.status_code, 404)


class AdminTests(BaseDataTestCase):
    def test_admin_requires_login(self):
        resp = self.client.get("/django-admin/", follow=False)
        self.assertEqual(resp.status_code, 302)

    def test_admin_login_and_model_pages(self):
        from django.contrib.auth.models import User

        User.objects.create_superuser("su", "su@example.com", "supass#123")
        self.client.login(username="su", password="supass#123")
        resp = self.client.get("/django-admin/")
        self.assertEqual(resp.status_code, 200)
        for path in [
            "/django-admin/notices/notice/", "/django-admin/events/event/", "/django-admin/news/news/",
            "/django-admin/gallery/galleryalbum/", "/django-admin/downloads/document/",
            "/django-admin/admissions/admissionapplication/", "/django-admin/contact/contactmessage/",
            "/django-admin/school/teacher/", "/django-admin/accounts/userprofile/",
        ]:
            self.assertEqual(self.client.get(path).status_code, 200, path)


class APITests(BaseDataTestCase):
    def test_public_read_endpoints(self):
        for url in ["/api/notices/", "/api/events/", "/api/news/", "/api/gallery/", "/api/teachers/"]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, url)

    def test_protected_endpoints_require_auth(self):
        for url in ["/api/me/", "/api/profile/", "/api/student/documents/"]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 401, url)

    def test_notice_serializer_hides_drafts(self):
        resp = self.client.get("/api/notices/")
        self.assertNotContains(resp, "Draft Notice")


class SecurityHeaderTests(BaseDataTestCase):
    def test_csrf_cookie_present_on_form_pages(self):
        resp = self.client.get(reverse("contact:contact"))
        self.assertIn("csrftoken", resp.cookies)

    def test_xframe_options_applied(self):
        resp = self.client.get(reverse("core:home"))
        self.assertIn(resp.headers.get("X-Frame-Options", ""), ["DENY", "SAMEORIGIN"])


class ErrorPageTests(TestCase):
    def test_404_page(self):
        resp = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(resp.status_code, 404)

    def test_500_page_does_not_query_database_context(self):
        request = RequestFactory().get("/")
        with patch.object(
            SchoolProfile,
            "get_active",
            side_effect=OperationalError("Database unavailable"),
        ) as get_active:
            response = error_500(request)

        self.assertEqual(response.status_code, 500)
        get_active.assert_not_called()


class SafeExceptionLoggingTests(TestCase):
    def test_request_exception_log_omits_exception_message_and_request_path(self):
        from types import SimpleNamespace

        from django.core.signals import got_request_exception

        request = SimpleNamespace(
            resolver_match=SimpleNamespace(route="contact/"),
            path="/contact/private-value/",
        )
        with self.assertLogs("apps.core.error_logging", level="ERROR") as captured:
            try:
                raise RuntimeError("sensitive exception detail")
            except RuntimeError:
                got_request_exception.send(sender=None, request=request)

        output = "\n".join(captured.output)
        self.assertIn("route=contact/", output)
        self.assertIn("exception_type=RuntimeError", output)
        self.assertNotIn("sensitive exception detail", output)
        self.assertNotIn("private-value", output)


class PlaceholderSeedCommandTests(TestCase):
    def test_seed_command_does_not_create_default_accounts(self):
        call_command("seed_placeholders", stdout=StringIO())
        self.assertFalse(get_user_model().objects.exists())
