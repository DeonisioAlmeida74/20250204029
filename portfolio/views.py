from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm, ContactForm
from .models import Certificate, Comment, Education, Experience, Profile, Project, Skill


def _base_context():
    return {"profile": Profile.objects.first()}


SKILL_GROUPS = [
    ("Programming & Web", ["language", "framework"]),
    ("Database", ["database"]),
    ("Tools", ["tool"]),
    ("Office & Computer", ["office"]),
    ("Design", ["design"]),
    ("Other", ["other"]),
]


def _skill_groups(skills):
    groups = []
    for label, categories in SKILL_GROUPS:
        items = [s for s in skills if s.category in categories]
        if items:
            groups.append({"label": label, "skills": items})
    return groups


def index(request):
    projects = Project.objects.all()
    certificates = Certificate.objects.all()
    all_skills = list(Skill.objects.all())
    skills = [s for s in all_skills if s.category != "soft"]
    soft_skills = [s for s in all_skills if s.category == "soft"]
    context = _base_context()
    context.update(
        {
            "educations": Education.objects.all(),
            "experiences": Experience.objects.all(),
            "skill_groups": _skill_groups(skills),
            "soft_skills": soft_skills,
            "projects": projects,
            "certificates": certificates,
            "stats": [
                ("bi-code-slash", "Projects", "Work I have built", projects.count()),
                ("bi-patch-check", "Certificates", "Skills validated", certificates.count()),
                ("bi-stack", "Skills", "Technologies I use", len(skills)),
            ],
            "form": ContactForm(),
            "comment_form": CommentForm(auto_id="comment_%s"),
            "comments": Comment.objects.filter(is_visible=True)[:30],
            "comment_total": Comment.objects.filter(is_visible=True).count(),
        }
    )
    return render(request, "portfolio/index.html", context)


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug)
    context = _base_context()
    context["project"] = project
    return render(request, "portfolio/project_detail.html", context)


@require_POST
def contact(request):
    form = ContactForm(request.POST)
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if form.is_valid():
        form.save()
        if is_ajax:
            return JsonResponse({"ok": True, "message": "Thank you! Your message has been sent."})
        messages.success(request, "Thank you! Your message has been sent.")
        return redirect("/#contact")
    if is_ajax:
        return JsonResponse({"ok": False, "errors": form.errors.get_json_data()}, status=400)
    messages.error(request, "Please check the form and try again.")
    return redirect("/#contact")


@require_POST
def comment(request):
    form = CommentForm(request.POST, request.FILES)
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if form.is_valid():
        c = form.save()
        if is_ajax:
            return JsonResponse(
                {
                    "ok": True,
                    "message": "Thank you for your comment!",
                    "comment": {
                        "name": c.name,
                        "message": c.message,
                        "photo": c.photo.url if c.photo else "",
                        "initials": c.initials,
                    },
                }
            )
        messages.success(request, "Thank you for your comment!", extra_tags="comment")
        return redirect("/#comments")
    if is_ajax:
        return JsonResponse({"ok": False, "errors": form.errors.get_json_data()}, status=400)
    messages.error(request, "Please check the comment form and try again.", extra_tags="comment")
    return redirect("/#comments")
