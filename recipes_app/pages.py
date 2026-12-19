"""Page views: main.php, user_form.php, rform.php, a_home.php, u_home.php"""
from urllib.parse import urlencode

from django.db.models import Count, Q
from django.shortcuts import render

from .models import CUISINES, Recipe
from .utils import admin_required, user_required


def _decorate(r):
    """Replaces cuisine_label() / cuisine_class() helpers from PHP."""
    info = CUISINES.get(r.r_type, {})
    r.label = info.get("label", r.r_type)
    r.cls = info.get("class", "")
    return r


def _cuisine_list():
    return [{"value": k, "label": v["label"], "class": v["class"]} for k, v in CUISINES.items()]


# index.php  (main)
def main(request):
    browse = "u_home" if request.session.get("user_login") else "login"
    return render(request, "main.html", {"page_title": "Home", "nav": "guest", "browse_link": browse})


# user_form.php
def user_form(request):
    return render(request, "user_form.html", {"page_title": "Create account", "nav": "guest"})


# rform.php
@admin_required
def rform(request):
    return render(request, "rform.html", {
        "page_title": "Add recipe", "nav": "admin", "cuisines": _cuisine_list()})


# a_home.php
@admin_required
def a_home(request):
    counts = {row["r_type"]: row["c"] for row in
              Recipe.objects.values("r_type").annotate(c=Count("r_id"))}
    stats = [dict(c, count=counts.get(c["value"], 0)) for c in _cuisine_list()]
    recipes = [_decorate(r) for r in Recipe.objects.order_by("-r_id")]
    return render(request, "a_home.html", {
        "page_title": "Dashboard", "nav": "admin",
        "total": sum(counts.values()), "stats": stats, "recipes": recipes})


# u_home.php
@user_required
def u_home(request):
    q = request.GET.get("q", "").strip()
    rtype = request.GET.get("type", "").strip()
    if rtype and rtype not in CUISINES:
        rtype = ""

    qs = Recipe.objects.filter(Q(r_name__icontains=q) | Q(r_type__icontains=q))
    if rtype:
        qs = qs.filter(r_type=rtype)
    recipes = [_decorate(r) for r in qs.order_by("-r_id")]

    def chip_url(value):
        params = {}
        if value:
            params["type"] = value
        if q:
            params["q"] = q
        return "?" + urlencode(params) if params else "?"

    chips = [{"label": "All cuisines", "url": chip_url(""), "active": rtype == ""}]
    for c in _cuisine_list():
        chips.append({"label": c["label"], "url": chip_url(c["value"]), "active": rtype == c["value"]})

    return render(request, "u_home.html", {
        "page_title": "Recipes", "nav": "user",
        "q": q, "type": rtype, "chips": chips,
        "recipes": recipes, "count": len(recipes)})
