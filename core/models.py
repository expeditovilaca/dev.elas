from django.db import models

class Personalidade(models.Model):
    nome = models.CharField(max_length=150, help_text="Ex: Augusta Ada King (Ada Lovelace)")
    titulo = models.CharField(max_length=200, help_text="Ex: A Primeira Programadora da História")
    categoria = models.CharField(max_length=100, default="História da Computação")
    imagem_url = models.URLField(
        default="https://upload.wikimedia.org/wikipedia/commons/a/a4/Ada_Lovelace_portrait.jpg"
    )
    nascimento = models.CharField(max_length=100, blank=True, help_text="Ex: 10 de dezembro de 1815")
    area = models.CharField(max_length=100, blank=True, help_text="Ex: Matemática e Computação")
    legado = models.CharField(max_length=200, blank=True, help_text="Ex: Primeiro algoritmo de computador (1843)")
    biografia = models.TextField()
    citacao = models.TextField(blank=True, help_text="Frase marcante (opcional)")
    destaque_principal = models.BooleanField(default=False, help_text="Marque para exibir no topo da tela Personalidades")
    criado_em = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.nome

class PioneiraEixo(models.Model):
    titulo = models.CharField(max_length=150, help_text="Ex: Ada Lovelace ou Eixo 1")
    categoria = models.CharField(max_length=100, help_text="Ex: Computação, Ciências Exatas")
    imagem_url = models.URLField(
        default="https://upload.wikimedia.org/wikipedia/commons/a/a4/Ada_Lovelace_portrait.jpg"
    )
    descricao = models.TextField(max_length=300)
    texto_botao = models.CharField(max_length=50, default="Ver Mais")
    link_destino = models.CharField(
        max_length=100, 
        default="/personalidade/",
        help_text="Rota interna (ex: /personalidade/, /indicadores/, /pesquisa/)"
    )
    ordem = models.PositiveIntegerField(default=1, help_text="Ordem de exibição na tela inicial")

    class Meta:
        ordering = ['ordem']

    def __str__(self):
        return f"{self.ordem} - {self.titulo}"