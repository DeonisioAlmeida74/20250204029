"""Fill the database with Deonisio's starting content (profile, education, skills, projects, certificates).

Run once after `migrate`:   python manage.py seed_portfolio
Everything can be edited afterwards in the Django Admin (/admin/).
Use --reset to wipe the portfolio tables and load the starting content again.
"""
import datetime
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand

from portfolio.models import Certificate, Education, Experience, Profile, Project, Skill

ASSETS = Path(settings.BASE_DIR) / "seed_assets"


def attach(field, path, name=None):
    path = Path(path)
    with open(path, "rb") as fh:
        field.save(name or path.name, File(fh), save=False)


class Command(BaseCommand):
    help = "Load the starting portfolio content."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing portfolio content first.")

    def handle(self, *args, **options):
        if options["reset"]:
            for model in (Certificate, Project, Skill, Experience, Education, Profile):
                model.objects.all().delete()
            self.stdout.write("Existing content removed.")

        if Profile.objects.exists():
            self.stdout.write(self.style.WARNING("Content already exists. Use --reset to load it again."))
            return

        # ------------------------------------------------------------ Profile
        profile = Profile(
            full_name="Deonisio Almeida da Costa",
            title="Engineering Informatics Student",
            typing_roles="Engineering Informatics Student, Django & Python Developer, Java Developer, Cybersecurity Enthusiast",
            intro=(
                "Engineering Informatics student at UNTL in Dili, Timor-Leste. I build web and desktop "
                "systems with Python, Django and Java, and I keep growing my skills in networking and cybersecurity."
            ),
            biography=(
                "I am an active student of Engineering Informatics at the National University of East Timor "
                "(UNTL) in Dili, Timor-Leste, with skills in Microsoft Office, communication and teamwork.\n\n"
                "I like turning real needs into working software: web applications built with Python and Django, "
                "and desktop systems built with Java. Before Django I worked with Java and Spring Boot, and I keep "
                "learning networking, internet infrastructure and cybersecurity through online courses.\n\n"
                "I completed an internship at the Ministry of Youth, Sports, Arts and Culture of Timor-Leste "
                "(January - April 2024). I speak Tetum, Indonesian, English and Portuguese."
            ),
            self_description=(
                "I am motivated to learn and to contribute in a professional work environment. "
                "I am responsible, disciplined and a fast learner, with great communication and teamwork skills, "
                "and I enjoy using technology to solve real problems."
            ),
            languages="Tetum, Indonesian, English, Portuguese",
            location="Becora, Dili, Timor-Leste",
            email="takkamallay@gmail.com",
            phone="+670 76591439",
        )
        attach(profile.photo, ASSETS / "photo_card.jpg", "deonisio-card.jpg")
        attach(profile.about_photo, ASSETS / "photo_about.jpg", "deonisio-about.jpg")
        profile.save()

        # ---------------------------------------------------------- Education (from the CV)
        # Only UNTL has a logo for now: upload the other logos in Admin -> Education.
        educations = [
            ("National University of Timor Lorosa'e (UNTL)", "University (Undergraduate)", "Engineering Informatics", 2025, None, "Dili, Timor-Leste", "untl_logo.png"),
            ("ESTV No. 2 of Lospalos", "Technical Vocational Secondary School (ESTV)", "", 2018, 2021, "", None),
            ("Saint Dominic of Savior", "School", "", 2018, 2021, "", None),
            ("EBC No. 2 De Mehara", "Basic Education (EBC)", "", 2011, 2018, "", None),
        ]
        for order, (name, level, field, start, end, desc, logo) in enumerate(educations, start=1):
            edu = Education(institution=name, level=level, field_of_study=field, start_year=start,
                            end_year=end, description=desc, order=order)
            if logo:
                attach(edu.logo, ASSETS / logo, "untl.png")
            edu.save()

        # --------------------------------------------------------- Experience (from the CV)
        Experience.objects.create(
            organization="Ministry of Youth, Sports, Arts and Culture of Timor-Leste",
            position="Intern",
            start_date=datetime.date(2024, 1, 1),
            end_date=datetime.date(2024, 4, 30),
            description=(
                "Participated in youth and sports programs\n"
                "Learned the process of working in government institutions\n"
                "Performed tasks according to the guidance of the Head of Department"
            ),
            order=1,
        )

        # ------------------------------------------------------------- Skills
        skills = [
            # programming & web
            ("Python", "language", "python"),
            ("Django", "framework", "django"),
            ("Java", "language", "java"),
            ("Spring Boot", "framework", "spring"),
            ("HTML5", "language", "html5"),
            ("CSS3", "language", "css3"),
            ("JavaScript", "language", "javascript"),
            ("Bootstrap", "framework", "bootstrap"),
            ("PHP", "language", "php"),
            ("Laravel", "framework", "laravel"),
            # databases
            ("MySQL", "database", "mysql"),
            ("MariaDB", "database", "mariadb"),
            # tools
            ("NetBeans", "tool", "bi-code-square"),
            ("VS Code", "tool", "vscode"),
            # from the CV: hard skills
            ("Microsoft Word", "office", "bi-file-earmark-word"),
            ("Microsoft Excel", "office", "bi-file-earmark-excel"),
            ("Microsoft PowerPoint", "office", "bi-file-earmark-slides"),
            ("Internet & Email", "office", "bi-envelope-at"),
            ("Computer / Laptop", "office", "bi-laptop"),
            ("Typing", "office", "bi-keyboard"),
            ("Canva", "design", "canva"),
            ("CapCut", "design", "bi-camera-reels"),
            # from the CV: soft skills
            ("Great Communication", "soft", "bi-chat-dots"),
            ("Teamwork", "soft", "bi-people"),
            ("Responsible", "soft", "bi-shield-check"),
            ("Disciplined", "soft", "bi-alarm"),
            ("Fast Learner", "soft", "bi-lightning-charge"),
        ]
        for order, (name, category, icon) in enumerate(skills, start=1):
            Skill.objects.create(name=name, category=category, icon=icon, order=order)

        # ----------------------------------------------------------- Projects
        kelas = Project(
            title="Kelas Kami",
            description="University class management system with attendance, grades, courses and class profiles.",
            details=(
                "Kelas Kami is a complete class management system for a university, built with Django.\n\n"
                "It records student attendance, stores grades, manages courses and shows a profile page for each class."
            ),
            technologies="Python, Django, HTML, CSS",
            icon="bi-mortarboard",
            order=1,
        )
        # Placeholder cover: replace it with a class photo in Admin -> Projects -> Kelas Kami.
        attach(kelas.image, ASSETS / "photo_about.jpg", "kelas-kami.jpg")
        kelas.save()

        Project.objects.create(
            title="Sistema Akademic",
            description="Online academic information system with a login page, available on the web.",
            details=(
                "Sistema Akademic is an academic information system that users open in the browser and enter "
                "through a login page.\n\n"
                "It is published online, so it can be tested live with the project link."
            ),
            technologies="PHP, MySQL, HTML, CSS",
            link="https://sistema-akademic.rf.gd/login.php",
            icon="bi-journal-bookmark",
            order=2,
        )
        Project.objects.create(
            title="Preschool Student Management System",
            description="Desktop system to register preschool students, parents, attendance and development reports.",
            details=(
                "Sistema Jestaun Estudante Pre-Escolar is a desktop application written in Java Swing and built in NetBeans, "
                "with a MariaDB database.\n\n"
                "It manages student registration with sequential registration numbers, parents/guardians linked to each "
                "student, daily attendance, developmental observation reports (physical, cognitive and social) and printable "
                "reports by gender, class and year."
            ),
            technologies="Java, Swing, NetBeans, MariaDB",
            icon="bi-people",
            order=3,
        )
        portfolio_project = Project(
            title="Personal Portfolio Website",
            description="This website: a Django + MySQL portfolio with an admin dashboard to manage all content.",
            details=(
                "My personal portfolio, built as the final project of my web programming course.\n\n"
                "Visitors can read about me, see my education, skills, projects and certificates, send me a message and "
                "leave a comment. I manage everything (profile, education, skills, projects, experience, messages and "
                "comments) from the Django Admin."
            ),
            technologies="Python, Django, MySQL, Bootstrap 5, JavaScript",
            icon="bi-person-badge",
            order=4,
        )
        cover = ASSETS / "project_portfolio.jpg"
        if cover.exists():
            attach(portfolio_project.image, cover, "portfolio-website.jpg")
        portfolio_project.save()

        # -------------------------------------------------------- Certificates
        D = ASSETS / "certificates"
        certs = [
            ("AI Career Readiness", "ASEAN Foundation", datetime.date(2026, 10, 3), "ai_career_readiness.jpg"),
            ("Digital Safety Awareness & Cyber Hygiene", "ASEAN Foundation", datetime.date(2026, 11, 16), "cyber_hygiene.jpg"),
            ("Microsoft's Guide to a Secure Digital World", "ASEAN Foundation", datetime.date(2026, 11, 13), "secure_digital_world.jpg"),
            ("Routing Fundamentals", "APNIC Academy", datetime.date(2026, 10, 28), "apnic_routing.jpg"),
            ("IPv6 Address Planning", "APNIC Academy", datetime.date(2026, 10, 28), "apnic_ipv6.jpg"),
            ("Understanding the Internet", "Keio University & APIE (FutureLearn)", datetime.date(2026, 9, 22), "understanding_internet.jpg"),
            ("WikiTraining: Open Knowledge & Wikimedia", "Wikimedia ESEAP", datetime.date(2026, 6, 27), "wikimedia.jpg"),
            ("Operating the Internet (Course 02)", "SOI Asia", None, "soi_asia.jpg"),
        ]
        for order, (title, issuer, date, filename) in enumerate(certs, start=1):
            cert = Certificate(title=title, issuer=issuer, issued_date=date, order=order)
            attach(cert.image, D / filename)
            cert.save()

        # ------------------------------------------------------- Admin account
        User = get_user_model()
        if not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin12345")
            self.stdout.write(self.style.WARNING(
                "Admin account created -> username: admin | password: admin12345  (change it in /admin/ after logging in)"
            ))

        self.stdout.write(self.style.SUCCESS("Portfolio content loaded. Open /admin/ to edit it."))
