import os
from datetime import date
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from django.contrib.auth.models import User
from .models import (
    Curso, Inscricao, ConfiguracaoEscola, Escola, AnoAcademico, Notificacao, 
    PerfilUsuario, Subscricao, PagamentoSubscricao, RecuperacaoSenha, Documento, 
    Semestre, Slideshow, Produto, Substancia, CategoriaToxicologica, BackupConfig,
    GrupoToxicologico
)

@login_required
def grupo_toxicologico_create(request):
    if request.method == 'POST':
        nome_grupo = request.POST.get('nome_grupo')
        caracteristicas_gerais = request.POST.get('caracteristicas_gerais')
        oxicocinetica = request.POST.get('oxicocinetica')
        toxicodinamica = request.POST.get('toxicodinamica')
        quadro_clinico = request.POST.get('quadro_clinico')
        diagnostico = request.POST.get('diagnostico')
        antidotos = request.POST.get('antidotos')
        tratamento = request.POST.get('tratamento')
        medidas_especificas = request.POST.get('medidas_especificas')
        medidas_ordem_geral = request.POST.get('medidas_ordem_geral')
        protocolo_geral_tratamento = request.POST.get('protocolo_geral_tratamento')
        referencias = request.POST.get('referencias')
        
        GrupoToxicologico.objects.create(
            nome_grupo=nome_grupo,
            caracteristicas_gerais=caracteristicas_gerais,
            oxicocinetica=oxicocinetica,
            toxicodinamica=toxicodinamica,
            quadro_clinico=quadro_clinico,
            diagnostico=diagnostico,
            antidotos=antidotos,
            tratamento=tratamento,
            medidas_especificas=medidas_especificas,
            medidas_ordem_geral=medidas_ordem_geral,
            protocolo_geral_tratamento=protocolo_geral_tratamento,
            referencias=referencias
        )
        messages.success(request, f'Grupo Toxicológico registrado com sucesso!')
        return redirect('grupo_toxicologico_lista')
    return render(request, 'core/grupo_toxicologico_form.html')

@login_required
def grupo_toxicologico_lista(request):
    grupos = GrupoToxicologico.objects.all()
    return render(request, 'core/grupo_toxicologico_lista.html', {'grupos': grupos})

@login_required
def grupo_toxicologico_detail(request, pk):
    grupo = get_object_or_404(GrupoToxicologico, pk=pk)
    return render(request, 'core/grupo_toxicologico_detail.html', {'grupo': grupo})

@login_required
def grupo_toxicologico_edit(request, pk):
    grupo = get_object_or_404(GrupoToxicologico, pk=pk)
    if request.method == 'POST':
        grupo.nome_grupo = request.POST.get('nome_grupo')
        grupo.caracteristicas_gerais = request.POST.get('caracteristicas_gerais')
        grupo.oxicocinetica = request.POST.get('oxicocinetica')
        grupo.toxicodinamica = request.POST.get('toxicodinamica')
        grupo.quadro_clinico = request.POST.get('quadro_clinico')
        grupo.diagnostico = request.POST.get('diagnostico')
        grupo.antidotos = request.POST.get('antidotos')
        grupo.tratamento = request.POST.get('tratamento')
        grupo.medidas_especificas = request.POST.get('medidas_especificas')
        grupo.medidas_ordem_geral = request.POST.get('medidas_ordem_geral')
        grupo.protocolo_geral_tratamento = request.POST.get('protocolo_geral_tratamento')
        grupo.referencias = request.POST.get('referencias')
        grupo.save()
        messages.success(request, f'Grupo Toxicológico "{grupo.nome_grupo}" atualizado com sucesso!')
        return redirect('grupo_toxicologico_lista')
    return render(request, 'core/grupo_toxicologico_form.html', {'grupo': grupo, 'is_edit': True})

@login_required
def grupo_toxicologico_delete(request, pk):
    grupo = get_object_or_404(GrupoToxicologico, pk=pk)
    nome = grupo.nome_grupo
    grupo.delete()
    messages.success(request, f'Grupo Toxicológico "{nome}" removido com sucesso!')
    return redirect('grupo_toxicologico_lista')

@login_required
def grupo_toxicologico_pdf(request, pk):
    grupo = get_object_or_404(GrupoToxicologico, pk=pk)
    config = ConfiguracaoEscola.objects.first()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4, 
        rightMargin=2*cm, 
        leftMargin=2*cm, 
        topMargin=2*cm, 
        bottomMargin=2*cm
    )
    story = []
    styles = getSampleStyleSheet()
    
    # Estilos customizados
    title_style = ParagraphStyle(
        'ProtocolTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor='#1a1a1a',
        spaceAfter=5,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'ProtocolSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor='#0d6efd',
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    section_title_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#0d6efd',
        spaceBefore=15,
        spaceAfter=10,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'ProtocolBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor='#333333',
        alignment=TA_JUSTIFY,
        leading=14
    )

    alert_style = ParagraphStyle(
        'AlertStyle',
        parent=body_style,
        textColor='#dc3545',
        fontName='Helvetica-Bold',
        alignment=TA_JUSTIFY
    )
    
    # Logotipo Dinâmico
    logo_path = None
    if config and config.logo:
        logo_path = config.logo.path
    
    if not logo_path or not os.path.exists(logo_path):
        # Fallback para o logo estático se o dinâmico não existir
        logo_path = os.path.join(settings.BASE_DIR, 'core', 'static', 'core', 'images', 'siga-logo.png')
    
    if os.path.exists(logo_path):
        try:
            img = Image(logo_path, width=4*cm, height=2*cm)
            img.hAlign = 'CENTER'
            story.append(img)
            story.append(Spacer(1, 0.3*cm))
        except:
            pass
    
    # Cabeçalho
    story.append(Paragraph("CIMETOX - PROTOCOLO TÉCNICO", subtitle_style))
    story.append(Paragraph(grupo.nome_grupo.upper(), title_style))
    data_formatada = grupo.data_atualizacao.strftime('%d/%m/%Y')
    story.append(Paragraph(f"Última atualização: {data_formatada}", ParagraphStyle('Update', alignment=TA_CENTER, fontSize=9, textColor='#666666')))
    story.append(Spacer(1, 1*cm))
    
    # Conteúdo estruturado
    def add_section(title, content, style=body_style):
        if content:
            story.append(Paragraph(title.upper(), section_title_style))
            story.append(Paragraph(content.replace('\n', '<br/>'), style))
            story.append(Spacer(1, 0.5*cm))

    add_section("01. Características Gerais", grupo.caracteristicas_gerais)
    add_section("02. Toxicocinética", grupo.oxicocinetica)
    add_section("03. Toxicodinâmica", grupo.toxicodinamica)
    add_section("04. Quadro Clínico", grupo.quadro_clinico, alert_style)
    add_section("05. Diagnóstico", grupo.diagnostico)
    add_section("06. Antídotos Prioritários", grupo.antidotos, alert_style)
    add_section("07. Medidas de Ordem Geral", grupo.medidas_ordem_geral)
    add_section("08. Medidas Específicas", grupo.medidas_especificas)
    add_section("09. Protocolo Geral de Tratamento", grupo.protocolo_geral_tratamento, ParagraphStyle('Protocol', parent=body_style, fontName='Helvetica-Bold', textColor='#198754'))
    add_section("10. Referências", grupo.referencias, ParagraphStyle('Refs', parent=body_style, fontSize=9, textColor='#666666'))
    
    doc.build(story)
    
    response = HttpResponse(content_type='application/pdf')
    # Adicionando target="_blank" no link do template para evitar bloqueio de iframe e mantendo inline aqui
    response['Content-Disposition'] = f'inline; filename="protocolo_{grupo.id}.pdf"'
    # Prevenindo sniffing e permitindo visualização em navegadores modernos
    response['X-Content-Type-Options'] = 'nosniff'
    response.write(buffer.getvalue())
    buffer.close()
    return response

@login_required
def substancia_pdf(request, pk):
    substancia = get_object_or_404(Substancia, pk=pk)
    grupo = substancia.grupo_toxicologico
    config = ConfiguracaoEscola.objects.first()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4, 
        rightMargin=2*cm, 
        leftMargin=2*cm, 
        topMargin=2*cm, 
        bottomMargin=2*cm
    )
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'ProtocolTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#1a1a1a',
        spaceAfter=5,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'ProtocolSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor='#0d6efd',
        spaceAfter=15,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    section_title_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=13,
        textColor='#1e3a8a',
        spaceBefore=10,
        spaceAfter=5,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'ProtocolBody',
        parent=styles['Normal'],
        fontSize=10,
        textColor='#333333',
        alignment=TA_JUSTIFY,
        leading=12
    )

    alert_style = ParagraphStyle(
        'AlertStyle',
        parent=body_style,
        textColor='#dc3545',
        fontName='Helvetica-Bold'
    )

    # Logo logic (reusing pattern from grupo_toxicologico_pdf)
    logo_path = None
    if config and config.logo:
        logo_path = config.logo.path
    if not logo_path or not os.path.exists(logo_path):
        logo_path = os.path.join(settings.BASE_DIR, 'core', 'static', 'core', 'images', 'siga-logo.png')
    
    if os.path.exists(logo_path):
        try:
            img = Image(logo_path, width=3*cm, height=1.5*cm)
            img.hAlign = 'CENTER'
            story.append(img)
        except: pass

    story.append(Paragraph("CIMETOX - FICHA TÉCNICA DO PRAGUICIDA", subtitle_style))
    story.append(Paragraph(substancia.nome_comercial.upper(), title_style))
    story.append(Spacer(1, 0.5*cm))

    # Dados do Praguicida
    story.append(Paragraph("DADOS DA SUBSTÂNCIA", section_title_style))
    data = [
        f"<b>Princípio Ativo:</b> {substancia.principio_ativo}",
        f"<b>Tipo:</b> {substancia.get_tipo_display()}",
        f"<b>Concentração:</b> {substancia.concentracao or 'N/A'}",
        f"<b>Formulação:</b> {substancia.formulacao or 'N/A'}",
        f"<b>Norma/Categoria:</b> {substancia.categoria_toxicologica.base_normativa if substancia.categoria_toxicologica else 'OMS'}"
    ]
    for line in data:
        story.append(Paragraph(line, body_style))
    
    if substancia.caracteristicas:
        story.append(Paragraph("CARACTERÍSTICAS TÉCNICAS", section_title_style))
        story.append(Paragraph(substancia.caracteristicas.replace('\n', '<br/>'), body_style))

    # Dados do Protocolo (se existir)
    if grupo:
        story.append(Spacer(1, 1*cm))
        story.append(Paragraph(f"PROTOCOLO CLÍNICO: {grupo.nome_grupo.upper()}", title_style))
        
        sections = [
            ("Toxicocinética", grupo.oxicocinetica),
            ("Toxicodinâmica", grupo.toxicodinamica),
            ("Quadro Clínico", grupo.quadro_clinico),
            ("Diagnóstico", grupo.diagnostico),
            ("Antídotos", grupo.antidotos),
            ("Tratamento", grupo.tratamento),
        ]
        
        for title, content in sections:
            if content:
                story.append(Paragraph(title, section_title_style))
                style = alert_style if title in ["Quadro Clínico", "Antídotos"] else body_style
                story.append(Paragraph(content.replace('\n', '<br/>'), style))

    doc.build(story)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="praguicida_{substancia.id}.pdf"'
    response.write(buffer.getvalue())
    buffer.close()
    return response

def processar_aprovacoes_curso(curso_id):
    curso = Curso.objects.get(id=curso_id)
    inscricoes_com_nota = curso.inscricoes.filter(nota_teste__isnull=False, nota_teste__gte=curso.nota_minima).order_by('-nota_teste')
    
    for inscricao in curso.inscricoes.all():
        inscricao.aprovado = False
        inscricao.save()
    
    vagas_disponiveis = curso.vagas
    for i, inscricao in enumerate(inscricoes_com_nota):
        if i < vagas_disponiveis:
            inscricao.aprovado = True
            inscricao.data_resultado = timezone.now()
            inscricao.save()

def admin_only(view_func):
    def wrapper(request, *args, **kwargs):
        if hasattr(request.user, 'perfil') and request.user.perfil.nivel_acesso == 'admin':
            return view_func(request, *args, **kwargs)
        messages.error(request, "Acesso restrito ao Administrador.")
        return redirect('painel_principal')
    return wrapper

def admin_or_tecnico(view_func):
    def wrapper(request, *args, **kwargs):
        if hasattr(request.user, 'perfil') and request.user.perfil.nivel_acesso in ['admin', 'tecnico']:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Acesso restrito a Administradores e Técnicos.")
        return redirect('painel_principal')
    return wrapper

@login_required
def substancia_menu(request):
    """Menu principal de gestão de praguicidas com cards coloridos"""
    return render(request, 'core/substancia_menu.html')

