from django.urls import path

from . import views

urlpatterns = [
    path("paineis/", views.consulta_paineis),
    path("paineis/novo/", views.pagina_inclusao_painel),
    path("paineis/exportar/", views.exportar_paineis),
    path("paineis/<str:numero_serie>/", views.detalhe_painel),
    path("paineis/<str:numero_serie>/editar/", views.edicao_painel),
    path("paineis/<str:numero_serie>/situacao/", views.situacao_painel),
    path("paineis/<str:numero_serie>/excluir/", views.exclusao_painel),
]
