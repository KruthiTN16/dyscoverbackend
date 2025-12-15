# seed_bulk_demo.py
# Place this in the django project root next to manage.py
# Run with: python manage.py shell < seed_bulk_demo.py

import random
import json
from django.contrib.auth import get_user_model

User = get_user_model()

# ----- CONFIG: tweak these numbers for the demo -----
n_parents = 50
n_educators = 10
min_children_per_parent = 1
max_children_per_parent = 4
seed = 42

# ----- small name pools (expand if you want) -----
first_names = ["Aarav","Aria","Ishaan","Diya","Vivaan","Saanvi","Kabir","Maya","Rohan","Sara","Neel","Anaya","Isha","Veer","Nia","Reyansh","Zara","Arjun","Meera","Kavya"]
last_names = ["Sharma","Iyer","Patel","Gupta","Reddy","Khan","Singh","Nair","Das","Chopra","Bose","Joshi","Verma","Ahuja","Menon"]

question_templates = [
    "My child avoids reading aloud, confuses letters and gets frustrated quickly.",
    "Struggles with spelling and reading, often forgets sequences in instructions.",
    "Has difficulty breaking words into syllables, sometimes reverses letters.",
    "Reads slowly compared to peers and avoids reading tasks at home.",
    "Makes lots of spelling errors and loses focus during reading sessions.",
    ""
]

# set seed for reproducibility
random.seed(seed)

def mk_username(first, last, idx):
    uname = f"{first.lower()}.{last.lower()}{idx}"
    return uname[:30]

def mk_email(username, idx):
    return f"{username}+demo{idx}@example.com"

def safe_create_user(username, email, role, password="TestPass123", first_name="", last_name=""):
    """
    Use create_user if available else create and set password.
    Returns user instance.
    """
    try:
        if hasattr(User.objects, "create_user"):
            u = User.objects.create_user(username=username, email=email, password=password)
        else:
            u = User.objects.create(username=username, email=email)
            u.set_password(password)
            u.save()
    except Exception:
        # if username collision, fetch existing user
        u = User.objects.filter(username=username).first()
        if not u:
            # fallback: create with unique suffix
            username = username + str(random.randint(1000,9999))
            u = User.objects.create(username=username, email=email)
            u.set_password(password)
            u.save()

    # best effort: set role / names
    if hasattr(u, "role"):
        try:
            u.role = role
        except Exception:
            pass
    if first_name:
        try:
            u.first_name = first_name
        except Exception:
            pass
    if last_name:
        try:
            u.last_name = last_name
        except Exception:
            pass

    # staff flags for educator
    if role == "educator":
        try:
            u.is_staff = True
        except Exception:
            pass

    u.save()
    return u

def try_import(module_path, class_name):
    try:
        mod = __import__(module_path, fromlist=[class_name])
        return getattr(mod, class_name)
    except Exception:
        return None

# attempt to import children and assessment models
Child = try_import("students.models", "Child")
Assessment = try_import("assessments.models", "Assessment") or try_import("core.models", "Assessment")
Questionnaire = try_import("assessments.models", "Questionnaire") or try_import("core.models", "Questionnaire")
RiskResult = try_import("assessments.models", "RiskResult") or try_import("core.models", "RiskResult")
ConcernAnalysis = try_import("assessments.models", "ConcernAnalysis") or try_import("core.models", "ConcernAnalysis")

created_parents = []
created_educators = []
created_children = []
created_assessments = []

print("Models found:",
      "Child" if Child else "no Child",
      "Assessment" if Assessment else "no Assessment",
      "Questionnaire" if Questionnaire else "no Questionnaire")

# 1) Create educators
for i in range(1, n_educators + 1):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    uname = mk_username(fn, ln, i)
    email = mk_email(uname, i)
    u = safe_create_user(uname, email, role="educator", first_name=fn, last_name=ln)
    created_educators.append(u)

