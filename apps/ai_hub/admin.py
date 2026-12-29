from django.contrib import admin
from .models import AIProviderConfig, AITaskLog, AIInsight
admin.site.register(AIProviderConfig)
admin.site.register(AITaskLog)
admin.site.register(AIInsight)
