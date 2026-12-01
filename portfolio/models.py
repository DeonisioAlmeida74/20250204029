from django.contrib.staticfiles import finders
from django.db import models
from django.templatetags.static import static
from django.utils.text import slugify


def split_csv(value):
    return [item.strip() for item in (value or "").split(",") if item.strip()]


class Profile(models.Model):
    """The portfolio owner. Only one profile is used by the website."""

    full_name = models.CharField(max_length=150)
    title = models.CharField("Title / profession", max_length=150, help_text="e.g. Informatics Engineering Student")
    typing_roles = models.CharField(
        "Animated roles", max_length=300, blank=True,
        help_text="Roles shown with the typing effect on Home, separated by commas.",
    )
    photo = models.ImageField("Profile photo", upload_to="profile/", blank=True, null=True)
    about_photo = models.ImageField(
        "About photo", upload_to="profile/", blank=True, null=True,
        help_text="Optional. If empty, the profile photo is used.",
    )
    intro = models.TextField("Short introduction", help_text="Shown on the Home page.")
    biography = models.TextField(help_text="Shown in About Me. Leave an empty line between paragraphs.")
    self_description = models.TextField(
        "Description about myself", blank=True,
        help_text="A short description of your character, goals and motivation. Shown in About Me.",
    )
    languages = models.CharField(max_length=200, blank=True, help_text="Separated by commas.")
    birth_date = models.DateField("Date of birth", blank=True, null=True, help_text="Optional.")
    location = models.CharField("Place of residence", max_length=150, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    github_url = models.URLField("GitHub", blank=True)
    linkedin_url = models.URLField("LinkedIn", blank=True)
    instagram_url = models.URLField("Instagram", blank=True)
    facebook_url = models.URLField("Facebook", blank=True)
    tiktok_url = models.URLField("TikTok", blank=True)
    cv_file = models.FileField("CV (PDF)", upload_to="cv/", blank=True, null=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profile"

    def __str__(self):
        return self.full_name

    @property
    def roles_list(self):
        roles = split_csv(self.typing_roles)
        return roles or [self.title]

    @property
    def languages_list(self):
        return split_csv(self.languages)

    @property
    def biography_paragraphs(self):
        return [p.strip() for p in self.biography.replace("\r", "").split("\n\n") if p.strip()]

    @property
    def socials(self):
        items = [
            ("GitHub", "bi-github", self.github_url),
            ("LinkedIn", "bi-linkedin", self.linkedin_url),
            ("Instagram", "bi-instagram", self.instagram_url),
            ("Facebook", "bi-facebook", self.facebook_url),
            ("TikTok", "bi-tiktok", self.tiktok_url),
        ]
        return [{"name": n, "icon": i, "url": u} for n, i, u in items if u]


class Education(models.Model):
    institution = models.CharField(max_length=200)
    logo = models.ImageField(upload_to="education/", blank=True, null=True)
    level = models.CharField("Education level", max_length=120, help_text="e.g. Bachelor (Licenciatura)")
    field_of_study = models.CharField("Program / major", max_length=150, blank=True)
    start_year = models.PositiveSmallIntegerField(blank=True, null=True)
    end_year = models.PositiveSmallIntegerField(blank=True, null=True, help_text="Leave empty if still studying.")
    description = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0, help_text="Smaller numbers appear first.")

    class Meta:
        ordering = ["order", "-start_year"]
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.level} — {self.institution}"

    @property
    def initials(self):
        """Monogram shown when the institution has no logo."""
        words = [w for w in self.institution.replace("'", "").split() if w]
        if words and words[0].isalpha() and words[0].isupper() and len(words[0]) <= 5:
            return words[0]
        caps = [w[0] for w in words if w[0].isupper()]
        return "".join(caps[:3]) or self.institution[:2].upper()

    @property
    def period(self):
        if self.start_year and self.end_year:
            return f"{self.start_year} – {self.end_year}"
        if self.start_year:
            return f"{self.start_year} – Present"
        return ""