@login_required
def substancia_lista(request):
    substancias = Substancia.objects.all()
    
    nome_protocolo = request.GET.get('nome_protocolo')
    norma = request.GET.get('norma')
    palavra_chave = request.GET.get('palavra_chave')
    grupo_toxicologico_id = request.GET.get('grupo_toxicologico_id')

    if nome_protocolo:
        # Busca no grupo toxicológico, nome comercial e princípio ativo
        substancias = substancias.filter(
            Q(grupo_toxicologico__nome_grupo__icontains=nome_protocolo) |
            Q(nome_comercial__icontains=nome_protocolo) |
            Q(principio_ativo__icontains=nome_protocolo)
        ).distinct()
    if norma:
        substancias = substancias.filter(
            Q(categoria_toxicologica__base_normativa__icontains=norma) |
            Q(grupo_toxicologico__referencias__icontains=norma)
        )
    if palavra_chave:
        substancias = substancias.filter(
            Q(caracteristicas__icontains=palavra_chave) |
            Q(sindromes__icontains=palavra_chave) |
            Q(conduta__icontains=palavra_chave)
        )
    if grupo_toxicologico_id and grupo_toxicologico_id.isdigit():
        substancias = substancias.filter(grupo_toxicologico_id=int(grupo_toxicologico_id))

    grupos_toxicologicos = GrupoToxicologico.objects.all().order_by('nome_grupo')
    
    # Debug para console para verificar se os grupos estão a ser carregados
    # print(f"DEBUG: Encontrados {grupos_toxicologicos.count()} grupos para o painel")
    
    return render(request, 'core/substancia_lista.html', {
        'substancias': substancias,
        'grupos_toxicologicos': grupos_toxicologicos,
        'filters': {
            'nome_protocolo': nome_protocolo,
            'norma': norma,
            'palavra_chave': palavra_chave,
            'grupo_toxicologico_id': grupo_toxicologico_id,
        }
    })

@login_required
def substancia_create(request):
    categorias = CategoriaToxicologica.objects.all()
    grupos_toxicologicos = GrupoToxicologico.objects.all().order_by('nome_grupo')
    
    # Debug para console para verificar se os grupos estão a ser carregados
    # print(f"DEBUG: Encontrados {grupos_toxicologicos.count()} grupos para o painel")
    if request.method == 'POST':
        nome_comercial = request.POST.get('nome_comercial')
        principio_ativo = request.POST.get('principio_ativo')
        concentracao = request.POST.get('concentracao')
        formulacao = request.POST.get('formulacao')
        caracteristicas = request.POST.get('caracteristicas')
        tipo = request.POST.get('tipo')
        categoria_id = request.POST.get('categoria_toxicologica')
        grupo_id = request.POST.get('grupo_toxicologico')
        classe_oms = request.POST.get('classe_oms')
        sindromes = request.POST.get('sindromes')
        conduta = request.POST.get('conduta')
        anexo_pdf = request.FILES.get('anexo_pdf')
        anexo_imagem = request.FILES.get('anexo_imagem')
        
        # OCR Analysis for anexo_imagem
        ocr_text = ""
        confirmar_ilegivel = request.POST.get('confirmar_ilegivel') == 'true'
        
        if anexo_imagem:
            try:
                # Need to seek(0) in case the file pointer is at the end
                anexo_imagem.seek(0)
                img = PILImage.open(anexo_imagem)
                ocr_text = pytesseract.image_to_string(img).strip()
                
                if not ocr_text and not confirmar_ilegivel:
                    # Se não houver texto e não houver confirmação prévia, retornamos para o form com erro
                    messages.error(request, 'A imagem enviada parece não conter texto legível. Por favor, verifique a qualidade ou confirme que deseja prosseguir mesmo assim.')
                    return render(request, 'core/substancia_form.html', {
                        'categorias': categorias,
                        'grupos_toxicologicos': grupos_toxicologicos,
                        'substancia': request.POST, # Mantém os dados digitados
                        'precisa_confirmar_ocr': True,
                        'is_edit': 'pk' in request.resolver_match.kwargs
                    })
                
                if ocr_text:
                    caracteristicas = f"{caracteristicas}\n\n[Análise OCR da Imagem]:\n{ocr_text}" if caracteristicas else f"[Análise OCR da Imagem]:\n{ocr_text}"
            except Exception as e:
                print(f"Erro no OCR: {e}")
                messages.error(request, 'Ocorreu um erro técnico ao tentar analisar a imagem com OCR.')
        
        categoria = None
        if categoria_id:
            categoria = CategoriaToxicologica.objects.get(id=categoria_id)
        
        grupo = None
        if grupo_id:
            grupo = GrupoToxicologico.objects.get(id=grupo_id)
        
        Substancia.objects.create(
            nome_comercial=nome_comercial,
            principio_ativo=principio_ativo,
            concentracao=concentracao,
            formulacao=formulacao,
            caracteristicas=caracteristicas,
            tipo=tipo,
            categoria_toxicologica=categoria,
            grupo_toxicologico=grupo,
            classe_oms=classe_oms,
            sindromes=sindromes,
            conduta=conduta,
            anexo_pdf=anexo_pdf,
            anexo_imagem=anexo_imagem
        )
        messages.success(request, f'Praguicida "{nome_comercial}" registrado com sucesso!')
        if ocr_text:
            messages.info(request, 'A imagem foi analisada com OCR e o texto extraído foi adicionado às características.')
        return redirect('painel_principal')
    return render(request, 'core/substancia_form.html', {
        'categorias': categorias,
        'grupos_toxicologicos': grupos_toxicologicos
    })

@login_required
def substancia_edit(request, pk):
    substancia = get_object_or_404(Substancia, pk=pk)
    categorias = CategoriaToxicologica.objects.all()
    grupos_toxicologicos = GrupoToxicologico.objects.all().order_by('nome_grupo')
    
    # Debug para console para verificar se os grupos estão a ser carregados
    # print(f"DEBUG: Encontrados {grupos_toxicologicos.count()} grupos para o painel")
    if request.method == 'POST':
        substancia.nome_comercial = request.POST.get('nome_comercial')
        substancia.tipo = request.POST.get('tipo')
        substancia.principio_ativo = request.POST.get('principio_ativo')
        substancia.concentracao = request.POST.get('concentracao')
        substancia.formulacao = request.POST.get('formulacao')
        substancia.categoria_toxicologica_id = request.POST.get('categoria_toxicologica')
        substancia.grupo_toxicologico_id = request.POST.get('grupo_toxicologico')
        substancia.classe_oms = request.POST.get('classe_oms')
        substancia.caracteristicas = request.POST.get('caracteristicas')
        substancia.sindromes = request.POST.get('sindromes')
        substancia.conduta = request.POST.get('conduta')
        
        if request.FILES.get('anexo_pdf'):
            substancia.anexo_pdf = request.FILES.get('anexo_pdf')
        if request.FILES.get('anexo_imagem'):
            substancia.anexo_imagem = request.FILES.get('anexo_imagem')
            
        substancia.save()
        messages.success(request, f'Praguicida "{substancia.nome_comercial}" atualizado com sucesso!')
        return redirect('substancia_lista')
        
    return render(request, 'core/substancia_form.html', {
        'substancia': substancia, 
        'categorias': categorias,
        'grupos_toxicologicos': grupos_toxicologicos,
        'is_edit': True
    })

@login_required
def substancia_delete(request, pk):
    substancia = get_object_or_404(Substancia, pk=pk)
    nome = substancia.nome_comercial
    substancia.delete()
    messages.success(request, f'Praguicida "{nome}" removido com sucesso!')
    return redirect('substancia_lista')

@login_required
def produto_create(request):
    if request.method == 'POST':
        nome = request.POST.get('nome')
        descricao = request.POST.get('descricao')
        preco = request.POST.get('preco')
        estoque = request.POST.get('estoque')
        
        Produto.objects.create(
            nome=nome,
            descricao=descricao,
            preco=preco,
            estoque=estoque
        )
        messages.success(request, f'Produto "{nome}" cadastrado com sucesso!')
        return redirect('produto_lista')
    return render(request, 'core/produto_form.html')

@login_required
@admin_only
def gestao_permissoes(request, user_id):
    usuario_alvo = get_object_or_404(User, id=user_id)
    perfil = usuario_alvo.perfil
    
    if request.method == 'POST':
        perfil.pode_gerir_praguicidas = 'pode_gerir_praguicidas' in request.POST
        perfil.pode_gerir_protocolos = 'pode_gerir_protocolos' in request.POST
        perfil.pode_gerir_usuarios = 'pode_gerir_usuarios' in request.POST
        perfil.pode_gerir_documentos = 'pode_gerir_documentos' in request.POST
        perfil.pode_gerir_backups = 'pode_gerir_backups' in request.POST
        perfil.pode_visualizar_relatorios = 'pode_visualizar_relatorios' in request.POST
        perfil.save()
        messages.success(request, f'Permissões de {usuario_alvo.username} atualizadas.')
        return redirect('listar_utilizadores')
        
    return render(request, 'core/utilizadores/permissoes_form.html', {
        'usuario_alvo': usuario_alvo,
        'perfil': perfil
    })

@login_required
@admin_only
def backup_download(request):
    """Gera um backup JSON e força o download no navegador"""
    if not request.user.perfil.pode_gerir_backups:
        messages.error(request, "Você não tem permissão para gerir backups.")
        return redirect('painel_principal')
        
    try:
        from django.core.management import call_command
        from io import StringIO
        
        buffer = StringIO()
        call_command('dumpdata', indent=2, stdout=buffer)
        
        response = HttpResponse(buffer.getvalue(), content_type='application/json')
        filename = f"backup_cimetox_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Atualizar registro de último backup
        backup_config, _ = BackupConfig.objects.get_or_create(id=1)
        backup_config.ultimo_backup = timezone.now()
        backup_config.save()
        
        return response
    except Exception as e:
        messages.error(request, f"Erro ao gerar backup: {str(e)}")
        return redirect('painel_principal')

@login_required
def produto_lista(request):
    produtos = Produto.objects.all()
    return render(request, 'core/produto_lista.html', {'produtos': produtos})

@login_required
def categoria_lista(request):
    categorias = CategoriaToxicologica.objects.all()
    return render(request, 'core/categoria_lista.html', {'categorias': categorias})

@login_required
def categoria_create(request):
    if request.method == 'POST':
        codigo = request.POST.get('codigo')
        nome = request.POST.get('nome')
        cor = request.POST.get('cor')
        nivel_perigosidade = request.POST.get('nivel_perigosidade')
        base_normativa = request.POST.get('base_normativa')
        criterio_tecnico = request.POST.get('criterio_tecnico')
        observacoes = request.POST.get('observacoes')
        estado = request.POST.get('estado')
        descricao = request.POST.get('descricao')
        
        CategoriaToxicologica.objects.create(
            codigo=codigo,
            nome=nome,
            cor=cor,
            nivel_perigosidade=nivel_perigosidade,
            base_normativa=base_normativa,
            criterio_tecnico=criterio_tecnico,
            observacoes=observacoes,
            estado=estado,
            descricao=descricao
        )
        messages.success(request, f'Categoria "{nome}" criada com sucesso!')
        return redirect('categoria_lista')
    
    codigos = [
        ('Ia', 'Ia - Extremamente perigoso'),
        ('Ib', 'Ib - Altamente perigoso'),
        ('II', 'II - Moderadamente perigoso'),
        ('III', 'III - Pouco perigoso'),
        ('U', 'U - Improvável apresentar perigo agudo'),
    ]
    return render(request, 'core/categoria_form.html', {'codigos': codigos, 'niveis_perigosidade': CategoriaToxicologica.NIVEL_PERIGOSIDADE_CHOICES})

@login_required
def categoria_edit(request, categoria_id):
    categoria = get_object_or_404(CategoriaToxicologica, id=categoria_id)
    if request.method == 'POST':
        categoria.codigo = request.POST.get('codigo')
        categoria.nome = request.POST.get('nome')
        categoria.cor = request.POST.get('cor')
        categoria.nivel_perigosidade = request.POST.get('nivel_perigosidade')
        categoria.base_normativa = request.POST.get('base_normativa')
        categoria.criterio_tecnico = request.POST.get('criterio_tecnico')
        categoria.observacoes = request.POST.get('observacoes')
        categoria.estado = request.POST.get('estado')
        categoria.descricao = request.POST.get('descricao')
        categoria.save()
        messages.success(request, f'Categoria "{categoria.nome}" atualizada com sucesso!')
        return redirect('categoria_lista')
    
    codigos = [
        ('Ia', 'Ia - Extremamente perigoso'),
        ('Ib', 'Ib - Altamente perigoso'),
        ('II', 'II - Moderadamente perigoso'),
        ('III', 'III - Pouco perigoso'),
        ('U', 'U - Improvável apresentar perigo agudo'),
    ]
    return render(request, 'core/categoria_form.html', {'categoria': categoria, 'codigos': codigos})

