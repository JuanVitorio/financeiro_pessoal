from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('nova/', views.transacao_criar, name='transacao_criar'),
    path('<int:pk>/editar/', views.transacao_editar, name='transacao_editar'),
    path('<int:pk>/excluir/', views.transacao_excluir, name='transacao_excluir'),
    path('relatorio/', views.relatorio_mensal, name='relatorio_mensal'),
    path('historico/', views.historico_anual, name='historico_anual'),
]
