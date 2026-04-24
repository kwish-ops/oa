from django.urls import path
from . import views

app_name = "organization"

urlpatterns = [
    path("org-chart/", views.org_chart, name="org_chart"),
]