# 2) Create parents and children & optional assessments
parent_index = 1
child_index = 1
for i in range(1, n_parents + 1):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    uname = mk_username(fn, ln, parent_index)
    email = mk_email(uname, parent_index)
    parent = safe_create_user(uname, email, role="parent", first_name=fn, last_name=ln)
    created_parents.append(parent)
    parent_index += 1

    # create random number of children for this parent
    n_children = random.randint(min_children_per_parent, max_children_per_parent)
    for c in range(n_children):
        ch_name = f"{random.choice(first_names)} {random.choice(last_names)}"
        ch_age = random.randint(4, 14)
        ch_grade = random.choice(["Nursery","KG","1","2","3","4","5","6","7","8"])
        if Child is not None:
            try:
                # try sensible constructor (inspect common fields)
                kwargs = {}
                # find foreign key to parent by trying common field names
                fk_names = [f.name for f in Child._meta.get_fields() if f.is_relation and f.many_to_one]
                parent_field = None
                for nm in ("parent","guardian","user","owner"):
                    if nm in fk_names:
                        parent_field = nm
                        break
                if parent_field:
                    kwargs[parent_field] = parent
                # try commonly present fields
                for nm in ("name", "full_name", "first_name"):
                    if nm in [f.name for f in Child._meta.get_fields()]:
                        kwargs["name" if "name" in [f.name for f in Child._meta.get_fields()] else nm] = ch_name
                        break
                if "age" in [f.name for f in Child._meta.get_fields()]:
                    kwargs["age"] = ch_age
                if "grade" in [f.name for f in Child._meta.get_fields()]:
                    kwargs["grade"] = ch_grade
                if "school" in [f.name for f in Child._meta.get_fields()]:
                    kwargs["school"] = random.choice([
                        "Dyscover Public School",
                        "Green Valley School",
                        "National Public School",
                        "St. Mary's School"])

                child = Child.objects.create(**kwargs)
            except Exception:
                # fallback minimal creation
                try:
                    child = Child.objects.create(name=ch_name)
                except Exception as e:
                    child = None
                    print("Failed to create Child record:", e)
        else:
            child = None

        if child:
            created_children.append(child)
        child_index += 1

        # 3) optionally create an Assessment record if model exists
        if Assessment is not None:
            try:
                # build synthetic questionnaire dict of q_1..q_9 sampled 0..4
                q = {f"q_{k}": random.randint(0,4) for k in range(1,10)}
                concern = random.choice(question_templates)
                kwargs = {}
                # link child if Assessment has child FK
                field_names = [f.name for f in Assessment._meta.get_fields()]
                if "child" in field_names and child is not None:
                    kwargs["child"] = child
                elif "parent" in field_names:
                    kwargs["parent"] = parent
                elif "user" in field_names:
                    kwargs["user"] = parent

                # if Assessment has questionnaire JSON/text field name variations, try to use them
                if "questionnaire" in field_names:
                    kwargs["questionnaire"] = q
                elif "responses" in field_names:
                    kwargs["responses"] = q
                else:
                    # fallback: try to pass a JSON string into a 'data' or 'payload' field
                    for alt in ("data","payload"):
                        if alt in field_names:
                            kwargs[alt] = json.dumps(q)
                            break

                # parent concern fields
                for alt in ("parent_concern","concern_text","free_text","concern"):
                    if alt in field_names:
                        kwargs[alt] = concern
                        break

                # create the assessment
                a = Assessment.objects.create(**kwargs)
                created_assessments.append(a)
            except Exception as e:
                # non-fatal
                print("Could not create Assessment for child:", getattr(child, "id", None), "error:", e)

print("Created:", len(created_educators), "educators,", len(created_parents), "parents,", len(created_children), "children.")
if created_assessments:
    print("Also created", len(created_assessments), "assessments.")
else:
    print("No assessments were created (model not present or incompatible).")

print("Done. Example parent username:", created_parents[0].username if created_parents else None)