class Skill(models.Model):
    CATEGORY_CHOICES = [
        ("language", "Programming language"),
        ("framework", "Framework / library"),
        ("database", "Database"),
        ("tool", "Tool"),
        ("office", "Office & computer skill"),
        ("design", "Design"),
        ("soft", "Soft skill"),
        ("other", "Other"),
    ]
    name = models.CharField(max_length=80)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    icon = models.CharField(
        max_length=60, blank=True,
        help_text="Optional. A devicon name (python, django, mysql, java, php, canva...) or a Bootstrap Icons class (bi-keyboard, bi-people...).",
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    @property
    def is_bootstrap_icon(self):
        return self.icon.startswith("bi-")

    @property
    def icon_url(self):
        if not self.icon or self.is_bootstrap_icon:
            return ""
        # Prefer the local copy (works offline, e.g. when presenting in class);
        # fall back to the CDN for icon names that are not bundled.
        local = f"img/skills/{self.icon}.svg"
        if finders.find(local):
            return static(local)
        return f"https://cdn.jsdelivr.net/gh/devicons/devicon@v2.16.0/icons/{self.icon}/{self.icon}-original.svg"

    @property
    def initials(self):
        caps = [c for c in self.name if c.isupper()]
        return "".join(caps[:2]) if len(caps) >= 2 else self.name[:2].upper()


TECH_ICONS = {
    "python": "python", "django": "django", "java": "java", "html": "html5", "html5": "html5",
    "css": "css3", "css3": "css3", "javascript": "javascript", "js": "javascript", "mysql": "mysql",
    "mariadb": "mariadb", "php": "php", "bootstrap": "bootstrap", "bootstrap 5": "bootstrap",
    "spring boot": "spring", "spring": "spring", "laravel": "laravel",
    "git": "git", "github": "github", "vs code": "vscode", "vscode": "vscode", "linux": "linux",
    "canva": "canva",
}


class Project(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    description = models.CharField("Short description", max_length=300)
    details = models.TextField(blank=True, help_text="Full description for the project page. Empty line = new paragraph.")
    image = models.ImageField("Project photo", upload_to="projects/", blank=True, null=True)
    technologies = models.CharField(max_length=300, help_text="Separated by commas, e.g. Python, Django, MySQL")
    link = models.URLField("Project link", blank=True)
    repo_url = models.URLField("Source code link", blank=True)
    icon = models.CharField("Cover icon", max_length=40, default="bi-code-slash", help_text="Bootstrap Icons class, used when there is no photo.")
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "project"
            slug, n = base, 2
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def tech_list(self):
        return split_csv(self.technologies)

    @property
    def tech_items(self):
        """Technologies with a local logo when we have one (used on the project page)."""
        items = []
        for name in self.tech_list:
            icon = TECH_ICONS.get(name.lower())
            url = static(f"img/skills/{icon}.svg") if icon and finders.find(f"img/skills/{icon}.svg") else ""
            items.append({"name": name, "icon": icon if url else "", "icon_url": url})
        return items

    @property
    def detail_paragraphs(self):
        text = self.details or self.description
        return [p.strip() for p in text.replace("\r", "").split("\n\n") if p.strip()]


class Experience(models.Model):
    organization = models.CharField("Institution / company", max_length=200)
    position = models.CharField("Position", max_length=150)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True, help_text="Leave empty if still ongoing.")
    description = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "-start_date"]

    def __str__(self):
        return f"{self.position} — {self.organization}"

    @property
    def description_lines(self):
        return [line.strip(" -•\t") for line in self.description.replace("\r", "").split("\n") if line.strip(" -•\t")]

    @property
    def period(self):
        if self.start_date and self.end_date:
            return f"{self.start_date:%b %Y} – {self.end_date:%b %Y}"
        if self.start_date:
            return f"{self.start_date:%b %Y} – Present"
        return ""


class Certificate(models.Model):
    title = models.CharField(max_length=200)
    issuer = models.CharField(max_length=150, blank=True)
    issued_date = models.DateField(blank=True, null=True)
    image = models.ImageField(upload_to="certificates/")
    credential_url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "-issued_date"]

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.subject}"



class Comment(models.Model):
    """Public comments left by visitors (shown in the Contact section)."""

    name = models.CharField(max_length=80)
    message = models.TextField(max_length=500)
    photo = models.ImageField("Profile photo", upload_to="comments/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField("Show on website", default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.message[:40]}"

    @property
    def initials(self):
        parts = self.name.split()
        return "".join(p[0] for p in parts[:2]).upper() or "?"
