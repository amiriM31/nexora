from django.urls import path
from . import views
urlpatterns = [
    path('', views.index, name='affiliates_index'),
    path('offers/', views.offers_public, name='offers_public'),
    path('offers/<slug:slug>/', views.offer_detail, name='offer_detail'),
]
