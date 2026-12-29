from django.urls import path
from . import views
urlpatterns = [
    path('', views.offers_public, name='offers_public_root'),
    path('<slug:slug>/', views.offer_detail, name='offer_detail_root'),
]
