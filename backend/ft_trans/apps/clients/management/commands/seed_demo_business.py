from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction

from apps.clients.models import Client


DEMO_EMPLOYEES = (
    ("Laila", "Bennani"),
    ("Youssef", "El Fassi"),
    ("Salma", "Idrissi"),
)

DEMO_CLIENTS = (
    ("Amal", "Bennani", "amal.bennani", "+212600000101", "DL-DEMO-001", "LC-DEMO-001", None),
    ("Youssef", "El Fassi", "youssef.elfassi", "+212600000102", "DL-DEMO-002", None, "PP-DEMO-002"),
    ("Salma", "Idrissi", "salma.idrissi", "+212600000103", "DL-DEMO-003", "LC-DEMO-003", None),
    ("Omar", "Tazi", "omar.tazi", "+212600000104", "DL-DEMO-004", None, "PP-DEMO-004"),
    ("Nadia", "Alaoui", "nadia.alaoui", "+212600000105", "DL-DEMO-005", "LC-DEMO-005", None),
    ("Karim", "Berrada", "karim.berrada", "+212600000106", "DL-DEMO-006", None, "PP-DEMO-006"),
    ("Lina", "Mansouri", "lina.mansouri", "+212600000107", "DL-DEMO-007", "LC-DEMO-007", None),
    ("Mehdi", "Fikri", "mehdi.fikri", "+212600000108", "DL-DEMO-008", None, "PP-DEMO-008"),
    ("Sara", "Chraibi", "sara.chraibi", "+212600000109", "DL-DEMO-009", "LC-DEMO-009", None),
    ("Anas", "Kettani", "anas.kettani", "+212600000110", "DL-DEMO-010", None, "PP-DEMO-010"),
)


class Command(BaseCommand):
    help = "Create a demo owner, employees, and fake client records for local testing."

    def add_arguments(self, parser):
        parser.add_argument("--owner-email", required=True)

    def handle(self, *args, **options):
        owner_email = options["owner_email"].strip().lower()
        try:
            validate_email(owner_email)
        except ValidationError as exc:
            raise CommandError("Enter a valid owner email address.") from exc

        User = get_user_model()
        employee_emails = [
            f"{owner_email.rsplit('@', 1)[0]}+employee{index}@{owner_email.rsplit('@', 1)[1]}"
            for index in range(1, len(DEMO_EMPLOYEES) + 1)
        ]
        try:
            owner = User.objects.get(email__iexact=owner_email)
        except User.DoesNotExist:
            owner = None

        if owner and (not owner.is_staff or owner.boss_id is not None):
            raise CommandError(
                f"{owner_email!r} already belongs to a non-owner account; choose another email."
            )

        existing_employees = {}
        for employee_email in employee_emails:
            try:
                employee = User.objects.get(email__iexact=employee_email)
            except User.DoesNotExist:
                continue
            if owner is None or employee.boss_id != owner.id:
                raise CommandError(
                    f"{employee_email!r} is already used by another account; "
                    "choose another owner email."
                )
            existing_employees[employee_email] = employee

        owner_created = owner is None
        employees_to_create = [
            (email, names)
            for email, names in zip(employee_emails, DEMO_EMPLOYEES)
            if email not in existing_employees
        ]
        if owner_created or employees_to_create:
            password = getpass("Password for new demo accounts: ")
            confirmation = getpass("Confirm password: ")
            if password != confirmation:
                raise CommandError("The passwords did not match.")
            if not password:
                raise CommandError("The password cannot be empty.")
            password_user = owner or User(
                username=owner_email,
                email=owner_email,
                first_name="Demo",
                last_name="Owner",
            )
            try:
                validate_password(password, user=password_user)
            except ValidationError as exc:
                raise CommandError(" ".join(exc.messages)) from exc

        with transaction.atomic():
            if owner_created:
                owner = User.objects.create_user(
                    username=owner_email,
                    email=owner_email,
                    first_name="Demo",
                    last_name="Owner",
                    password=password,
                    is_staff=True,
                )

            employees_created = 0
            for employee_email, (first_name, last_name) in employees_to_create:
                User.objects.create_user(
                    username=employee_email,
                    email=employee_email,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    boss=owner,
                )
                employees_created += 1

            clients_created = 0
            for first_name, last_name, email_prefix, phone, licence, lacart, passport in DEMO_CLIENTS:
                _, created = Client.objects.get_or_create(
                    owner=owner,
                    email=f"{email_prefix}@example.test",
                    defaults={
                        "first_name": first_name,
                        "last_name": last_name,
                        "phone": phone,
                        "driver_licence": licence,
                        "lacart": lacart,
                        "passport": passport,
                    },
                )
                clients_created += int(created)

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo owner: {owner_email}; "
                f"employees created: {employees_created}; "
                f"clients created: {clients_created}."
            )
        )
        if owner_created:
            self.stdout.write(f"New owner and employees share the password you entered.")
        elif employees_created:
            self.stdout.write("New employees use the password you entered; the owner's password is unchanged.")