@login_required
def categoria_delete(request, categoria_id):
    categoria = get_object_or_404(CategoriaToxicologica, id=categoria_id)
    nome = categoria.nome
    categoria.delete()
    messages.success(request, f'Categoria "{nome}" removida com sucesso!')
    return redirect('categoria_lista')

@login_required
def painel_principal(request):
    grupos = GrupoToxicologico.objects.all()
    
    # Se não houver nenhum parâmetro GET, traz tudo (já definido acima)
    # Mas vamos garantir que os filtros vazios não quebrem a lógica
    nome_protocolo = request.GET.get('nome_protocolo', '')
    norma = request.GET.get('norma', '')
    palavra_chave = request.GET.get('palavra_chave', '')
    grupo_toxicologico_id = request.GET.get('grupo_toxicologico_id', '')
    tipos = request.GET.getlist('tipo')

    # Limpeza manual
    nome_protocolo = nome_protocolo.strip() if nome_protocolo else ""
    norma = norma.strip() if norma else ""
    palavra_chave = palavra_chave.strip() if palavra_chave else ""
    grupo_toxicologico_id = grupo_toxicologico_id.strip() if grupo_toxicologico_id else ""

    if nome_protocolo:
        grupos = grupos.filter(
            Q(nome_grupo__icontains=nome_protocolo) |
            Q(substancias__nome_comercial__icontains=nome_protocolo) |
            Q(substancias__principio_ativo__icontains=nome_protocolo)
        ).distinct()
    
    if norma:
        grupos = grupos.filter(
            Q(referencias__icontains=norma) |
            Q(substancias__categoria_toxicologica__base_normativa__icontains=norma)
        ).distinct()
        
    if palavra_chave:
        grupos = grupos.filter(
            Q(nome_grupo__icontains=palavra_chave) |
            Q(caracteristicas_gerais__icontains=palavra_chave) |
            Q(quadro_clinico__icontains=palavra_chave) |
            Q(tratamento__icontains=palavra_chave) |
            Q(substancias__nome_comercial__icontains=palavra_chave) |
            Q(substancias__principio_ativo__icontains=palavra_chave)
        ).distinct()
        
    if grupo_toxicologico_id and grupo_toxicologico_id.isdigit():
        grupos = grupos.filter(id=int(grupo_toxicologico_id))
        
    # LOGICA CORRIGIDA: Só filtrar por tipos se houver tipos selecionados e não vazios
    if tipos:
        tipos_validos = [t for t in tipos if t and t.strip()]
        if tipos_validos:
            grupos = grupos.filter(substancias__tipo__in=tipos_validos).distinct()
    
    # Se não houver nenhum parâmetro GET relevante, traz tudo
    # Mas ignoramos parâmetros vazios que o navegador envia no form
    if not (nome_protocolo or norma or palavra_chave or grupo_toxicologico_id or (tipos and any(tipos))):
        grupos_final = GrupoToxicologico.objects.all().prefetch_related('substancias').order_by('nome_grupo')
    else:
        grupos_final = grupos.prefetch_related('substancias').distinct()
    
    grupos_toxicologicos = GrupoToxicologico.objects.all().order_by('nome_grupo')
    ano_atual = AnoAcademico.objects.filter(ativo=True).first()
    semestre_atual = None
    if ano_atual:
        semestre_atual = ano_atual.semestres.filter(ativo=True).first()
    
    return render(request, 'core/painel_principal.html', {
        'grupos_list': grupos_final,
        'grupos_toxicologicos': grupos_toxicologicos,
        'ano_academico': ano_atual,
        'semestre': semestre_atual,
        'filters': {
            'nome_protocolo': nome_protocolo,
            'norma': norma,
            'palavra_chave': palavra_chave,
            'grupo_toxicologico_id': grupo_toxicologico_id,
            'tipos': tipos,
        }
    })

def index_redirect(request):
    """Redireciona para login se não autenticado, caso contrário para painel principal"""
    if request.user.is_authenticated:
        return redirect('painel_principal')
    return redirect('login')

@login_required
def index(request):
    return redirect('painel_principal')

def inscricao_create(request, curso_id):
    """View para criar inscrição em um curso. Apenas cursos ativos aceitam inscrições."""
    curso = get_object_or_404(Curso, id=curso_id)
    
    # Validar se o curso está ativo
    if not curso.ativo:
        messages.error(
            request, 
            f'O curso "{curso.nome}" está indisponível para inscrições. '
            f'Por favor, entre em contato com a administração para mais informações.'
        )
        return redirect('index')
    
    context = {'curso': curso}
    if curso.requer_prerequisitos:
        context['prerequisitos'] = curso.prerequisitos.all()
    
    if request.method == 'POST':
        # Validar BI único
        bilhete_identidade = request.POST.get('bilhete_identidade')
        if bilhete_identidade and Inscricao.objects.filter(bilhete_identidade=bilhete_identidade).exists():
            messages.error(request, 'Este Bilhete de Identidade já está registrado no sistema!')
            return render(request, 'core/inscricao_form.html', {'curso': curso})
        
        # Validar email único em inscrições
        email = request.POST.get('email')
        if email and Inscricao.objects.filter(email=email).exists():
            messages.error(request, 'Este email já está sendo usado em outra inscrição!')
            return render(request, 'core/inscricao_form.html', {'curso': curso})
        
        # Validar telefone único em inscrições
        telefone = request.POST.get('telefone')
        if telefone and Inscricao.objects.filter(telefone=telefone).exists():
            messages.error(request, 'Este telefone já está sendo usado em outra inscrição!')
            return render(request, 'core/inscricao_form.html', {'curso': curso})
        
        # Obter escola
        escola_id = request.POST.get('escola_id')
        escola = None
        if escola_id:
            try:
                escola = Escola.objects.get(id=escola_id)
            except Escola.DoesNotExist:
                pass
        
        inscricao = Inscricao(
            curso=curso,
            # 1. Informações Pessoais
            nome_completo=request.POST['nome_completo'],
            data_nascimento=request.POST['data_nascimento'],
            local_nascimento=request.POST['local_nascimento'],
            nacionalidade=request.POST['nacionalidade'],
            bilhete_identidade=request.POST['bilhete_identidade'],
            data_validade_bi=request.POST.get('data_validade_bi') or None,
            sexo=request.POST['sexo'],
            estado_civil=request.POST.get('estado_civil', 'S'),
            endereco=request.POST['endereco'],
            telefone=request.POST['telefone'],
            email=request.POST['email'],
            # 2. Informações Académicas
            escola=escola,
            ano_conclusao=request.POST['ano_conclusao'],
            certificados_obtidos=request.POST.get('certificados_obtidos', ''),
            historico_escolar=request.POST.get('historico_escolar', ''),
            turno_preferencial=request.POST.get('turno_preferencial', 'M'),
            # 3. Informações Financeiras
            numero_comprovante=request.POST.get('numero_comprovante', ''),
            responsavel_financeiro_nome=request.POST.get('responsavel_financeiro_nome', ''),
            responsavel_financeiro_telefone=request.POST.get('responsavel_financeiro_telefone', ''),
            responsavel_financeiro_relacao=request.POST.get('responsavel_financeiro_relacao', ''),
            # 4. Encarregado de Educação
            encarregado_nome=request.POST.get('encarregado_nome', ''),
            encarregado_parentesco=request.POST.get('encarregado_parentesco', ''),
            encarregado_telefone=request.POST.get('encarregado_telefone', ''),
            encarregado_email=request.POST.get('encarregado_email', ''),
            encarregado_profissao=request.POST.get('encarregado_profissao', ''),
            encarregado_local_trabalho=request.POST.get('encarregado_local_trabalho', ''),
        )
        
        inscricao.save()
        
        # Criar histórico académico e salvar notas se curso requer pré-requisitos
        if curso.requer_prerequisitos:
            from .models import HistoricoAcademico, NotaDisciplina
            historico, created = HistoricoAcademico.objects.get_or_create(inscricao=inscricao)
            
            for prereq in curso.prerequisitos.all():
                nota_str = request.POST.get(f'nota_{prereq.disciplina_prerequisito.id}')
                if nota_str:
                    try:
                        nota = float(nota_str)
                        ano = int(request.POST.get(f'ano_{prereq.disciplina_prerequisito.id}', 2024))
                        NotaDisciplina.objects.update_or_create(
                            historico=historico,
                            disciplina=prereq.disciplina_prerequisito,
                            defaults={'nota': nota, 'ano_conclusao': ano}
                        )
                    except (ValueError, TypeError):
                        pass
        
        messages.success(request, f'Inscrição realizada com sucesso! Seu número de inscrição é: {inscricao.numero_inscricao}')
        return redirect('inscricao_consulta', numero=inscricao.numero_inscricao)
    
    return render(request, 'core/inscricao_form.html', context)

def inscricao_consulta(request, numero):
    inscricao = get_object_or_404(Inscricao, numero_inscricao=numero)
    return render(request, 'core/inscricao_consulta.html', {'inscricao': inscricao})

def inscricao_buscar(request):
    if request.method == 'POST':
        numero = request.POST.get('numero_inscricao', '').strip()
        if numero:
            try:
                inscricao = Inscricao.objects.get(numero_inscricao=numero)
                return redirect('inscricao_consulta', numero=numero)
            except Inscricao.DoesNotExist:
                messages.error(request, 'Número de inscrição não encontrado!')
    
    return render(request, 'core/inscricao_buscar.html')

def gerar_pdf_confirmacao(request, numero):
    inscricao = get_object_or_404(Inscricao, numero_inscricao=numero)
    config = ConfiguracaoEscola.objects.first()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4, 
        rightMargin=2*cm, 
        leftMargin=2*cm, 
        topMargin=2*cm, 
        bottomMargin=2*cm
    )
    story = []
    styles = getSampleStyleSheet()
    
    # Estilos customizados
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor='#1a1a1a',
        spaceAfter=10,
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor='#444444',
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#333333',
        spaceBefore=15,
        spaceAfter=15,
        alignment=TA_LEFT,
        borderPadding=(0, 0, 2, 0),
        borderWidth=0,
        borderColor='#eeeeee'
    )
    
    label_style = ParagraphStyle(
        'LabelStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor='#666666',
        spaceBefore=2,
        alignment=TA_LEFT
    )
    
    value_style = ParagraphStyle(
        'ValueStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor='#000000',
        spaceAfter=8,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    # Logotipo
    logo_path = os.path.join(settings.BASE_DIR, 'core', 'static', 'core', 'images', 'siga-logo.png')
    if os.path.exists(logo_path):
        try:
            img = Image(logo_path, width=5*cm, height=2*cm)
            img.hAlign = 'CENTER'
            story.append(img)
            story.append(Spacer(1, 0.5*cm))
        except:
            pass
    
    # Cabeçalho
    escola_nome = config.nome_escola if config else "CIMETOX"
    story.append(Paragraph(escola_nome.upper(), title_style))
    story.append(Paragraph("SISTEMA DE GESTÃO ACADÉMICA", subtitle_style))
    
    story.append(Paragraph("COMPROVATIVO DE INSCRIÇÃO", heading_style))
    
    # Grid de Informações (Simulado com parágrafos estilizados para evitar distorção)
    def add_field(label, value):
        story.append(Paragraph(label, label_style))
        story.append(Paragraph(str(value) if value else "---", value_style))

    add_field("Nome Completo", inscricao.nome_completo)
    add_field("Curso", inscricao.curso.nome)
    add_field("Número de Inscrição", inscricao.numero_inscricao)
    add_field("Data de Inscrição", inscricao.data_inscricao.strftime('%d/%m/%Y'))
    
    story.append(Spacer(1, 0.5*cm))
    
    add_field("Bilhete de Identidade", inscricao.bilhete_identidade)
    add_field("Data de Nascimento", inscricao.data_nascimento.strftime('%d/%m/%Y'))
    add_field("Telefone", inscricao.telefone)
    add_field("Email", inscricao.email)

    if inscricao.nota_teste is not None:
        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph("RESULTADO DA AVALIAÇÃO", heading_style))
        add_field("Nota do Teste", f"{inscricao.nota_teste} valores")
        status = "APROVADO" if inscricao.aprovado else "NÃO APROVADO"
        story.append(Paragraph("Estado", label_style))
        status_style = ParagraphStyle('Status', parent=value_style, textColor='#28a745' if inscricao.aprovado else '#dc3545')
        story.append(Paragraph(status, status_style))
    
    # Rodapé / Assinatura
    story.append(Spacer(1, 3*cm))
    story.append(Paragraph("________________________________________________", ParagraphStyle('Line', alignment=TA_CENTER)))
    story.append(Paragraph("Assinatura / Carimbo", ParagraphStyle('Stamp', alignment=TA_CENTER, fontSize=9, textColor='#666666')))
    
    doc.build(story)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="comprovativo_{numero}.pdf"'
    response.write(buffer.getvalue())
    buffer.close()
    return response
    
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="confirmacao_{inscricao.numero_inscricao}.pdf"'
    
    return response

