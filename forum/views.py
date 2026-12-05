from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Post, Comentario
from core.models import Personalidade, PioneiraEixo

def login_view(request):
    if request.method == 'POST':
        acao = request.POST.get('acao')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if acao == 'cadastrar':
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Este nome de usuário já existe.')
            else:
                user = User.objects.create_user(username=username, password=password)
                login(request, user)
                messages.success(request, f'Conta criada com sucesso! Bem-vinda(o), {user.username}.')
                return redirect('forum_lista')
        else:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Login realizado com sucesso! Olá, {user.username}.')
                return redirect('forum_lista')
            else:
                messages.error(request, 'Usuário ou senha inválidos.')

    return render(request, 'forum/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Você saiu da sua conta.')
    return redirect('home')

def forum_lista(request):
    if request.method == 'POST' and request.user.is_authenticated:
        titulo = request.POST.get('titulo', '').strip()
        categoria = request.POST.get('categoria', '').strip() or "Comunidade"
        imagem_url = request.POST.get('imagem_url', '').strip()
        conteudo = request.POST.get('conteudo', '').strip()
        
        Post.objects.create(
            titulo=titulo,
            categoria=categoria,
            imagem_url=imagem_url if imagem_url else "https://upload.wikimedia.org/wikipedia/commons/a/a4/Ada_Lovelace_portrait.jpg",
            conteudo=conteudo,
            autor=request.user
        )
        messages.success(request, 'Publicação criada com sucesso!')
        return redirect('forum_lista')

    posts = Post.objects.all().order_by('-criado_em')
    
    busca = request.GET.get('busca', '').strip()
    categoria_filtro = request.GET.get('categoria', '').strip()
    autora_filtro = request.GET.get('autora', '').strip()

    if busca:
        posts = posts.filter(
            Q(titulo__icontains=busca) | Q(conteudo__icontains=busca)
        )
    if categoria_filtro:
        posts = posts.filter(categoria__icontains=categoria_filtro)
    if autora_filtro:
        posts = posts.filter(autor__username=autora_filtro)

    paginator = Paginator(posts, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categorias_brutas = Post.objects.values_list('categoria', flat=True)
    categorias_disponiveis = sorted(list(set(c.strip() for c in categorias_brutas if c.strip())))
    autoras_disponiveis = User.objects.filter(post__isnull=False).distinct()

    return render(request, 'forum/forum_lista.html', {
        'page_obj': page_obj,
        'categorias_disponiveis': categorias_disponiveis,
        'autoras_disponiveis': autoras_disponiveis,
        'busca_atual': busca,
        'categoria_atual': categoria_filtro,
        'autora_atual': autora_filtro,
    })

def forum_detalhe(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST' and request.user.is_authenticated:
        texto = request.POST.get('texto')
        if texto:
            Comentario.objects.create(post=post, autor=request.user, texto=texto)
            messages.success(request, 'Comentário publicado com sucesso!')
        return redirect('forum_detalhe', post_id=post.id)

    return render(request, 'forum/forum_detalhe.html', {'post': post})

@login_required
def deletar_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user == post.autor or request.user.is_superuser or request.user.is_staff:
        post.delete()
        messages.success(request, 'Publicação excluída com sucesso!')
    else:
        messages.error(request, 'Você não tem permissão para excluir esta publicação.')
    
    if request.GET.get('next') == 'adm':
        return redirect('painel_adm')
    return redirect('forum_lista')

@login_required
def deletar_comentario(request, comentario_id):
    comentario = get_object_or_404(Comentario, id=comentario_id)
    post_id = comentario.post.id
    if request.user == comentario.autor or request.user.is_superuser or request.user.is_staff:
        comentario.delete()
        messages.success(request, 'Comentário excluído com sucesso!')
    else:
        messages.error(request, 'Você não tem permissão para excluir este comentário.')

    if request.GET.get('next') == 'adm':
        return redirect('painel_adm')
    return redirect('forum_detalhe', post_id=post_id)

@login_required
def painel_adm(request):
    if not (request.user.is_superuser or request.user.is_staff):
        messages.error(request, 'Acesso restrito a administradores.')
        return redirect('home')
        
    posts = Post.objects.all().order_by('-criado_em')
    comentarios = Comentario.objects.all().order_by('-criado_em')
    personalidades = Personalidade.objects.all().order_by('-destaque_principal', '-criado_em')
    pioneiras = PioneiraEixo.objects.all().order_by('ordem')
    
    return render(request, 'forum/painel_adm.html', {
        'posts': posts,
        'comentarios': comentarios,
        'personalidades': personalidades,
        'pioneiras': pioneiras,
    })

@login_required
def adm_salvar_personalidade(request, pers_id=None):
    if not (request.user.is_superuser or request.user.is_staff):
        return redirect('home')
        
    pers = get_object_or_404(Personalidade, id=pers_id) if pers_id else None
    
    if request.method == 'POST':
        if pers is None:
            pers = Personalidade()
        pers.nome = request.POST.get('nome')
        pers.titulo = request.POST.get('titulo')
        pers.categoria = request.POST.get('categoria') or "Ciência & Tecnologia"
        pers.imagem_url = request.POST.get('imagem_url') or "https://upload.wikimedia.org/wikipedia/commons/a/a4/Ada_Lovelace_portrait.jpg"
        pers.nascimento = request.POST.get('nascimento', '')
        pers.area = request.POST.get('area', '')
        pers.legado = request.POST.get('legado', '')
        pers.biografia = request.POST.get('biografia')
        pers.citacao = request.POST.get('citacao', '')
        pers.destaque_principal = bool(request.POST.get('destaque_principal'))
        pers.save()
        messages.success(request, 'Personalidade salva com sucesso!')
        return redirect('painel_adm')
        
    return render(request, 'forum/adm_editar_personalidade.html', {'pers': pers})

@login_required
def adm_deletar_personalidade(request, pers_id):
    if request.user.is_superuser or request.user.is_staff:
        pers = get_object_or_404(Personalidade, id=pers_id)
        pers.delete()
        messages.success(request, 'Personalidade removida com sucesso!')
    return redirect('painel_adm')

@login_required
def adm_salvar_pioneira(request, pion_id=None):
    if not (request.user.is_superuser or request.user.is_staff):
        return redirect('home')
        
    pion = get_object_or_404(PioneiraEixo, id=pion_id) if pion_id else None
    
    if request.method == 'POST':
        if pion is None:
            pion = PioneiraEixo()
        pion.titulo = request.POST.get('titulo')
        pion.categoria = request.POST.get('categoria')
        pion.imagem_url = request.POST.get('imagem_url') or "https://upload.wikimedia.org/wikipedia/commons/a/a4/Ada_Lovelace_portrait.jpg"
        pion.descricao = request.POST.get('descricao')
        pion.texto_botao = request.POST.get('texto_botao') or "Ver Mais"
        pion.link_destino = request.POST.get('link_destino') or "/personalidade/"
        pion.ordem = int(request.POST.get('ordem') or 1)
        pion.save()
        messages.success(request, 'Card de Pioneira/Eixo salvo com sucesso!')
        return redirect('painel_adm')
        
    return render(request, 'forum/adm_editar_pioneira.html', {'pion': pion})

@login_required
def adm_deletar_pioneira(request, pion_id):
    if request.user.is_superuser or request.user.is_staff:
        pion = get_object_or_404(PioneiraEixo, id=pion_id)
        pion.delete()
        messages.success(request, 'Card de Pioneira/Eixo removido com sucesso!')
    return redirect('painel_adm')