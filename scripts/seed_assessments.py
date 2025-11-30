import random
from django.contrib.auth import get_user_model
from assessments.models import Assessment, RiskResult, Questionnaire
from students.models import Child

User = get_user_model()

qs = list(Questionnaire.objects.all())
children = list(Child.objects.all())
parents = [u for u in User.objects.all() if u.role == "parent"]

if not qs:
    print("No questionnaires found, creating one.")
    q = Questionnaire.objects.create(title="DEST-2 Demo", slug="dest2-demo")
    qs = [q]

count = 0
for _ in range(40):  # create 40 assessments
    parent = random.choice(parents)
    child = random.choice(children)
    questionnaire = random.choice(qs)

    answers = {f"q_{i}": random.randint(0, 4) for i in range(1, 10)}

    a = Assessment.objects.create(
        parent=parent,
        student_name=child.name if hasattr(child, "name") else f"{child.id}",
        questionnaire=questionnaire,
        answers=answers,
    )

    RiskResult.objects.create(
        assessment=a,
        risk_score=round(random.uniform(0, 1), 2),
        risk_level=random.choice(["Low", "Medium", "High"]),
        method="synthetic-demo"
    )

    count += 1

print(f"Created {count} demo assessments with risk results.")
