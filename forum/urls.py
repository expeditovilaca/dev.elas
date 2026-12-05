from django.urls import path
from . import views

urlpatterns = [
    path('', views.forum_lista, name='forum_lista'),
    path('topico/<int:post_id>/', views.forum_detalhe, name='forum_detalhe'),
    path('topico/<int:post_id>/deletar/', views.deletar_post, name='deletar_post'),
    path('comentario/<int:comentario_id>/deletar/', views.deletar_comentario, name='deletar_comentario'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('gerenciar/', views.painel_adm, name='painel_adm'),

    path('gerenciar/personalidade/nova/', views.adm_salvar_personalidade, name='adm_nova_personalidade'),
    path('gerenciar/personalidade/<int:pers_id>/editar/', views.adm_salvar_personalidade, name='adm_editar_personalidade'),
    path('gerenciar/personalidade/<int:pers_id>/deletar/', views.adm_deletar_personalidade, name='adm_deletar_personalidade'),

    path('gerenciar/pioneira/nova/', views.adm_salvar_pioneira, name='adm_nova_pioneira'),
    path('gerenciar/pioneira/<int:pion_id>/editar/', views.adm_salvar_pioneira, name='adm_editar_pioneira'),
    path('gerenciar/pioneira/<int:pion_id>/deletar/', views.adm_deletar_pioneira, name='adm_deletar_pioneira'),
]   