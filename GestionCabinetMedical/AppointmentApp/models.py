from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    doctor = models.ForeignKey(
        "AccountApp.Doctor", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="Médecin",
    )
    patient = models.ForeignKey(
        "AccountApp.Patient", on_delete=models.CASCADE,
        related_name="appointments", verbose_name="Patient",
    )
    appointment_date = models.DateTimeField("Date du rendez-vous")
    duration_minutes = models.PositiveIntegerField("Durée (minutes)", default=30)
    status = models.CharField(
        "Statut", max_length=10, choices=Status.choices, default=Status.PENDING
    )
    reason = models.TextField("Motif")
    prescription = models.FileField(
        "Ordonnance (PDF)",
        upload_to="prescriptions/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
            )
        ]

    def clean(self):
        super().clean()
        if self.appointment_date is None:
            return
        # Règle appliquée à la création ou si la date est modifiée
        date_changed = True
        if self.pk:
            old = (
                Appointment.objects.filter(pk=self.pk)
                .values_list("appointment_date", flat=True)
                .first()
            )
            date_changed = old != self.appointment_date
        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError(
                {"appointment_date": "La date du rendez-vous doit être postérieure à maintenant."}
            )

    def __str__(self):
        date = timezone.localtime(self.appointment_date).strftime("%d/%m/%Y %H:%M")
        return f"{self.patient} - {self.doctor} - {date}"
