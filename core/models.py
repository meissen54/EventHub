
# core/models.py

from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    location = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField(default=30)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="organized_events"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Formation(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    duration = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField(default=20)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    trainer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_formations"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Registration(models.Model):

    STATUS_CHOICES = [
        ("confirmed", "Confirmée"),
        ("cancelled", "Annulée"),
    ]

    participant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="event_registrations"
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="confirmed"
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["participant", "event"],
                name="unique_event_registration"
            )
        ]




class Profile(models.Model):

    ROLE_CHOICES = [
        ('participant', 'Participant'),
        ('organizer', 'Organisateur'),
        ('trainer', 'Formateur'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='participant'
    )

    # Nouvelles informations personnelles
    photo = models.ImageField(
        upload_to='profile_photos/',
        blank=True,
        null=True
    )

    phone = models.CharField(
        max_length=20,
        blank=True
    )

    address = models.CharField(
        max_length=255,
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class Enrollment(models.Model):

    STATUS_CHOICES = [
        ("confirmed", "Confirmée"),
        ("cancelled", "Annulée"),
    ]

    participant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="formation_enrollments"
    )

    formation = models.ForeignKey(
        Formation,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="confirmed"
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["participant", "formation"],
                name="unique_formation_enrollment"
            )
        ]
