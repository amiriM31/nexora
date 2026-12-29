from django.conf import settings
from django.db import models

class AIProviderConfig(models.Model):
    provider = models.CharField(max_length=50)  # openai/gemini/local
    api_key_encrypted = models.TextField(blank=True)
    model = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

class AITaskLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    task_type = models.CharField(max_length=50)  # import/copy/fraud/insight/chat
    input = models.JSONField(default=dict, blank=True)
    output = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, default='ok')
    tokens_cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

class AIInsight(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ai_insights')
    period = models.DateField()
    summary_text = models.TextField(blank=True)
    metrics = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