@login_required
def admissao_estudantes(request):
    cursos = Curso.objects.filter(ativo=True)
    config = ConfiguracaoEscola.objects.first()
    return render(request, 'core/admissao.html', {
        'cursos': cursos,
        'config': config
    })

@login_required
def admissao_inscricao(request):
    cursos = Curso.objects.filter(ativo=True)
    config = ConfiguracaoEscola.objects.first()
    
    if request.method == 'POST':
        curso_id = request.POST.get('curso_id')
        if curso_id:
            return redirect('inscricao_create', curso_id=curso_id)
    
    return render(request, 'core/admissao_inscricao.html', {
        'cursos': cursos,
        'config': config
    })

@login_required
def cursos_lista(request):
    cursos = Curso.objects.all().order_by('-ativo', 'nome')
    return render(request, 'core/cursos_lista.html', {'cursos': cursos})

@login_required
def curso_create(request):
    if request.method == 'POST':
        curso = Curso(
            nome=request.POST['nome'],
            codigo=request.POST['codigo'],
            vagas=request.POST['vagas'],
            duracao_meses=request.POST['duracao_meses'],
            nota_minima=request.POST['nota_minima'],
            requer_prerequisitos='requer_prerequisitos' in request.POST
        )
        curso.save()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Curso criado com sucesso!'})
        messages.success(request, f'Curso "{curso.nome}" cadastrado com sucesso!')
        return redirect('cursos_disciplinas')
    return render(request, 'core/curso_form.html')

@login_required
def curso_edit(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    if request.method == 'POST':
        curso.nome = request.POST['nome']
        curso.codigo = request.POST['codigo']
        curso.vagas = request.POST['vagas']
        curso.duracao_meses = request.POST['duracao_meses']
        curso.nota_minima = request.POST['nota_minima']
        curso.requer_prerequisitos = 'requer_prerequisitos' in request.POST
        curso.save()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Curso atualizado com sucesso!'})
        messages.success(request, f'Curso "{curso.nome}" atualizado com sucesso!')
        return redirect('cursos_disciplinas')
    return render(request, 'core/curso_form.html', {'curso': curso})

@login_required
def curso_toggle(request, curso_id):
    curso = get_object_or_404(Curso, id=curso_id)
    curso.ativo = not curso.ativo
    curso.save()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'ativo': curso.ativo,
            'message': f'Curso {"ativado" if curso.ativo else "desativado"} com sucesso!'
        })
    status = "ativado" if curso.ativo else "desativado"
    messages.success(request, f'Curso "{curso.nome}" {status} com sucesso!')
    return redirect('cursos_disciplinas')

@login_required
def curso_delete(request, curso_id):
    if request.method == 'POST':
        curso = get_object_or_404(Curso, id=curso_id)
        nome = curso.nome
        curso.delete()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': f'Curso "{nome}" deletado com sucesso!'})
        messages.success(request, f'Curso "{nome}" deletado com sucesso!')
    return redirect('cursos_disciplinas')

@login_required
def disciplina_create(request):
    if request.method == 'POST':
        curso_id = request.POST.get('curso_id')
        curso = get_object_or_404(Curso, id=curso_id)
        disciplina = Disciplina.objects.create(
            nome=request.POST['nome'],
            curso=curso,
            carga_horaria=request.POST['carga_horaria']
        )
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Disciplina criada com sucesso!'})
        messages.success(request, f'Disciplina "{disciplina.nome}" criada com sucesso!')
        return redirect('cursos_disciplinas')
    return redirect('cursos_disciplinas')


@require_http_methods(["GET"])
def escolas_autocomplete(request):
    """Retorna escolas para autocomplete"""
    query = request.GET.get('q', '')
    escolas = Escola.objects.filter(nome__icontains=query)[:10]
    
    resultados = [
        {
            'id': escola.id,
            'nome': escola.nome,
            'municipio': escola.municipio,
            'provincia': escola.provincia
        }
        for escola in escolas
    ]
    
    return JsonResponse({'escolas': resultados})

@require_http_methods(["POST"])
def escola_create_ajax(request):
    """Cria uma escola via AJAX"""
    try:
        data = json.loads(request.body)
        nome = data.get('nome', '').strip()
        municipio = data.get('municipio', '').strip()
        provincia = data.get('provincia', '').strip()
        tipo = data.get('tipo', 'Pública')
        
        if not nome:
            return JsonResponse({'success': False, 'error': 'Nome da escola é obrigatório'}, status=400)
        
        escola = Escola.objects.create(
            nome=nome,
            municipio=municipio,
            provincia=provincia,
            tipo=tipo
        )
        
        return JsonResponse({
            'success': True,
            'escola': {
                'id': escola.id,
                'nome': escola.nome,
                'municipio': escola.municipio,
                'provincia': escola.provincia
            }
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@require_http_methods(["POST"])
def trocar_ano_academico(request):
    """Trocar ano acadêmico ativo"""
    try:
        ano_id = request.POST.get('ano_id')
        if not ano_id:
            return JsonResponse({'success': False, 'error': 'ID do ano não fornecido'}, status=400)
        
        ano = get_object_or_404(AnoAcademico, id=ano_id)
        
        # Desativar todos os anos
        AnoAcademico.objects.all().update(ativo=False)
        
        # Ativar o ano selecionado
        ano.ativo = True
        ano.save()
        
        return JsonResponse({
            'success': True,
            'ano': str(ano)
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@login_required
def ano_academico_lista(request):
    anos = AnoAcademico.objects.all()
    return render(request, 'core/ano_academico_lista.html', {'anos': anos})

@login_required
def semestre_lista(request, ano_id):
    ano = get_object_or_404(AnoAcademico, id=ano_id)
    semestres = ano.semestres.all()
    return render(request, 'core/semestre_lista.html', {'ano': ano, 'semestres': semestres})

@login_required
def ano_academico_edit(request, pk):
    ano = get_object_or_404(AnoAcademico, pk=pk)
    if request.method == 'POST':
        ano.ano_inicio = request.POST.get('ano_inicio')
        ano.ano_fim = request.POST.get('ano_fim')
        ano.status = request.POST.get('status')
        ano.ativo = 'ativo' in request.POST
        ano.save()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': "Ano Académico atualizado com sucesso!"})
        messages.success(request, "Ano Académico atualizado com sucesso!")
        return redirect('ano_academico_lista')
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'core/partials/ano_academico_form_inner.html', {'ano': ano})
    return render(request, 'core/ano_academico_form.html', {'ano': ano})

@login_required
def ano_academico_create(request):
    if request.method == 'POST':
        ano_inicio = request.POST.get('ano_inicio')
        ano_fim = request.POST.get('ano_fim')
        status = request.POST.get('status')
        ativo = 'ativo' in request.POST
        
        AnoAcademico.objects.create(
            ano_inicio=ano_inicio,
            ano_fim=ano_fim,
            status=status,
            ativo=ativo
        )
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': "Ano Académico criado com sucesso!"})
        messages.success(request, "Ano Académico criado com sucesso!")
        return redirect('ano_academico_lista')
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'core/partials/ano_academico_form_inner.html')
    return render(request, 'core/ano_academico_form.html')

@login_required
def semestre_create(request, ano_id):
    ano = get_object_or_404(AnoAcademico, id=ano_id)
    if request.method == 'POST':
        nome = request.POST.get('nome')
        data_inicio = request.POST.get('data_inicio')
        data_fim = request.POST.get('data_fim')
        ativo = 'ativo' in request.POST
        
        Semestre.objects.create(
            ano_academico=ano,
            nome=nome,
            data_inicio=data_inicio,
            data_fim=data_fim,
            ativo=ativo
        )
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': "Semestre criado com sucesso!"})
        messages.success(request, "Semestre criado com sucesso!")
        return redirect('semestre_lista', ano_id=ano.id)
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'core/partials/semestre_form_inner.html', {'ano': ano})
    return render(request, 'core/semestre_form.html', {'ano': ano})

@login_required
def semestre_edit(request, pk):
    semestre = get_object_or_404(Semestre, pk=pk)
    if request.method == 'POST':
        semestre.nome = request.POST.get('nome')
        semestre.data_inicio = request.POST.get('data_inicio')
        semestre.data_fim = request.POST.get('data_fim')
        semestre.ativo = 'ativo' in request.POST
        semestre.save()
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': "Semestre atualizado com sucesso!"})
        messages.success(request, "Semestre atualizado com sucesso!")
        return redirect('semestre_lista', ano_id=semestre.ano_academico.id)
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'core/partials/semestre_form_inner.html', {'semestre': semestre, 'ano': semestre.ano_academico})
    return render(request, 'core/semestre_form.html', {'semestre': semestre, 'ano': semestre.ano_academico})

def login_view(request):
    """View de login personalizada"""
    from .models import Subscricao
    
    if request.user.is_authenticated:
        return redirect('painel_principal')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if not hasattr(user, 'perfil'):
                messages.error(request, 'Perfil de usuário não encontrado. Por favor, entre em contato com o administrador.')
                return render(request, 'core/login.html', {
                    'slides': Slideshow.objects.filter(ativo=True),
                    'config': ConfiguracaoEscola.objects.first()
                })
            
            if user.perfil.nivel_acesso == 'pendente':
                messages.warning(request, 'Sua conta está aguardando aprovação do administrador. Você receberá acesso assim que seu perfil for atribuído.')
                return render(request, 'core/login.html', {
                    'slides': Slideshow.objects.filter(ativo=True),
                    'config': ConfiguracaoEscola.objects.first()
                })
            
            auth_login(request, user)
            messages.success(request, f'Bem-vindo, {user.get_full_name() or user.username}!')
            next_url = request.GET.get('next', 'painel_principal')
            return redirect(next_url)
        else:
            messages.error(request, 'Usuário ou senha inválidos!')
            return render(request, 'core/login.html', {
                'slides': Slideshow.objects.filter(ativo=True),
                'config': ConfiguracaoEscola.objects.first()
            })
    
    return render(request, 'core/login.html', {
        'slides': Slideshow.objects.filter(ativo=True),
        'config': ConfiguracaoEscola.objects.first()
    })

def registro_view(request):
    """View de registro de usuário"""
    if request.user.is_authenticated:
        return redirect('painel_principal')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        telefone = request.POST.get('telefone')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            messages.error(request, 'As senhas não coincidem!')
            return render(request, 'core/registro.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Nome de usuário já existe!')
            return render(request, 'core/registro.html')
        
        if email and User.objects.filter(email=email).exists():
            messages.error(request, 'Este email já está sendo usado por outro usuário!')
            return render(request, 'core/registro.html')
        
        if telefone and PerfilUsuario.objects.filter(telefone=telefone).exists():
            messages.error(request, 'Este telefone já está sendo usado por outro usuário!')
            return render(request, 'core/registro.html')
        
        for user in User.objects.all():
            if user.check_password(password1):
                messages.error(request, 'Esta senha já está sendo usada por outro usuário. Por favor, escolha uma senha diferente.')
                return render(request, 'core/registro.html')
        
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name
            )
            
            if hasattr(user, 'perfil'):
                user.perfil.telefone = telefone
                user.perfil.save()
                messages.success(request, 'Registro realizado com sucesso! Aguarde a aprovação do administrador para acessar o sistema.')
                return redirect('login')
            else:
                messages.error(request, 'Erro: Perfil de usuário já existe. Entre em contato com o administrador.')
                user.delete()
                return render(request, 'core/registro.html')
                
        except IntegrityError:
            messages.error(request, 'Erro: Perfil de usuário já existe para este usuário. Entre em contato com o administrador.')
            return render(request, 'core/registro.html')
        except Exception as e:
            messages.error(request, f'Erro ao criar conta. Por favor, tente novamente.')
            return render(request, 'core/registro.html')
    
    return render(request, 'core/registro.html')

def logout_view(request):
    """View de logout"""
    auth_logout(request)
    messages.success(request, 'Você saiu do sistema com sucesso!')
    return redirect('login')

@login_required
def notificacoes_view(request):
    """View para listar notificações do usuário"""
    notificacoes = Notificacao.objects.filter(
        Q(global_notificacao=True) | Q(destinatarios=request.user),
        ativa=True
    ).distinct().order_by('-data_criacao')
    
    nao_lidas = notificacoes.exclude(lida_por=request.user)
    
    context = {
        'notificacoes': notificacoes,
        'nao_lidas_count': nao_lidas.count()
    }
    return render(request, 'core/notificacoes.html', context)

@login_required
@require_http_methods(["POST"])
def marcar_notificacao_lida(request, notificacao_id):
    """Marcar notificação como lida"""
    notificacao = get_object_or_404(Notificacao, id=notificacao_id)
    notificacao.marcar_como_lida(request.user)
    return JsonResponse({'success': True})

@login_required
def get_notificacoes_count(request):
    """Retorna contagem de notificações não lidas"""
    count = Notificacao.objects.filter(
        Q(global_notificacao=True) | Q(destinatarios=request.user),
        ativa=True
    ).exclude(lida_por=request.user).distinct().count()
    
    return JsonResponse({'count': count})

