from django.db import models

# Same list as CUISINES in your PHP config.php.
# KEY   = the exact value stored in receipe.r_type in your database (change keys to match!)
# label = text shown on the site, class = CSS class used by style.css (south / punjabi / maha)
CUISINES = {
    "south":    {"label": "South Indian",  "class": "south"},
    "punjabi":  {"label": "Punjabi",       "class": "punjabi"},
    "maha":     {"label": "Maharashtrian", "class": "maha"},
}



class Admin(models.Model):
    a_name = models.CharField(max_length=100, primary_key=True)
    a_password = models.CharField(max_length=255)

    class Meta:
        db_table = "admin"


class SiteUser(models.Model):
    u_name = models.CharField(max_length=100, primary_key=True)
    u_cont = models.CharField(max_length=30)
    u_email = models.CharField(max_length=254)
    u_password = models.CharField(max_length=255)

    class Meta:
        db_table = "user"


class Recipe(models.Model):
    r_id = models.AutoField(primary_key=True)
    r_name = models.CharField(max_length=200)
    r_type = models.CharField(max_length=50)
    r_file = models.CharField(max_length=255)   # PDF file name inside MEDIA_ROOT/pdf/
    r_img = models.CharField(max_length=255)    # image file name inside MEDIA_ROOT/img/
    r_flag = models.CharField(max_length=10, default="4")

    class Meta:
        db_table = "receipe"   # (sic) spelling kept from your PHP schema
