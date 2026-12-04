from django.urls import path

from . import views

urlpatterns = [
    path("paineis/", views.consulta_paineis),
    path("paineis/novo/", views.pagina_inclusao_painel),
    path("paineis/<str:numero_serie>/", views.detalhe_painel),
]
