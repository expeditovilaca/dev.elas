# core/views.py
from django.shortcuts import render
from django.core.paginator import Paginator
from forum.models import Post
from .models import Personalidade, PioneiraEixo

def home(request):
    ultimos_posts = Post.objects.all().order_by('-criado_em')[:3]
    pioneiras = PioneiraEixo.objects.all()
    destaque = Personalidade.objects.filter(destaque_principal=True).first() or Personalidade.objects.first()
    return render(request, 'core/home.html', {
        'ultimos_posts': ultimos_posts,
        'pioneiras': pioneiras,
        'destaque': destaque,
    })

def pesquisa(request):
    return render(request, 'core/pesquisa.html')

def indicadores(request):
    return render(request, 'core/indicadores.html')

def personalidade(request):
    lista_personalidades = Personalidade.objects.all().order_by('-destaque_principal', '-criado_em')
    paginator = Paginator(lista_personalidades, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'core/personalidade.html', {'page_obj': page_obj})