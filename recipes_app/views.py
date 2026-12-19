import os
import secrets
import time
import re

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST, require_http_methods

from .models import Admin, CUISINES, Recipe, SiteUser
from .utils import admin_required, verify_pass

PDF_DIR = os.path.join(settings.MEDIA_ROOT, "pdf")
IMG_DIR = os.path.join(settings.MEDIA_ROOT, "img")
MAX_PDF = 10 * 1024 * 1024  # 10 MB
MAX_IMG = 3 * 1024 * 1024   # 3 MB
IMG_TYPES = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


# ---------------------------------------------------------------- login.php
@require_http_methods(["GET", "POST"])
def login_view(request):
    role = request.POST.get("role") or request.GET.get("role") or "user"
    role = "admin" if role == "admin" else "user"

    # Already signed in? go straight to the right home page
    if role == "admin" and request.session.get("admin_login"):
        return redirect("a_home")
    if role == "user" and request.session.get("user_login"):
        return redirect("u_home")

    error, username = "", ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if role == "admin":
            obj = Admin.objects.filter(a_name=username).first()
            stored, key, home = (obj.a_password if obj else None), "admin_login", "a_home"
        else:
            obj = SiteUser.objects.filter(u_name=username).first()
            stored, key, home = (obj.u_password if obj else None), "user_login", "u_home"

        if obj and verify_pass(password, stored):
            request.session.cycle_key()          # session_regenerate_id(true)
            request.session[key] = username
            return redirect(home)
        error = "The username or password is incorrect. Check both and try again."

    return render(request, "login.html", {
        "page_title": "Sign in", "nav": "guest",
        "role": role, "error": error, "myusername": username,
    })


# -------------------------------------------------- a_logout.php / u_logout.php
def admin_logout(request):
    request.session.pop("admin_login", None)
    return redirect("/login/?role=admin")


def user_logout(request):
    request.session.pop("user_login", None)
    return redirect("login")


# ----------------------------------------------------------------- view.php
def view_recipe(request):
    if not request.session.get("user_login") and not request.session.get("admin_login"):
        return redirect("main")

    name = os.path.basename(request.GET.get("view", ""))
    full = os.path.join(PDF_DIR, name)
    if not name or not name.lower().endswith(".pdf") or not os.path.isfile(full):
        raise Http404("Recipe file not found.")

    return FileResponse(open(full, "rb"), content_type="application/pdf",
                        as_attachment=False, filename=name.replace('"', ""))


# ------------------------------------------------------------- a_delete.php
@admin_required
@require_POST   # CSRF is checked automatically by Django's CsrfViewMiddleware
def recipe_delete(request):
    try:
        rid = int(request.POST.get("id", 0))
    except ValueError:
        rid = 0

    recipe = Recipe.objects.filter(r_id=rid).first()
    if recipe:
        pdf = os.path.join(PDF_DIR, os.path.basename(recipe.r_file))
        recipe.delete()
        if os.path.isfile(pdf):
            os.remove(pdf)
        messages.success(request, "Recipe deleted.")
    else:
        messages.error(request, "That recipe no longer exists.")
    return redirect("a_home")


# ------------------------------------------------------------ rform_in.php
def _fail(request, msg):
    messages.error(request, msg)
    return redirect("rform")


def _upload_problem(f, what):
    if f is None:
        return f"Choose the {what} before saving."
    return ""


@admin_required
def recipe_add(request):
    if request.method != "POST":
        return redirect("rform")

    name = request.POST.get("rname", "").strip()
    rtype = request.POST.get("rtype", "").strip()
    img = request.FILES.get("rimg")
    pdf = request.FILES.get("rfile")

    if not name or rtype not in CUISINES:
        return _fail(request, "Enter a recipe name and choose a cuisine.")

    # ----- check the image
    msg = _upload_problem(img, "recipe image")
    if msg:
        return _fail(request, msg)
    if img.size > MAX_IMG:
        return _fail(request, "The image is larger than 3 MB. Resize it and upload it again.")
    try:
        from PIL import Image  # pip install pillow
        fmt = Image.open(img).format
        img.seek(0)
    except Exception:
        fmt = None
    if fmt not in IMG_TYPES:
        return _fail(request, "The image must be a JPG, PNG or WebP file.")

    # ----- check the PDF
    msg = _upload_problem(pdf, "recipe PDF")
    if msg:
        return _fail(request, msg)
    if pdf.size > MAX_PDF:
        return _fail(request, "That PDF is larger than 10 MB. Compress it and upload it again.")
    head = pdf.read(5)
    pdf.seek(0)
    if not pdf.name.lower().endswith(".pdf") or head != b"%PDF-":
        return _fail(request, "Only PDF files can be uploaded for the recipe. Choose a .pdf file.")

    # ----- save both files
    os.makedirs(PDF_DIR, exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(pdf.name))
    pdf_name = f"{int(time.time())}_{safe}"
    img_name = f"{int(time.time())}_{secrets.token_hex(4)}.{IMG_TYPES[fmt]}"
    pdf_path, img_path = os.path.join(PDF_DIR, pdf_name), os.path.join(IMG_DIR, img_name)

    try:
        for path, f in ((pdf_path, pdf), (img_path, img)):
            with open(path, "wb") as out:
                for chunk in f.chunks():
                    out.write(chunk)
    except OSError:
        for p in (pdf_path, img_path):
            if os.path.isfile(p):
                os.remove(p)
        return _fail(request, "The files could not be saved on the server. Check that the media folders are writable.")

    # ----- save in the database
    try:
        Recipe.objects.create(r_name=name, r_type=rtype, r_file=pdf_name,
                              r_img=img_name, r_flag="4")
    except Exception:
        os.remove(pdf_path)
        os.remove(img_path)
        return _fail(request, "The recipe could not be saved to the database.")

    messages.success(request, f"Recipe saved: {name}")
    return redirect("a_home")


# ------------------------------------------------------------- u_insert.php
def register(request):
    if request.method != "POST":
        return redirect("user_form")

    name = request.POST.get("uname", "").strip()
    cont = request.POST.get("ucont", "").strip()
    email = request.POST.get("uemail", "").strip()
    password = request.POST.get("upass", "")

    try:
        validate_email(email)
        email_ok = True
    except ValidationError:
        email_ok = False

    if not name or not cont or not email_ok or len(password) < 6:
        messages.error(request, "Fill in every field, use a valid email, and choose a password of at least 6 characters.")
        return redirect("user_form")

    if SiteUser.objects.filter(u_name=name).exists():
        messages.error(request, "That username is already taken. Try another one.")
        return redirect("user_form")

    try:
        SiteUser.objects.create(u_name=name, u_cont=cont, u_email=email,
                                u_password=make_password(password))
    except Exception:
        messages.error(request, "We could not create your account. Please try again.")
        return redirect("user_form")

    messages.success(request, "Account created. Sign in to start browsing recipes.")
    return redirect("login")
