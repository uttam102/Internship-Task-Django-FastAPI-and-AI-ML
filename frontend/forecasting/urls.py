"""
====================================================================
TASK 7 (Config) — Django URL Routing (frontend/forecasting/urls.py)
====================================================================
"""

from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]
