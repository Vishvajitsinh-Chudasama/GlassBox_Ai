from django.db import models


class UserDetail(models.Model):
    """Model to store user health information and details"""
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.IntegerField()
    gender = models.CharField(
        max_length=10,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ]
    )
    medical_history = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    current_medications = models.TextField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "User Details"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class HealthInteraction(models.Model):
    """Model to store user input queries and AI-generated responses"""
    
    user = models.ForeignKey(UserDetail, on_delete=models.CASCADE, related_name='interactions')
    user_input = models.TextField(help_text="User's health query or concern")
    intent = models.CharField(
        max_length=20,
        choices=[
            ('emergency', 'Emergency'),
            ('restricted', 'Restricted'),
            ('general', 'General'),
        ],
        default='general'
    )
    raw_response = models.TextField(help_text="Raw response from LLM")
    final_response = models.TextField(help_text="Final governance-approved response")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Health Interactions"

    def __str__(self):
        return f"{self.user.first_name} - {self.intent} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