def pagamento_subscricao_view(request):
    """View para efetuar pagamento de subscrição"""
    from datetime import datetime
    
    subscricao = Subscricao.objects.filter(estado__in=['ativo', 'teste']).first()
    
    if not subscricao:
        messages.error(request, 'Nenhuma subscrição encontrada no sistema!')
        return redirect('login')
    
    if request.method == 'POST':
        plano = request.POST.get('plano')
        valor = request.POST.get('valor')
        data_pagamento = request.POST.get('data_pagamento')
        numero_referencia = request.POST.get('numero_referencia', '')
        comprovante = request.FILES.get('comprovante')
        observacoes = request.POST.get('observacoes', '')
        
        if not all([plano, valor, data_pagamento, comprovante]):
            messages.error(request, 'Por favor, preencha todos os campos obrigatórios!')
            return render(request, 'core/pagamento_subscricao.html', {'subscricao': subscricao})
        
        pagamento = PagamentoSubscricao.objects.create(
            subscricao=subscricao,
            plano_escolhido=plano,
            valor=valor,
            data_pagamento=datetime.strptime(data_pagamento, '%Y-%m-%d').date(),
            numero_referencia=numero_referencia,
            comprovante=comprovante,
            observacoes=observacoes,
            status='pendente'
        )
        
        messages.success(request, f'Pagamento registrado com sucesso! Número de referência: {pagamento.id:06d}. Aguarde a aprovação do administrador.')
        return redirect('login')
    
    return render(request, 'core/pagamento_subscricao.html', {'subscricao': subscricao})

def renovar_subscricao_view(request):
    """View pública para renovação de subscrição"""
    from datetime import datetime
    
    subscricao = Subscricao.objects.filter(estado__in=['ativo', 'teste']).first()
    
    if not subscricao:
        messages.error(request, 'Nenhuma subscrição encontrada no sistema!')
        return redirect('login')
    
    if request.method == 'POST':
        plano = request.POST.get('plano')
        valor = request.POST.get('valor')
        data_pagamento = request.POST.get('data_pagamento')
        numero_referencia = request.POST.get('numero_referencia', '')
        comprovante = request.FILES.get('comprovante')
        observacoes = request.POST.get('observacoes', '')
        
        if not all([plano, valor, data_pagamento, comprovante]):
            messages.error(request, 'Por favor, preencha todos os campos obrigatórios!')
            return render(request, 'core/renovar_subscricao.html', {'subscricao': subscricao})
        
        pagamento = PagamentoSubscricao.objects.create(
            subscricao=subscricao,
            plano_escolhido=plano,
            valor=valor,
            data_pagamento=datetime.strptime(data_pagamento, '%Y-%m-%d').date(),
            numero_referencia=numero_referencia,
            comprovante=comprovante,
            observacoes=observacoes,
            status='pendente'
        )
        
        messages.success(request, f'Pagamento registrado com sucesso! Número de referência: {pagamento.id:06d}. Aguarde a aprovação do administrador.')
        return redirect('login')
    
    return render(request, 'core/renovar_subscricao.html', {'subscricao': subscricao})

def esqueci_senha_view(request):
    """View para escolher método de recuperação de senha"""
    if request.method == 'POST':
        identificador = request.POST.get('identificador')
        metodo = request.POST.get('metodo')
        
        try:
            user = User.objects.filter(Q(username=identificador) | Q(email=identificador)).first()
            
            if not user:
                messages.error(request, 'Usuário não encontrado!')
                return render(request, 'core/esqueci_senha.html')
            
            perfil = PerfilUsuario.objects.filter(user=user).first()
            
            if metodo == 'telefone':
                if not perfil or not perfil.telefone:
                    messages.error(request, 'Este usuário não possui telefone cadastrado!')
                    return render(request, 'core/esqueci_senha.html')
                
                import random
                from datetime import timedelta
                from django.utils import timezone
                
                codigo_otp = str(random.randint(100000, 999999))
                
                recuperacao = RecuperacaoSenha.objects.create(
                    user=user,
                    tipo='telefone',
                    codigo_otp=codigo_otp,
                    telefone_enviado=perfil.telefone,
                    data_expiracao=timezone.now() + timedelta(minutes=10)
                )
                
                request.session['recuperacao_id'] = recuperacao.id
                messages.info(request, f'Código OTP enviado para o telefone {perfil.telefone}')
                return redirect('validar_otp')
                
            elif metodo == 'email':
                if not user.email:
                    messages.error(request, 'Este usuário não possui email cadastrado!')
                    return render(request, 'core/esqueci_senha.html')
                
                import secrets
                from datetime import timedelta
                from django.utils import timezone
                
                token = secrets.token_urlsafe(32)
                
                recuperacao = RecuperacaoSenha.objects.create(
                    user=user,
                    tipo='email',
                    token=token,
                    email_enviado=user.email,
                    data_expiracao=timezone.now() + timedelta(hours=1)
                )
                
                messages.info(request, f'Link de recuperação enviado para {user.email}')
                return redirect('login')
        
        except Exception as e:
            messages.error(request, f'Erro ao processar recuperação: {str(e)}')
    
    return render(request, 'core/esqueci_senha.html')

def validar_otp_view(request):
    """View para validar código OTP e redefinir senha"""
    recuperacao_id = request.session.get('recuperacao_id')
    
    if not recuperacao_id:
        messages.error(request, 'Sessão expirada! Solicite nova recuperação.')
        return redirect('esqueci_senha')
    
    try:
        recuperacao = RecuperacaoSenha.objects.get(id=recuperacao_id, tipo='telefone', usado=False)
        
        if recuperacao.esta_expirado():
            messages.error(request, 'Código OTP expirado! Solicite nova recuperação.')
            return redirect('esqueci_senha')
        
        if request.method == 'POST':
            codigo = request.POST.get('codigo_otp')
            nova_senha = request.POST.get('nova_senha')
            confirmar_senha = request.POST.get('confirmar_senha')
            
            if codigo != recuperacao.codigo_otp:
                messages.error(request, 'Código OTP inválido!')
                return render(request, 'core/validar_otp.html', {'recuperacao': recuperacao})
            
            if nova_senha != confirmar_senha:
                messages.error(request, 'As senhas não coincidem!')
                return render(request, 'core/validar_otp.html', {'recuperacao': recuperacao})
            
            if len(nova_senha) < 6:
                messages.error(request, 'A senha deve ter no mínimo 6 caracteres!')
                return render(request, 'core/validar_otp.html', {'recuperacao': recuperacao})
            
            for user_check in User.objects.exclude(id=recuperacao.user.id):
                if user_check.check_password(nova_senha):
                    messages.error(request, 'Esta senha já está sendo usada por outro usuário. Por favor, escolha uma senha diferente.')
                    return render(request, 'core/validar_otp.html', {'recuperacao': recuperacao})
            
            user = recuperacao.user
            user.set_password(nova_senha)
            user.save()
            
            recuperacao.marcar_como_usado()
            del request.session['recuperacao_id']
            
            messages.success(request, 'Senha redefinida com sucesso! Faça login com sua nova senha.')
            return redirect('login')
        
        return render(request, 'core/validar_otp.html', {'recuperacao': recuperacao})
    
    except RecuperacaoSenha.DoesNotExist:
        messages.error(request, 'Recuperação inválida!')
        return redirect('esqueci_senha')

def redefinir_senha_email_view(request, token):
    """View para redefinir senha via link de email"""
    try:
        recuperacao = RecuperacaoSenha.objects.get(token=token, tipo='email', usado=False)
        
        if recuperacao.esta_expirado():
            messages.error(request, 'Link expirado! Solicite nova recuperação.')
            return redirect('esqueci_senha')
        
        if request.method == 'POST':
            nova_senha = request.POST.get('nova_senha')
            confirmar_senha = request.POST.get('confirmar_senha')
            
            if nova_senha != confirmar_senha:
                messages.error(request, 'As senhas não coincidem!')
                return render(request, 'core/redefinir_senha_email.html', {'token': token})
            
            if len(nova_senha) < 6:
                messages.error(request, 'A senha deve ter no mínimo 6 caracteres!')
                return render(request, 'core/redefinir_senha_email.html', {'token': token})
            
            for user_check in User.objects.exclude(id=recuperacao.user.id):
                if user_check.check_password(nova_senha):
                    messages.error(request, 'Esta senha já está sendo usada por outro usuário. Por favor, escolha uma senha diferente.')
                    return render(request, 'core/redefinir_senha_email.html', {'token': token})
            
            user = recuperacao.user
            user.set_password(nova_senha)
            user.save()
            
            recuperacao.marcar_como_usado()
            
            messages.success(request, 'Senha redefinida com sucesso! Faça login com sua nova senha.')
            return redirect('login')
        
        return render(request, 'core/redefinir_senha_email.html', {'token': token})
    
    except RecuperacaoSenha.DoesNotExist:
        messages.error(request, 'Link inválido ou já utilizado!')
        return redirect('esqueci_senha')

@login_required
def perfis_pendentes_view(request):
    """View para administradores gerenciarem perfis pendentes"""
    if not request.user.is_staff:
        messages.error(request, 'Acesso negado! Apenas administradores podem acessar esta área.')
        return redirect('painel_principal')
    
    perfis_pendentes = PerfilUsuario.objects.filter(nivel_acesso='pendente').order_by('-data_cadastro')
    
    return render(request, 'core/perfis_pendentes.html', {
        'perfis_pendentes': perfis_pendentes
    })

@login_required
def atribuir_perfil_view(request, perfil_id):
    """View para atribuir perfil a um usuário"""
    if not request.user.is_staff:
        messages.error(request, 'Acesso negado!')
        return redirect('painel_principal')
    
    perfil = get_object_or_404(PerfilUsuario, id=perfil_id)
    
    if request.method == 'POST':
        nivel_acesso = request.POST.get('nivel_acesso')
        
        if nivel_acesso in ['admin', 'tecnico', 'leitor']:
            perfil.nivel_acesso = nivel_acesso
            perfil.save()
            
            Notificacao.objects.create(
                titulo='Perfil Atribuído',
                mensagem=f'Seu perfil foi atribuído como {perfil.get_nivel_acesso_display()}. Agora você pode acessar o sistema.',
                tipo='sucesso'
            ).destinatarios.add(perfil.user)
            
            messages.success(request, f'Perfil "{perfil.get_nivel_acesso_display()}" atribuído com sucesso para {perfil.user.get_full_name() or perfil.user.username}!')
        else:
            messages.error(request, 'Nível de acesso inválido!')
        
        return redirect('perfis_pendentes')
    
    return redirect('perfis_pendentes')

@login_required
def get_perfis_pendentes_count(request):
    """API endpoint para obter contagem de perfis pendentes"""
    if request.user.is_staff:
        count = PerfilUsuario.objects.filter(nivel_acesso='pendente').count()
        return JsonResponse({'count': count})
    return JsonResponse({'count': 0})

def quadro_avisos(request):
    return render(request, 'core/quadro_avisos.html', {})

def grelha_curricular(request):
    return render(request, 'core/grelha_curricular.html', {})

def cronograma_academico(request):
    return render(request, 'core/cronograma_academico.html', {})

def periodo_letivo(request):
    return render(request, 'core/periodo_letivo.html', {})

def horarios(request):
    return render(request, 'core/horarios.html', {})

def titulos_academicos(request):
    return render(request, 'core/titulos_academicos.html', {})

def modelo_avaliacao(request):
    return render(request, 'core/modelo_avaliacao.html', {})

def syllabus(request):
    return render(request, 'core/syllabus.html', {})

def gestao_estudantes(request):
    return render(request, 'core/gestao_estudantes.html', {})

def admissao(request):
    return render(request, 'core/admissao.html', {})

def matricula(request):
    return render(request, 'core/matricula.html', {})

def lista_estudantes(request):
    return render(request, 'core/lista_estudantes.html', {})

def assiduidade(request):
    return render(request, 'core/assiduidade.html', {})

def certificados(request):
    return render(request, 'core/certificados.html', {})

def historico(request):
    return render(request, 'core/historico.html', {})

def materiais(request):
    return render(request, 'core/materiais.html', {})

def solicitacao_docs(request):
    return render(request, 'core/solicitacao_docs.html', {})

def atividades_extracurriculares(request):
    return render(request, 'core/atividades_extracurriculares.html', {})

def gestao_docentes(request):
    return render(request, 'core/gestao_docentes.html', {})

def cadastro_professores(request):
    return render(request, 'core/cadastro_professores.html', {})

def atribuicao_turmas(request):
    return render(request, 'core/atribuicao_turmas.html', {})

def assiduidade_docentes(request):
    return render(request, 'core/assiduidade_docentes.html', {})

def gestao_licencas(request):
    return render(request, 'core/gestao_licencas.html', {})

def avaliacao_desempenho(request):
    return render(request, 'core/avaliacao_desempenho.html', {})

def gestao_administrativa(request):
    return render(request, 'core/gestao_administrativa.html', {})

