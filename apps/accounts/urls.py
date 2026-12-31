from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='accounts_index'),
    path('setup-admin/', views.setup_admin, name='setup_admin'),
]
