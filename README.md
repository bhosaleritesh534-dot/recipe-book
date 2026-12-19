# Recipe Book (Django)

## Run it (first time)
    python -m venv venv
    venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac/Linux)
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py create_admin admin YourPassword
    python manage.py runserver

Open http://127.0.0.1:8000/

## Pages
/            home            /signup/      create account      /login/   user + admin login
/recipes/    user search     /dashboard/   admin dashboard     /dashboard/add/   add recipe

## Before you go live
- Change SECRET_KEY and set DEBUG = False in recipebook/settings.py
- Cuisine values: recipes_app/models.py -> CUISINES (keys must match r_type in your data)

## Using your old MySQL data
Uncomment the MySQL block in settings.py, pip install mysqlclient, then:
    python manage.py migrate --fake-initial
Copy your old pdf/ and img/ folders into media/pdf and media/img.
