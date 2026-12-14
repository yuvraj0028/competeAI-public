from django.db import models

class WaitlistEntry(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        INVITED = 'invited', 'Invited'

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150, blank=True)
    organization_name = models.CharField(max_length=255)
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "waitlist_entries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.email} ({self.organization_name})"