def painel_admin(request):
    return render(request, 'core/painel_admin.html', {})

def recursos_humanos(request):
    return render(request, 'core/recursos_humanos.html', {})

def departamentos(request):
    return render(request, 'core/departamentos.html', {})

def recrutamento(request):
    return render(request, 'core/recrutamento.html', {})

def gestao_tarefas(request):
    return render(request, 'core/gestao_tarefas.html', {})

def gestao_eventos(request):
    return render(request, 'core/gestao_eventos.html', {})

def gestao_financeira(request):
    return render(request, 'core/gestao_financeira.html', {})

def faturas_pagamentos(request):
    return render(request, 'core/faturas_pagamentos.html', {})

def relatorios_financeiros(request):
    return render(request, 'core/relatorios_financeiros.html', {})

def gestao_despesas(request):
    return render(request, 'core/gestao_despesas.html', {})

def bolsas_beneficios(request):
    return render(request, 'core/bolsas_beneficios.html', {})

def pagamento_online(request):
    return render(request, 'core/pagamento_online.html', {})

def gestao_recursos(request):
    return render(request, 'core/gestao_recursos.html', {})

def biblioteca(request):
    return render(request, 'core/biblioteca.html', {})

def laboratorios(request):
    return render(request, 'core/laboratorios.html', {})

def transporte(request):
    return render(request, 'core/transporte.html', {})

def dormitorios(request):
    return render(request, 'core/dormitorios.html', {})

def infraestrutura(request):
    return render(request, 'core/infraestrutura.html', {})

@login_required
def painel_principal(request):
    """Painel principal do sistema com filtros"""
    from .models import GrupoToxicologico, Substancia, CategoriaToxicologica
    
    # Parâmetros de filtro
    q = request.GET.get('q', '').strip()
    tipo = request.GET.get('tipo', '').strip()
    grupo_id = request.GET.get('grupo', '').strip()
    norma = request.GET.get('norma', '').strip()

    grupos = GrupoToxicologico.objects.all().prefetch_related('substancias').order_by('nome_grupo')

    if q:
        grupos = grupos.filter(
            Q(nome_grupo__icontains=q) |
            Q(substancias__nome_comercial__icontains=q) |
            Q(substancias__principio_ativo__icontains=q)
        ).distinct()
    
    if grupo_id and grupo_id.isdigit():
        grupos = grupos.filter(id=int(grupo_id))

    if tipo:
        grupos = grupos.filter(substancias__tipo=tipo).distinct()
        
    if norma:
        grupos = grupos.filter(
            Q(referencias__icontains=norma) |
            Q(substancias__categoria_toxicologica__base_normativa__icontains=norma)
        ).distinct()

    context = {
        'grupos_list': grupos,
        'todos_grupos': GrupoToxicologico.objects.all().order_by('nome_grupo'),
        'tipos_praguicida': Substancia.TIPO_CHOICES,
        'q': q,
        'tipo_selecionado': tipo,
        'grupo_selecionado': grupo_id,
        'norma_selecionada': norma,
        'config': ConfiguracaoEscola.objects.first(),
    }
    return render(request, 'core/painel_principal.html', context)

@login_required
def trocar_ano(request):
    """View para seleção de ano acadêmico"""
    anos_academicos = AnoAcademico.objects.all().order_by('-ano_inicio')
    ano_atual = AnoAcademico.objects.filter(ativo=True).first()
    
    context = {
        'anos_academicos': anos_academicos,
        'ano_atual': ano_atual
    }
    return render(request, 'core/trocar_ano.html', context)

@login_required
def perfil_usuario(request):
    """View para exibir e editar perfil do usuário"""
    perfil, created = PerfilUsuario.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        perfil.telefone = request.POST.get('telefone', perfil.telefone)
        if 'foto' in request.FILES:
            perfil.foto = request.FILES['foto']
        perfil.save()
        
        messages.success(request, "Perfil atualizado com sucesso!")
        return redirect('perfil_usuario')
        
    context = {
        'user': request.user,
        'perfil': perfil,
    }
    return render(request, 'core/perfil_usuario.html', context)

@login_required
def configuracoes_sistema(request):
    """View para configurações centrais do sistema"""
    if not request.user.is_staff:
        messages.error(request, "Acesso negado.")
        return redirect('painel_principal')
    
    slides = Slideshow.objects.all()
    config = ConfiguracaoEscola.objects.first()
    backup_config, created = BackupConfig.objects.get_or_create(id=1)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add_slide':
            titulo = request.POST.get('titulo')
            descricao = request.POST.get('descricao')
            imagem = request.FILES.get('imagem')
            ordem = request.POST.get('ordem', 0)
            
            if imagem:
                Slideshow.objects.create(
                    titulo=titulo,
                    descricao=descricao,
                    imagem=imagem,
                    ordem=ordem
                )
                messages.success(request, "Slide adicionado com sucesso!")
        
        elif action == 'edit_slide':
            slide_id = request.POST.get('slide_id')
            slide = get_object_or_404(Slideshow, id=slide_id)
            slide.titulo = request.POST.get('titulo')
            slide.descricao = request.POST.get('descricao')
            slide.ordem = request.POST.get('ordem', 0)
            if 'imagem' in request.FILES:
                slide.imagem = request.FILES['imagem']
            slide.save()
            messages.success(request, "Slide atualizado com sucesso!")

        elif action == 'update_escola':
            if not config:
                config = ConfiguracaoEscola.objects.create(nome_escola="Minha Escola")
            
            config.nome_escola = request.POST.get('nome_escola')
            config.telefone = request.POST.get('telefone')
            config.email = request.POST.get('email')
            
            if 'logo' in request.FILES:
                config.logo = request.FILES['logo']
            if 'favicon' in request.FILES:
                config.favicon = request.FILES['favicon']
            
            config.save()
            messages.success(request, "Configurações da escola atualizadas!")

        elif action == 'update_backup':
            backup_config.frequencia = request.POST.get('frequencia')
            backup_config.save()
            messages.success(request, f"Frequência de backup alterada para: {backup_config.get_frequencia_display()}")

        elif action == 'trigger_backup':
            try:
                backup_dir = os.path.join(settings.BASE_DIR, 'backups')
                if not os.path.exists(backup_dir):
                    os.makedirs(backup_dir)
                
                filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                filepath = os.path.join(backup_dir, filename)
                
                with open(filepath, 'w') as f:
                    call_command('dumpdata', indent=2, stdout=f)
                
                backup_config.ultimo_backup = timezone.now()
                backup_config.save()
                messages.success(request, f"Backup realizado com sucesso: {filename}")
            except Exception as e:
                messages.error(request, f"Erro ao realizar backup: {str(e)}")

        elif action == 'delete_slide':
            slide_id = request.POST.get('slide_id')
            slide = get_object_or_404(Slideshow, id=slide_id)
            slide.delete()
            messages.success(request, "Slide removido com sucesso!")
            
        return redirect('configuracoes_sistema')
        
    return render(request, 'core/configuracoes_sistema.html', {
        'slides': slides,
        'config': config
    })
    avisos = Notificacao.objects.filter(
        Q(global_notificacao=True) | Q(destinatarios=request.user),
        ativa=True
    ).distinct().order_by('-data_criacao')
    
    context = {
        'avisos': avisos
    }
    return render(request, 'core/quadro_avisos.html', context)

@login_required
def cursos_disciplinas(request):
    """View para gerenciar cursos e disciplinas com suporte AJAX"""
    from .models import Disciplina
    
    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            acao = request.POST.get('acao')
            
            if acao == 'criar_curso':
                try:
                    codigo = request.POST.get('codigo')
                    nome = request.POST.get('nome')
                    vagas = int(request.POST.get('vagas', 30))
                    duracao = int(request.POST.get('duracao_meses', 12))
                    nota_minima = request.POST.get('nota_minima', '10.00')
                    
                    if Curso.objects.filter(codigo=codigo).exists():
                        return JsonResponse({'success': False, 'message': 'Código de curso já existe!'})
                    
                    curso = Curso.objects.create(
                        codigo=codigo,
                        nome=nome,
                        vagas=vagas,
                        duracao_meses=duracao,
                        nota_minima=nota_minima
                    )
                    return JsonResponse({
                        'success': True,
                        'message': f'Curso "{nome}" criado com sucesso!',
                        'curso': {
                            'id': curso.id,
                            'codigo': curso.codigo,
                            'nome': curso.nome,
                            'vagas': curso.vagas,
                            'nota_minima': str(curso.nota_minima),
                            'duracao': curso.get_duracao_meses_display()
                        }
                    })
                except Exception as e:
                    return JsonResponse({'success': False, 'message': str(e)})
            
            elif acao == 'editar_curso':
                try:
                    curso_id = int(request.POST.get('curso_id'))
                    curso = Curso.objects.get(id=curso_id)
                    curso.codigo = request.POST.get('codigo', curso.codigo)
                    curso.nome = request.POST.get('nome', curso.nome)
                    curso.vagas = int(request.POST.get('vagas', curso.vagas))
                    curso.duracao_meses = int(request.POST.get('duracao_meses', curso.duracao_meses))
                    curso.nota_minima = request.POST.get('nota_minima', curso.nota_minima)
                    curso.save()
                    return JsonResponse({'success': True, 'message': 'Curso atualizado com sucesso!'})
                except Exception as e:
                    return JsonResponse({'success': False, 'message': str(e)})
            
            elif acao == 'deletar_curso':
                try:
                    curso_id = int(request.POST.get('curso_id'))
                    curso = Curso.objects.get(id=curso_id)
                    nome = curso.nome
                    curso.delete()
                    return JsonResponse({'success': True, 'message': f'Curso "{nome}" deletado!'})
                except Exception as e:
                    return JsonResponse({'success': False, 'message': str(e)})
            
            elif acao == 'criar_disciplina':
                try:
                    from .models import Disciplina
                    curso_id = int(request.POST.get('curso_id'))
                    nome = request.POST.get('nome')
                    carga_horaria = int(request.POST.get('carga_horaria', 40))
                    
                    disciplina = Disciplina.objects.create(
                        curso_id=curso_id,
                        nome=nome,
                        carga_horaria=carga_horaria
                    )
                    return JsonResponse({'success': True, 'message': f'Disciplina "{nome}" criada com sucesso!'})
                except Exception as e:
                    return JsonResponse({'success': False, 'message': str(e)})
            
            elif acao == 'toggle_curso':
                try:
                    curso_id = int(request.POST.get('curso_id'))
                    curso = Curso.objects.get(id=curso_id)
                    curso.ativo = not curso.ativo
                    curso.save()
                    status_texto = "Ativado" if curso.ativo else "Desativado"
                    return JsonResponse({'success': True, 'message': f'Curso {status_texto}!', 'ativo': curso.ativo})
                except Exception as e:
                    return JsonResponse({'success': False, 'message': str(e)})
    
    cursos = Curso.objects.all()
    from .models import Disciplina
    disciplinas = Disciplina.objects.all()
    
    context = {
        'cursos': cursos,
        'disciplinas': disciplinas,
        'duracao_choices': Curso.DURACAO_CHOICES,
        'active': 'cursos'
    }
    return render(request, 'core/cursos_disciplinas.html', context)

@login_required
def grelha_curricular(request):
    """View para exibir grelha curricular"""
    context = {'active': 'grelha'}
    return render(request, 'core/grelha_curricular.html', context)

@login_required
def cronograma_academico(request):
    """View para exibir cronograma acadêmico"""
    context = {'active': 'cronograma'}
    return render(request, 'core/cronograma_academico.html', context)

@login_required
def periodo_letivo(request):
    """View para gerenciar período letivo"""
    context = {'active': 'periodo'}
    return render(request, 'core/periodo_letivo.html', context)

@login_required
def horarios(request):
    """View para gerenciar horários"""
    context = {'active': 'horarios'}
    return render(request, 'core/horarios.html', context)

@login_required
def titulos_academicos(request):
    """View para gerenciar títulos acadêmicos"""
    context = {'active': 'titulos'}
    return render(request, 'core/titulos_academicos.html', context)

@login_required
def modelo_avaliacao(request):
    """View para gerenciar modelo de avaliação"""
    context = {'active': 'modelo'}
    return render(request, 'core/modelo_avaliacao.html', context)

@login_required
def syllabus(request):
    """View para gerenciar syllabus acadêmico"""
    context = {'active': 'syllabus'}
    return render(request, 'core/syllabus.html', context)

@login_required
def gestao_estudantes(request):
    """View para página principal de gestão de estudantes"""
    return render(request, 'core/gestao_estudantes.html')

@login_required
def admissao(request):
    """View para admissão de estudantes"""
    context = {}
    return render(request, 'core/admissao_view.html', context)

@login_required
def matricula(request):
    """View para matrícula de estudantes"""
    context = {}
    return render(request, 'core/matricula_view.html', context)

@login_required
def lista_estudantes(request):
    """View para lista de estudantes"""
    context = {}
    return render(request, 'core/lista_estudantes_view.html', context)

