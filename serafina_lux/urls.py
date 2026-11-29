from django.urls import path, re_path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("info", views.info, name="info"),
    path("log", views.log_view, name="log"),
    path("istoric", views.istoric, name="istoric"),
    path("despre", views.despre, name="despre"),
    
    # Adaugă rutele lipsă folosite în meniu (dirijate spre pagina "în lucru"):
    path("produse", views.in_lucru_view, name="produse"),
    path("blog", views.in_lucru_view, name="blog"),
    path("servicii", views.in_lucru_view, name="servicii"),
    path("cos_virtual", views.in_lucru_view, name="cos_virtual"),
    path("contact", views.in_lucru_view, name="contact"),
    
    # Rută cu re_path pentru ID-ul de accesare
    re_path(r'^accesare(?P<id>\d+)$', views.detaliu_accesare_id, name="detaliu_accesare"),
    path("in-lucru/", views.in_lucru_view, name="in_lucru"),
]