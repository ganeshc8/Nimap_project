from django.db import models
from django.contrib.auth.models import User


class Client(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True, null=True)   # 👈 optional
    company = models.CharField(max_length=150, blank=True, null=True)

    # audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="clients"
    )

    def __str__(self):
        return self.name



class Project(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="projects")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    users = models.ManyToManyField(User, related_name="projects")

    # audit fields (required by the mail examples)
    created_at = models.DateTimeField(auto_now_add=True)      # NEW
    updated_at = models.DateTimeField(auto_now=True)          # NEW
    created_by = models.ForeignKey(                           # NEW
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_projects"
    )

    def __str__(self):
        return f"{self.name} ({self.client.name})"