@login_required
def assiduidade(request):
    """View para controle de assiduidade"""
    context = {}
    return render(request, 'core/assiduidade_view.html', context)

@login_required
def certificados(request):
    """View para gerenciar certificados"""
    context = {}
    return render(request, 'core/certificados_view.html', context)

@login_required
def historico(request):
    """View para histórico escolar"""
    context = {}
    return render(request, 'core/historico_view.html', context)

@login_required
def materiais(request):
    """View para materiais de apoio"""
    context = {}
    return render(request, 'core/materiais_view.html', context)

@login_required
def solicitacao_docs(request):
    """View para solicitação de documentos"""
    context = {}
    return render(request, 'core/solicitacao_docs_view.html', context)

@login_required
def atividades_extracurriculares(request):
    """View para atividades extracurriculares"""
    context = {}
    return render(request, 'core/atividades_extracurriculares_view.html', context)

@login_required
def gestao_docentes(request):
    """View para página principal de gestão de docentes"""
    return render(request, 'core/gestao_docentes.html')

@login_required
def cadastro_professores(request):
    """View para cadastro e gestão de professores"""
    context = {}
    return render(request, 'core/cadastro_professores_view.html', context)

@login_required
def atribuicao_turmas(request):
    """View para atribuição de turmas e disciplinas"""
    context = {}
    return render(request, 'core/atribuicao_turmas_view.html', context)

@login_required
def assiduidade_docentes(request):
    """View para assiduidade de docentes"""
    context = {}
    return render(request, 'core/assiduidade_docentes_view.html', context)

@login_required
def gestao_licencas(request):
    """View para gestão de licenças"""
    context = {}
    return render(request, 'core/gestao_licencas_view.html', context)

@login_required
def avaliacao_desempenho(request):
    """View para avaliação de desempenho"""
    context = {}
    return render(request, 'core/avaliacao_desempenho_view.html', context)

@login_required
def gestao_administrativa(request):
    """View para página principal de gestão administrativa"""
    return render(request, 'core/gestao_administrativa.html')

@login_required
def painel_admin(request):
    """View para painel administrativo"""
    context = {}
    return render(request, 'core/painel_admin_view.html', context)

@login_required
def recursos_humanos(request):
    """View para recursos humanos"""
    context = {}
    return render(request, 'core/recursos_humanos_view.html', context)

@login_required
def departamentos(request):
    """View para departamentos"""
    context = {}
    return render(request, 'core/departamentos_view.html', context)

@login_required
def recrutamento(request):
    """View para recrutamento"""
    context = {}
    return render(request, 'core/recrutamento_view.html', context)

@login_required
def gestao_tarefas(request):
    """View para gestão de tarefas"""
    context = {}
    return render(request, 'core/gestao_tarefas_view.html', context)

@login_required
def gestao_eventos(request):
    """View para gestão de eventos"""
    context = {}
    return render(request, 'core/gestao_eventos_view.html', context)

@login_required
def gestao_financeira(request):
    """View para página principal de gestão financeira"""
    return render(request, 'core/gestao_financeira.html')

@login_required
def faturas_pagamentos(request):
    """View para faturas e pagamentos"""
    context = {}
    return render(request, 'core/faturas_pagamentos_view.html', context)

@login_required
def relatorios_financeiros(request):
    """View para relatórios financeiros"""
    context = {}
    return render(request, 'core/relatorios_financeiros_view.html', context)

@login_required
def gestao_despesas(request):
    """View para gestão de despesas"""
    context = {}
    return render(request, 'core/gestao_despesas_view.html', context)

@login_required
def bolsas_beneficios(request):
    """View para bolsas e benefícios"""
    context = {}
    return render(request, 'core/bolsas_beneficios_view.html', context)

@login_required
def pagamento_online(request):
    """View para pagamento online"""
    context = {}
    return render(request, 'core/pagamento_online_view.html', context)

@login_required
def gestao_recursos(request):
    """View para página principal de gestão de recursos"""
    return render(request, 'core/gestao_recursos.html')

@login_required
def biblioteca(request):
    """View para biblioteca"""
    context = {}
    return render(request, 'core/biblioteca_view.html', context)

@login_required
def laboratorios(request):
    """View para laboratórios"""
    context = {}
    return render(request, 'core/laboratorios_view.html', context)

@login_required
def transporte(request):
    """View para transporte escolar"""
    context = {}
    return render(request, 'core/transporte_view.html', context)

@login_required
def dormitorios(request):
    """View para dormitórios"""
    context = {}
    return render(request, 'core/dormitorios_view.html', context)

@login_required
def infraestrutura(request):
    """View para infraestrutura"""
    context = {}
    return render(request, 'core/infraestrutura_view.html', context)

@login_required
@admin_or_tecnico
def gestao_documentos(request):
    """View principal de gestão de documentos"""
    documentos = Documento.objects.all().order_by('-data_criacao')
    
    # Buscar por termo
    q = request.GET.get('q', '')
    if q:
        documentos = documentos.filter(titulo__icontains=q) | documentos.filter(descricao__icontains=q)
    
    # Processar ações POST (upload ou delete)
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # Deletar documento
        if action == 'delete':
            doc_id = request.POST.get('doc_id')
            try:
                doc_delete = Documento.objects.get(id=doc_id)
                titulo_delete = doc_delete.titulo
                doc_delete.delete()
                messages.success(request, f"Documento '{titulo_delete}' eliminado com sucesso!")
                
                # Se for AJAX, retornar JSON
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'success', 'message': 'Documento eliminado'})
                return redirect('gestao_documentos')
            except Documento.DoesNotExist:
                messages.error(request, "Documento não encontrado.")
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'status': 'error', 'message': 'Documento não encontrado'}, status=404)
                return redirect('gestao_documentos')
        
        # Upload de documento
        titulo = request.POST.get('titulo')
        descricao = request.POST.get('descricao', '')
        arquivo = request.FILES.get('arquivo')
        
        # Verificar AJAX
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        
        try:
            if not titulo:
                if is_ajax:
                    return JsonResponse({'status': 'error', 'message': 'Título é obrigatório'}, status=400)
                messages.error(request, "Preencha o título.")
                return redirect('gestao_documentos')
            
            documento = Documento.objects.create(
                titulo=titulo,
                secao='outra',
                conteudo='',
                descricao=descricao,
                criado_por=request.user,
                ativo=True
            )
            
            # Se houver arquivo, salvar como upload
            if arquivo:
                documento.arquivo_upload = arquivo
                documento.save()
            
            messages.success(request, f"Documento '{titulo}' criado com sucesso!")
            
            # Se for AJAX, retornar JSON com o ID do documento
            if is_ajax:
                return JsonResponse({'status': 'success', 'message': 'Documento criado', 'doc_id': documento.id})
            
            # Redirecionar para a página com o documento selecionado
            from django.http import HttpResponseRedirect
            from django.urls import reverse
            return HttpResponseRedirect(reverse('gestao_documentos') + f'?id={documento.id}')
        except Exception as e:
            if is_ajax:
                return JsonResponse({'status': 'error', 'message': f'Erro no upload: {str(e)}'}, status=500)
            messages.error(request, f"Erro no upload: {str(e)}")
            return redirect('gestao_documentos')
            
    context = {
        'documentos': documentos,
    }
    return render(request, 'core/gestao_documentos.html', context)

@login_required
def documento_criar(request):
    """Criar novo documento template"""
    if request.method == 'POST':
        documento = Documento(
            titulo=request.POST.get('titulo'),
            secao=request.POST.get('secao'),
            conteudo=request.POST.get('conteudo'),
            descricao=request.POST.get('descricao', ''),
            ativo='ativo' in request.POST,
            criado_por=request.user
        )
        documento.save()
        messages.success(request, f'Documento "{documento.titulo}" criado com sucesso!')
        return redirect('gestao_documentos')
    
    return render(request, 'core/documento_form.html', {
        'secoes': Documento.SECAO_CHOICES,
        'variaveis': Documento.obter_variaveis_disponiveis(None)
    })

@login_required
def documento_editar(request, documento_id):
    """Editar documento existente"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    if request.method == 'POST':
        documento.titulo = request.POST.get('titulo')
        documento.secao = request.POST.get('secao')
        documento.conteudo = request.POST.get('conteudo')
        documento.descricao = request.POST.get('descricao', '')
        documento.ativo = 'ativo' in request.POST
        documento.save()
        messages.success(request, f'Documento "{documento.titulo}" atualizado com sucesso!')
        return redirect('gestao_documentos')
    
    return render(request, 'core/documento_form.html', {
        'documento': documento,
        'secoes': Documento.SECAO_CHOICES,
        'variaveis': documento.obter_variaveis_disponiveis()
    })

@login_required
def documento_deletar(request, documento_id):
    """Deletar documento"""
    documento = get_object_or_404(Documento, id=documento_id)
    titulo = documento.titulo
    documento.delete()
    messages.success(request, f'Documento "{titulo}" deletado com sucesso!')
    return redirect('gestao_documentos')

@login_required
def documento_visualizar(request, documento_id):
    """Visualizar/pré-visualizar documento"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    # Dados de exemplo para preview
    dados_exemplo = {
        'nome': 'João Silva Santos',
        'bilhete_identidade': '1234567890123',
        'email': 'joao@example.com',
        'telefone': '244999999999',
        'data_nascimento': '1990-05-15',
        'curso': 'Engenharia de Software',
        'numero_inscricao': 'INS-000001',
        'data_inscricao': date.today().strftime('%d/%m/%Y'),
        'data_hoje': date.today().strftime('%d/%m/%Y'),
        'nome_escola': 'Instituto Superior Técnico',
        'endereco': 'Rua Principal, 123',
        'sexo': 'Masculino',
        'estado_civil': 'Solteiro',
        'nacionalidade': 'Angolano',
        'local_nascimento': 'Luanda',
    }
    
    conteudo_renderizado = documento.renderizar(dados_exemplo)
    
    return render(request, 'core/documento_visualizar.html', {
        'documento': documento,
        'conteudo': conteudo_renderizado,
        'dados_exemplo': dados_exemplo
    })

def gerar_pdf_documento(request, documento_id, inscricao_id=None):
    """Gerar PDF de um documento com dados reais"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    if inscricao_id:
        inscricao = get_object_or_404(Inscricao, id=inscricao_id)
        config = ConfiguracaoEscola.objects.first()
        
        # Preparar dados da inscrição para o documento
        dados = {
            'nome': inscricao.nome_completo,
            'bilhete_identidade': inscricao.bilhete_identidade,
            'email': inscricao.email,
            'telefone': inscricao.telefone,
            'data_nascimento': inscricao.data_nascimento.strftime('%d/%m/%Y'),
            'curso': inscricao.curso.nome,
            'numero_inscricao': inscricao.numero_inscricao,
            'data_inscricao': inscricao.data_inscricao.strftime('%d/%m/%Y'),
            'data_hoje': date.today().strftime('%d/%m/%Y'),
            'nome_escola': config.nome_escola if config else 'SIDTIP-CIMETOX',
            'endereco': inscricao.endereco,
            'sexo': dict(Inscricao._meta.get_field('sexo').choices).get(inscricao.sexo, ''),
            'estado_civil': dict(Inscricao._meta.get_field('estado_civil').choices).get(inscricao.estado_civil, ''),
            'nacionalidade': inscricao.nacionalidade,
            'local_nascimento': inscricao.local_nascimento,
        }
    else:
        # Dados de exemplo se não houver inscrição
        dados = {
            'nome': 'Exemplo de Nome',
            'bilhete_identidade': '0000000000000',
            'email': 'exemplo@example.com',
            'telefone': '244999999999',
            'data_nascimento': date.today().strftime('%d/%m/%Y'),
            'curso': 'Curso de Exemplo',
            'numero_inscricao': 'INS-000000',
            'data_inscricao': date.today().strftime('%d/%m/%Y'),
            'data_hoje': date.today().strftime('%d/%m/%Y'),
            'nome_escola': 'SIDTIP-CIMETOX',
            'endereco': 'Endereço de Exemplo',
            'sexo': 'M',
            'estado_civil': 'S',
            'nacionalidade': 'Angolana',
            'local_nascimento': 'Luanda',
        }
    
    # Gerar PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    story = []
    styles = getSampleStyleSheet()
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor='#000000',
        spaceAfter=8,
        alignment=TA_LEFT
    )
    
    conteudo_renderizado = documento.renderizar(dados)
    
    for linha in conteudo_renderizado.split('\n'):
        if linha.strip():
            story.append(Paragraph(linha, normal_style))
    
    story.append(Spacer(1, 1*cm))
    
    doc.build(story)
    
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="{documento.titulo.replace(" ", "_")}.pdf"'
    
    return response

@login_required
def arquivo_documento(request, documento_id):
    """Serve arquivo uploaded de um documento"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    if documento.arquivo_upload:
        file_path = documento.arquivo_upload.path
        file_name = documento.arquivo_upload.name.split('/')[-1]
        
        try:
            with open(file_path, 'rb') as f:
                # Detectar tipo de arquivo
                if file_name.lower().endswith('.pdf'):
                    content_type = 'application/pdf'
                elif file_name.lower().endswith(('.doc', '.docx')):
                    content_type = 'application/msword'
                elif file_name.lower().endswith(('.xls', '.xlsx')):
                    content_type = 'application/vnd.ms-excel'
                elif file_name.lower().endswith('.txt'):
                    content_type = 'text/plain'
                else:
                    content_type = 'application/octet-stream'
                
                response = HttpResponse(f.read(), content_type=content_type)
                response['Content-Disposition'] = f'inline; filename="{file_name}"'
                return response
        except FileNotFoundError:
            return HttpResponse("Arquivo não encontrado", status=404)
    else:
        return HttpResponse("Nenhum arquivo associado a este documento", status=404)

