# Documentação do Sistema CIMETOX

## 1. Visão Geral
O sistema **CIMETOX** é uma plataforma de gestão acadêmica desenvolvida em Django para facilitar a administração de inscrições, documentos e processos acadêmicos de uma instituição de ensino.

## 2. Estrutura do Projeto
- **cimetox/**: Configurações centrais do Django (settings, urls, wsgi).
- **core/**: Aplicativo principal contendo a lógica de negócio, modelos (inscritos, escolas, etc.), views e templates.
- **media/**: Armazenamento de arquivos enviados pelos usuários (fotos, comprovantes).
- **staticfiles/**: Arquivos estáticos coletados para produção.
- **db.sqlite3**: Banco de dados relacional leve.
- **manage.py**: Utilitário de linha de comando para tarefas administrativas.

## 3. Configurações Principais
- **Banco de Dados**: SQLite3 (armazenado localmente).
- **Segurança**: DEBUG está ativo para desenvolvimento, mas configurado para aceitar conexões de qualquer host (`ALLOWED_HOSTS = ['*']`).
- **Arquivos**: Configurado para servir arquivos estáticos e de mídia.

---

## 4. Gestão de Permissões e Acessos

O sistema utiliza um modelo de permissões granulares, permitindo controle total sobre as ações de cada utilizador sem depender de cargos fixos.

### Permissões Disponíveis:
- **Gerir Praguicidas:** Criar, editar e remover substâncias.
- **Gerir Protocolos:** Gerenciar grupos toxicológicos e condutas clínicas.
- **Gerir Usuários:** Controle total de acessos e atribuição de permissões.
- **Gerir Documentos:** Upload e organização de laudos e arquivos PDF.
- **Visualizar Relatórios:** Acesso a consultas e visualização de dados.

### Como atribuir permissões:
1. Acesse o menu **UTILIZADOR** no painel principal.
2. Na lista de utilizadores, identifique o ícone de **Escudo Azul** na coluna de ações.
3. Clique no ícone para abrir a tela de gestão de permissões.
4. Marque as funcionalidades desejadas para o utilizador e clique em **Salvar Alterações**.

## 5. Guia de Instalação em PC Local (Uso Offline)

Siga este passo a passo para instalar o sistema em um computador da sua escola e permitir que outros computadores o acessem via rede local.

### Passo 1: Preparação do Ambiente
No computador que servirá como o "servidor" local:
1. Instale o **Python 3.11** (ou superior) baixando de [python.org](https://www.python.org/).
   - **IMPORTANTE**: Durante a instalação, marque a caixa **"Add Python to PATH"**.
2. Baixe os arquivos do projeto para uma pasta (ex: `C:\CIMETOX`).

### Passo 2: Instalação das Dependências
Abra o Prompt de Comando (CMD) ou PowerShell na pasta do projeto e execute:
```bash
pip install django gunicorn pillow pytesseract reportlab
```

### Passo 3: Descobrir o IP do Computador
Para que outros acessem, você precisa do IP local deste computador:
1. No CMD, digite: `ipconfig`
2. Procure por "Endereço IPv4" (exemplo: `192.168.1.15`). Anote este número.

### Passo 4: Executar o Sistema na Rede
Para iniciar o sistema de modo que outros computadores o vejam, execute o seguinte comando no CMD dentro da pasta do projeto:
```bash
python manage.py runserver 0.0.0.0:8000
```
*(O `0.0.0.0` diz ao Django para aceitar conexões de qualquer computador da rede local).*

### Passo 5: Acesso de Outros Computadores
Em qualquer outro computador conectado ao mesmo Wi-Fi ou cabo de rede da escola:
1. Abra o navegador.
2. Digite o IP que você anotou seguido de `:8000`.
   - Exemplo: `http://192.168.1.15:8000`

### Observações:
- O ficheiro `manage.py` deve permanecer na raiz da pasta do projeto para que os comandos funcionem corretamente.
- Se houver erro de acesso, verifique se o **Firewall do Windows** está permitindo conexões na porta 8000.
