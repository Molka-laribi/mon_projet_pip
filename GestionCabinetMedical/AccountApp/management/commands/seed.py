from datetime import timedelta

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty, User
from AppointmentApp.models import Appointment


class Command(BaseCommand):
    help = "Remplit la base avec des données de test (5 spécialités, 5 médecins, 5 patients, 10 RDV)."

    def handle(self, *args, **options):
        if Doctor.objects.exists():
            self.stdout.write("Données déjà présentes : rien à faire.")
            return

        specs = [Specialty.objects.create(name=n) for n in
                 ["Cardiologie", "Dermatologie", "Pédiatrie", "Neurologie", "Ophtalmologie"]]

        doctors = []
        for i, (ln, fn) in enumerate([("Ben Salah", "Ahmed"), ("Trabelsi", "Sonia"),
                                      ("Gharbi", "Karim"), ("Mansour", "Leila"),
                                      ("Jlassi", "Walid")]):
            d = Doctor(username=f"dr{i+1}", last_name=ln, first_name=fn,
                       email=f"dr{i+1}@cabinet.tn", license_number=f"{100001+i}",
                       phone=f"2000000{i}")
            d.set_password("Medecin123!")
            d.save()
            d.specialties.add(specs[i])
            doctors.append(d)

        patients = []
        for i, (ln, fn) in enumerate([("Laribi", "Molka"), ("Hamdi", "Yassine"),
                                      ("Bouazizi", "Nour"), ("Ferchichi", "Amine"),
                                      ("Saidi", "Ines")]):
            p = Patient(username=f"patient{i+1}", last_name=ln, first_name=fn,
                        email=f"patient{i+1}@mail.tn", national_id=f"0987654{i}",
                        phone=f"9800000{i}", birth_date=f"199{i}-05-1{i}")
            p.set_password("Patient123!")
            p.save()
            patients.append(p)

        base = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1)
        statuses = [Appointment.Status.PENDING, Appointment.Status.CONFIRMED,
                    Appointment.Status.CANCELLED]
        for i in range(10):
            Appointment.objects.create(
                doctor=doctors[i % 5], patient=patients[(i * 2) % 5],
                appointment_date=base + timedelta(days=i, hours=i % 4),
                status=statuses[i % 3], reason=f"Consultation n°{i+1}",
            )

        group, _ = Group.objects.get_or_create(name="Secrétaires")
        perms = Permission.objects.filter(codename__in=[
            "view_appointment", "add_appointment", "change_appointment",
            "view_doctor", "view_patient", "view_specialty"])
        group.permissions.set(perms)
        sec = User.objects.create_user("secretaire1", password="Secret123!", is_staff=True)
        sec.groups.add(group)

        self.stdout.write(self.style.SUCCESS("Données de test créées."))