@login_required
def get_documento_json(request, documento_id):
    """Retorna dados do documento em JSON para carregar dinamicamente"""
    documento = get_object_or_404(Documento, id=documento_id)
    
    # Preparar dados do documento
    documento_data = {
        'id': documento.id,
        'titulo': documento.titulo,
        'descricao': documento.descricao,
        'data_criacao': documento.data_criacao.strftime('%d/%m/%Y %H:%M'),
        'tem_arquivo': bool(documento.arquivo_upload),
        'nome_arquivo': '',
        'eh_pdf': False,
        'url_arquivo': '',
    }
    
    if documento.arquivo_upload:
        arquivo_nome = documento.arquivo_upload.name
        documento_data['nome_arquivo'] = arquivo_nome.split('/')[-1]
        documento_data['eh_pdf'] = arquivo_nome.lower().endswith('.pdf')
        documento_data['url_arquivo'] = request.build_absolute_uri(reverse('arquivo_documento', args=[documento.id]))
    
    return JsonResponse(documento_data)
# ============= GESTÃO DE CURSOS =============

@login_required
def listar_cursos(request):
    """Lista todos os cursos cadastrados"""
    perfil = getattr(request.user, 'perfil', None)
    if not request.user.is_staff and not (perfil and perfil.nivel_acesso in ['admin', 'super_admin']):
        messages.error(request, 'Acesso negado.')
        return redirect('painel_principal')
    cursos = Curso.objects.all()
    return render(request, 'core/cursos/listar_cursos.html', {
        'cursos': cursos,
        'total_cursos': cursos.count(),
    })

@login_required
def criar_curso(request):
    """Cria um novo curso"""
    perfil = getattr(request.user, 'perfil', None)
    if not request.user.is_staff and not (perfil and perfil.nivel_acesso in ['admin', 'super_admin']):
        messages.error(request, 'Acesso negado.')
        return redirect('listar_cursos')
    if request.method == 'POST':
        try:
            codigo = request.POST.get('codigo')
            nome = request.POST.get('nome')
            descricao = request.POST.get('descricao', '')
            vagas = int(request.POST.get('vagas', 0))
            duracao_meses = int(request.POST.get('duracao_meses', 12))
            nota_minima = request.POST.get('nota_minima', '10.00')
            
            if Curso.objects.filter(codigo=codigo).exists():
                messages.error(request, 'Curso com este código já existe!')
                return render(request, 'core/cursos/curso_form.html')
            
            curso = Curso.objects.create(
                codigo=codigo,
                nome=nome,
                descricao=descricao,
                vagas=vagas,
                duracao_meses=duracao_meses,
                nota_minima=nota_minima,
                ativo=True
            )
            
            messages.success(request, f'Curso "{curso.nome}" cadastrado com sucesso!')
            return redirect('listar_cursos')
        except Exception as e:
            messages.error(request, f'Erro ao criar curso: {str(e)}')
    
    return render(request, 'core/cursos/curso_form.html', {
        'duracao_choices': Curso.DURACAO_CHOICES,
    })

@login_required
def detalhe_curso(request, curso_id):
    """Exibe detalhes de um curso"""
    curso = get_object_or_404(Curso, id=curso_id)
    inscricoes = curso.inscricoes.all()
    
    return render(request, 'core/cursos/detalhe_curso.html', {
        'curso': curso,
        'inscricoes': inscricoes,
        'total_inscricoes': inscricoes.count(),
        'total_aprovados': inscricoes.filter(aprovado=True).count(),
        'vagas_disponiveis': curso.vagas_disponiveis(),
    })

@login_required
def editar_curso(request, curso_id):
    """Edita um curso existente"""
    perfil = getattr(request.user, 'perfil', None)
    if not request.user.is_staff and not (perfil and perfil.nivel_acesso in ['admin', 'super_admin']):
        messages.error(request, 'Acesso negado.')
        return redirect('listar_cursos')
    curso = get_object_or_404(Curso, id=curso_id)
    
    if request.method == 'POST':
        try:
            curso.codigo = request.POST.get('codigo', curso.codigo)
            curso.nome = request.POST.get('nome', curso.nome)
            curso.descricao = request.POST.get('descricao', curso.descricao)
            curso.vagas = int(request.POST.get('vagas', curso.vagas))
            curso.duracao_meses = int(request.POST.get('duracao_meses', curso.duracao_meses))
            curso.nota_minima = request.POST.get('nota_minima', curso.nota_minima)
            curso.ativo = request.POST.get('ativo') == 'on'
            
            curso.save()
            messages.success(request, f'Curso "{curso.nome}" atualizado com sucesso!')
            return redirect('detalhe_curso', curso_id=curso.id)
        except Exception as e:
            messages.error(request, f'Erro ao editar curso: {str(e)}')
    
    return render(request, 'core/cursos/curso_form.html', {
        'curso': curso,
        'duracao_choices': Curso.DURACAO_CHOICES,
        'edicao': True,
    })

@login_required
def deletar_curso(request, curso_id):
    """Deleta um curso"""
    perfil = getattr(request.user, 'perfil', None)
    if not request.user.is_staff and not (perfil and perfil.nivel_acesso in ['admin', 'super_admin']):
        messages.error(request, 'Acesso negado.')
        return redirect('listar_cursos')
    curso = get_object_or_404(Curso, id=curso_id)
    
    if request.method == 'POST':
        nome = curso.nome
        curso.delete()
        messages.success(request, f'Curso "{nome}" deletado com sucesso!')
        return redirect('listar_cursos')
    
    return render(request, 'core/cursos/confirmar_deletar.html', {
        'curso': curso,
    })

# ============================
# GESTÃO DE UTILIZADORES
# ============================

@login_required
def listar_utilizadores(request):
    """Lista todos os utilizadores do sistema"""
    # Verificar se é admin ou super_admin
    perfil = getattr(request.user, 'perfil', None)
    if not request.user.is_staff and not (perfil and perfil.nivel_acesso in ['admin', 'super_admin']):
        messages.error(request, 'Acesso negado. Apenas administradores podem acessar esta página.')
        return redirect('painel_principal')
    
    utilizadores = User.objects.all().prefetch_related('perfil').order_by('-date_joined')
    
    # Filtro por nível de acesso
    nivel_filtro = request.GET.get('nivel', '')
    if nivel_filtro:
        utilizadores = utilizadores.filter(perfil__nivel_acesso=nivel_filtro)
    
    # Filtro por status
    ativo_filtro = request.GET.get('ativo', '')
    if ativo_filtro == 'sim':
        utilizadores = utilizadores.filter(is_active=True).exclude(perfil__nivel_acesso='pendente')
    elif ativo_filtro == 'nao':
        utilizadores = utilizadores.filter(is_active=False)
    elif ativo_filtro == 'pendente':
        utilizadores = utilizadores.filter(perfil__nivel_acesso='pendente')
    
    contexto = {
        'utilizadores': utilizadores,
        'niveis_acesso': PerfilUsuario.NIVEL_ACESSO_CHOICES,
        'nivel_filtro': nivel_filtro,
        'ativo_filtro': ativo_filtro,
    }
    return render(request, 'core/utilizadores/listar.html', contexto)

@login_required
def criar_utilizador(request):
    """Cria novo utilizador via AJAX/Modal"""
    perfil_req = getattr(request.user, 'perfil', None)
    if not request.user.is_superuser and not (perfil_req and perfil_req.nivel_acesso == 'super_admin'):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'error': 'Acesso negado.'})
        messages.error(request, 'Acesso negado. Apenas Super Administradores podem criar utilizadores.')
        return redirect('listar_utilizadores')
    
    if request.method == 'POST':
        try:
            username = request.POST.get('username')
            email = request.POST.get('email')
            first_name = request.POST.get('first_name', '')
            last_name = request.POST.get('last_name', '')
            password = request.POST.get('password')
            nivel_acesso = request.POST.get('nivel_acesso', 'pendente')
            telefone = request.POST.get('telefone', '')
            
            # Validar
            if User.objects.filter(username=username).exists():
                return JsonResponse({'success': False, 'error': 'Utilizador já existe!'})
            
            # Criar utilizador
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                is_active=True,
                is_staff=(nivel_acesso in ['admin', 'super_admin']),
                is_superuser=(nivel_acesso == 'super_admin')
            )
            
            # Criar/atualizar perfil
            perfil, _ = PerfilUsuario.objects.get_or_create(user=user)
            perfil.nivel_acesso = nivel_acesso
            perfil.telefone = telefone
            perfil.ativo = True
            perfil.save()

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                messages.success(request, f'Utilizador "{username}" criado com sucesso!')
                return JsonResponse({'success': True})
            
            messages.success(request, f'Utilizador "{username}" criado com sucesso!')
            return redirect('listar_utilizadores')
        except Exception as e:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': str(e)})
            messages.error(request, f'Erro ao criar utilizador: {str(e)}')
    
    return redirect('listar_utilizadores')

@login_required
def editar_utilizador(request, user_id):
    """Edita um utilizador existente via AJAX"""
    perfil_req = getattr(request.user, 'perfil', None)
    if not request.user.is_superuser and not (perfil_req and perfil_req.nivel_acesso == 'super_admin'):
        return JsonResponse({'success': False, 'error': 'Acesso negado.'})
    
    user = get_object_or_404(User, id=user_id)
    perfil = user.perfil
    
    if request.method == 'POST':
        try:
            user.email = request.POST.get('email', user.email)
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.is_active = request.POST.get('is_active') == 'on'
            
            nivel_acesso = request.POST.get('nivel_acesso', perfil.nivel_acesso)
            user.is_staff = (nivel_acesso in ['admin', 'super_admin', 'secretario_academico', 'daac', 'financeiro', 'rh', 'bibliotecario'])
            user.is_superuser = (nivel_acesso == 'super_admin')
            
            user.save()
            
            perfil.nivel_acesso = nivel_acesso
            perfil.telefone = request.POST.get('telefone', perfil.telefone)
            perfil.ativo = user.is_active
            perfil.save()
            
            nova_password = request.POST.get('password', '')
            if nova_password:
                user.set_password(nova_password)
                user.save()
            
            messages.success(request, f'Utilizador "{user.username}" atualizado com sucesso!')
            return JsonResponse({'success': True, 'message': f'Utilizador "{user.username}" atualizado!'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    # Se for GET, retorna os dados para o modal
    return JsonResponse({
        'success': True,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'nivel_acesso': perfil.nivel_acesso,
            'telefone': perfil.telefone,
            'is_active': user.is_active
        }
    })

@login_required
def deletar_utilizador(request, user_id):
    """Deleta um utilizador"""
    perfil_req = getattr(request.user, 'perfil', None)
    if not request.user.is_superuser and not (perfil_req and perfil_req.nivel_acesso == 'super_admin'):
        messages.error(request, 'Acesso negado. Apenas Super Administradores podem deletar utilizadores.')
        return redirect('listar_utilizadores')
    
    user = get_object_or_404(User, id=user_id)
    
    # Não permitir deletar a si mesmo
    if user.id == request.user.id:
        messages.error(request, 'Não pode deletar sua própria conta!')
        return redirect('listar_utilizadores')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'Utilizador "{username}" deletado com sucesso!')
        return redirect('listar_utilizadores')
    
    return render(request, 'core/utilizadores/confirmar_deletar.html', {
        'user': user,
    })

@login_required
def ativar_utilizador(request, user_id):
    """Ativa/Desativa um utilizador"""
    perfil_req = getattr(request.user, 'perfil', None)
    if not request.user.is_superuser and not (perfil_req and perfil_req.nivel_acesso == 'super_admin'):
        return JsonResponse({'success': False, 'error': 'Acesso negado'})
    
    user = get_object_or_404(User, id=user_id)
    user.is_active = not user.is_active
    user.save()
    
    if hasattr(user, 'perfil'):
        user.perfil.ativo = user.is_active
        user.perfil.save()
    
    status = 'ativado' if user.is_active else 'desativado'
    messages.success(request, f'Utilizador {status} com sucesso!')
    return redirect('listar_utilizadores')

