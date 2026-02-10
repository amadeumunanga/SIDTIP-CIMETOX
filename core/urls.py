from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_redirect, name='index_redirect'),
    path('painel/', views.painel_principal, name='painel_principal'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('inscricao/<int:curso_id>/', views.inscricao_create, name='inscricao_create'),
    path('inscricao/<int:inscricao_id>/pdf/', views.gerar_pdf_inscricao, name='gerar_pdf_inscricao'),
    path('minha-conta/', views.minha_conta, name='minha_conta'),
    path('pagamento/', views.pagamento_subscription, name='pagamento_subscription'),
    
    # URLs para Gestão de Cursos
    path('cursos/', views.listar_cursos, name='listar_cursos'),
    path('cursos/novo/', views.criar_curso, name='criar_curso'),
    path('cursos/<int:curso_id>/', views.detalhe_curso, name='detalhe_curso'),
    path('cursos/<int:curso_id>/editar/', views.editar_curso, name='editar_curso'),
    path('cursos/<int:curso_id>/deletar/', views.deletar_curso, name='deletar_curso'),
    
    # URLs para Gestão de Utilizadores
    path('utilizadores/', views.listar_utilizadores, name='listar_utilizadores'),
    path('utilizadores/novo/', views.criar_utilizador, name='criar_utilizador'),
    path('utilizadores/<int:user_id>/editar/', views.editar_utilizador, name='editar_utilizador'),
    path('utilizadores/<int:user_id>/deletar/', views.deletar_utilizador, name='deletar_utilizador'),
    path('utilizadores/<int:user_id>/permissoes/', views.gestao_permissoes, name='gestao_permissoes'),
    # URLs para Anos Académicos
    path('anos-academicos/', views.ano_academico_lista, name='ano_academico_lista'),
    path('anos-academicos/novo/', views.ano_academico_create, name='ano_academico_create'),
    path('anos-academicos/<int:pk>/editar/', views.ano_academico_edit, name='ano_academico_edit'),
    
    # URLs para Praguicidas
    path('praguicida/', views.substancia_menu, name='substancia_menu'),
    path('praguicida/lista/', views.substancia_lista, name='substancia_lista'),
    path('praguicida/novo/', views.substancia_create, name='substancia_create'),
    path('praguicida/grupo/lista/', views.grupo_toxicologico_lista, name='grupo_toxicologico_lista'),
    path('praguicida/grupo/novo/', views.grupo_toxicologico_create, name='grupo_toxicologico_create'),
    path('praguicida/grupo/<int:pk>/pdf/', views.grupo_toxicologico_pdf, name='grupo_toxicologico_pdf'),
    path('praguicida/<int:pk>/pdf/', views.substancia_pdf, name='substancia_pdf'),
    path('praguicida/grupo/<int:pk>/', views.grupo_toxicologico_detail, name='grupo_toxicologico_detail'),
    path('praguicida/<int:pk>/editar/', views.substancia_edit, name='substancia_edit'),
    path('praguicida/<int:pk>/eliminar/', views.substancia_delete, name='substancia_delete'),
    
    # URLs para Categorias Toxicológicas
    path('categorias/', views.categoria_lista, name='categoria_lista'),
    path('categorias/novo/', views.categoria_create, name='categoria_create'),
    path('categorias/<int:categoria_id>/editar/', views.categoria_edit, name='categoria_edit'),
    path('categorias/<int:categoria_id>/deletar/', views.categoria_delete, name='categoria_delete'),
    
    # URLs para Produtos
    path('produtos/', views.produto_lista, name='produto_lista'),
    path('produtos/novo/', views.produto_create, name='produto_create'),
]
