import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cimetox.settings')
django.setup()

from django.contrib.auth.models import User

# Alterar as credenciais do usuário
try:
    # Encontrar o usuário Admin
    user = User.objects.get(username='Admin')
    
    # Novo usuário com letra maiúscula
    novo_usuario = 'Administrador'
    nova_senha = 'Admin@2024'
    
    # Verificar se o novo usuário já existe
    if not User.objects.filter(username=novo_usuario).exists():
        user.username = novo_usuario
        user.set_password(nova_senha)
        user.save()
        print(f"✅ Usuário alterado com sucesso!")
        print(f"Novo usuário: {novo_usuario}")
        print(f"Nova senha: {nova_senha}")
    else:
        print(f"❌ Erro: O usuário '{novo_usuario}' já existe!")
        
except User.DoesNotExist:
    print("❌ Erro: Usuário 'Admin' não encontrado!")
    print("Usuários disponíveis:")
    for user in User.objects.all():
        print(f"  - {user.username}")
except Exception as e:
    print(f"❌ Erro ao alterar credenciais: {e}")
