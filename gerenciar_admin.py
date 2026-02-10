# -*- coding: utf-8 -*-
import os
import sys
import django

# Configurar encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cimetox.settings')
django.setup()

from django.contrib.auth.models import User

# Credenciais com letras maiúsculas
novo_usuario_admin = 'Administrador'
nova_senha_admin = 'SenhaSegura@123'

try:
    # 1. Resetar senha do usuário Admin existente
    usuarios_existentes = User.objects.filter(username__iexact='admin')
    
    if usuarios_existentes.exists():
        user_admin = usuarios_existentes.first()
        user_admin.set_password(nova_senha_admin)
        user_admin.save()
        print("[OK] Senha do usuario '{}' foi resetada!".format(user_admin.username))
        print("    Nova senha: {}".format(nova_senha_admin))
    else:
        print("[INFO] Usuario 'admin' nao encontrado.")
    
    # 2. Criar novo super admin
    if not User.objects.filter(username=novo_usuario_admin).exists():
        novo_admin = User.objects.create_superuser(
            username=novo_usuario_admin,
            email='admin@sidtip.com',
            password=nova_senha_admin
        )
        print("\n[OK] Super Admin criado com sucesso!")
        print("    Usuario: {}".format(novo_usuario_admin))
        print("    Senha: {}".format(nova_senha_admin))
        print("    Email: admin@sidtip.com")
        print("    Super Admin: Sim")
    else:
        print("\n[INFO] Usuario '{}' ja existe!".format(novo_usuario_admin))
        user = User.objects.get(username=novo_usuario_admin)
        user.set_password(nova_senha_admin)
        user.is_superuser = True
        user.is_staff = True
        user.save()
        print("[OK] Usuario '{}' atualizado para Super Admin!".format(novo_usuario_admin))
        print("    Nova senha: {}".format(nova_senha_admin))
    
    # 3. Listar todos os usuários
    print("\n" + "="*50)
    print("USUARIOS DO SISTEMA:")
    print("="*50)
    for user in User.objects.all():
        status = "[ADMIN]" if user.is_superuser else "[USER]"
        print("{} - {} ({})".format(status, user.username, user.email))
    
except Exception as e:
    print("[ERRO] Erro ao gerenciar admin: {}".format(e))
    import traceback
    traceback.print_exc()
