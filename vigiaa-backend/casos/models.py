from django.contrib.gis.db import models
from django.db.models import Q
import os
from django.utils import timezone

class Caso(models.Model):
    cidade = models.CharField(max_length=100)
    quantidade = models.IntegerField()
    data = models.DateField()

    def __str__(self):
        return f"{self.cidade} - {self.data}"


class CasoPositivo(models.Model):
    local_atendimento = models.CharField(max_length=100, null=True, blank=True)
    notificacao = models.DateField(null=True, blank=True)
    inicio_sintomas = models.DateField(null=True, blank=True)
    sinan = models.BigIntegerField(null=True, blank=True)
    nome = models.CharField(max_length=150, null=True, blank=True)
    data_nasc = models.DateField(null=True, blank=True)
    sexo = models.CharField(max_length=20, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    bairro = models.CharField(max_length=100, null=True, blank=True)
    resultado = models.CharField(max_length=50, null=True, blank=True)
    situacao = models.CharField(max_length=50, null=True, blank=True)
    observacoes = models.TextField(null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        db_table = 'casos_positivos'
        constraints = [
            models.UniqueConstraint(
                fields=["hash_registro"],
                condition=Q(hash_registro__isnull=False),
                name="uq_casos_positivos_hash_registro",
            )
        ]

    def __str__(self):
        return f"SINAN {self.sinan}"


class Foco(models.Model):
    n_foco = models.CharField(max_length=50, null=True, blank=True)
    regional = models.CharField(max_length=100, null=True, blank=True)
    municipio = models.CharField(max_length=100, null=True, blank=True)
    localidade = models.CharField(max_length=100, null=True, blank=True)
    rua_numero = models.CharField(max_length=255, null=True, blank=True)
    complemento = models.CharField(max_length=100, null=True, blank=True)
    quarteirao = models.CharField(max_length=50, null=True, blank=True)
    imovel = models.CharField(max_length=100, null=True, blank=True)
    deposito = models.CharField(max_length=100, null=True, blank=True)
    tipo_atividade = models.CharField(max_length=100, null=True, blank=True)
    data_coleta = models.DateField(null=True, blank=True)
    data_entrada = models.DateField(null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    a_aegypti_form_aquaticas = models.IntegerField(default=0)
    a_albopictus_form_aquaticas = models.IntegerField(default=0)
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        db_table = 'focos_aedes'
        constraints = [
            models.UniqueConstraint(
                fields=["hash_registro"],
                condition=Q(hash_registro__isnull=False),
                name="uq_focos_aedes_hash_registro",
            )
        ]

    def __str__(self):
        return f"Foco {self.n_foco}"


class PontoEstrategico(models.Model):
    n_pe = models.CharField(max_length=50, null=True, blank=True)
    regional = models.CharField(max_length=100, null=True, blank=True)
    municipio = models.CharField(max_length=100, null=True, blank=True)
    localidade = models.CharField(max_length=100, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    complemento = models.CharField(max_length=100, null=True, blank=True)
    quarteiroes = models.CharField(max_length=50, null=True, blank=True)
    imovel = models.CharField(max_length=100, null=True, blank=True)
    deposito = models.CharField(max_length=100, null=True, blank=True)
    tipo_atividade = models.CharField(max_length=100, null=True, blank=True)
    data_coleta = models.DateField(null=True, blank=True)
    data_entrada = models.DateField(null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    a_aegypti_form_aquaticas = models.IntegerField(default=0)
    a_albopictus_form_aquaticas = models.IntegerField(default=0)
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        db_table = 'pontos_estrategicos'
        constraints = [
            models.UniqueConstraint(
                fields=["hash_registro"],
                condition=Q(hash_registro__isnull=False),
                name="uq_pontos_estrategicos_hash_registro",
            )
        ]

    def __str__(self):
        return f"Ponto {self.numero}"


class Armadilha(models.Model):
    numero = models.CharField(max_length=50)
    municipio = models.CharField(max_length=100)
    localidade = models.CharField(max_length=100)
    endereco = models.CharField(max_length=150)
    complemento = models.CharField(max_length=255, null=True, blank=True)
    quarteiroes = models.CharField(max_length=50)
    tipo_imovel = models.CharField(max_length=50)
    tipo_armadilha = models.CharField(max_length=50)
    geometry = models.PointField(srid=4674)
    hash_registro = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    class Meta:
        db_table = "relat_arm"
        constraints = [
            models.UniqueConstraint(
                fields=["hash_registro"],
                condition=Q(hash_registro__isnull=False),
                name="uq_relat_arm_hash_registro",
            )
        ]

    def __str__(self):
        return f"Armadilha {self.numero} - {self.tipo_armadilha}"


class LogSincronizacao(models.Model):
    tipo = models.CharField(max_length=50)
    nome_arquivo = models.CharField(max_length=255)
    hash = models.CharField(max_length=64)

    status = models.CharField(max_length=50, default="iniciando")
    progresso = models.IntegerField(default=0)
    mensagem = models.TextField(blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "logs_sincronizacao"

    def __str__(self):
        return f"{self.tipo} - {self.nome_arquivo}"

class CasoPositivoTemp(models.Model):
    local_atendimento = models.CharField(max_length=100, null=True, blank=True)
    notificacao = models.DateField(null=True, blank=True)
    inicio_sintomas = models.DateField(null=True, blank=True)
    sinan = models.BigIntegerField(null=True, blank=True)
    nome = models.CharField(max_length=150, null=True, blank=True)
    data_nasc = models.DateField(null=True, blank=True)
    sexo = models.CharField(max_length=20, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    bairro = models.CharField(max_length=100, null=True, blank=True)
    resultado = models.CharField(max_length=50, null=True, blank=True)
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    situacao = models.CharField(max_length=50, null=True, blank=True)
    observacoes = models.TextField(null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)

    class Meta:
        db_table = 'casos_positivos_temp'
        managed = False


class CasoPositivoTempGL(models.Model):
    local_atendimento = models.CharField(max_length=100, null=True, blank=True)
    notificacao = models.DateField(null=True, blank=True)
    inicio_sintomas = models.DateField(null=True, blank=True)
    sinan = models.BigIntegerField(null=True, blank=True)
    nome = models.CharField(max_length=150, null=True, blank=True)
    data_nasc = models.DateField(null=True, blank=True)
    sexo = models.CharField(max_length=20, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    bairro = models.CharField(max_length=100, null=True, blank=True)
    resultado = models.CharField(max_length=50, null=True, blank=True)
    situacao = models.CharField(max_length=50, null=True, blank=True)
    observacoes = models.TextField(null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)

    class Meta:
        db_table = 'casos_positivos_temp_gl'
        managed = False


class FocoTemp(models.Model):
    n_foco = models.CharField(max_length=50, null=True, blank=True)
    regional = models.CharField(max_length=100, null=True, blank=True)
    municipio = models.CharField(max_length=100, null=True, blank=True)
    localidade = models.CharField(max_length=100, null=True, blank=True)
    rua_numero = models.CharField(max_length=255, null=True, blank=True)
    complemento = models.CharField(max_length=100, null=True, blank=True)
    quarteirao = models.CharField(max_length=50, null=True, blank=True)
    imovel = models.CharField(max_length=100, null=True, blank=True)
    deposito = models.CharField(max_length=100, null=True, blank=True)
    tipo_atividade = models.CharField(max_length=100, null=True, blank=True)
    data_coleta = models.DateField(null=True, blank=True)
    data_entrada = models.DateField(null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    a_aegypti_form_aquaticas = models.IntegerField(default=0)
    a_albopictus_form_aquaticas = models.IntegerField(default=0)
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)

    class Meta:
        db_table = 'focos_aedes_temp'
        managed = False

class PontoEstrategicoTemp(models.Model):
    n_pe = models.CharField(max_length=50, null=True, blank=True)
    regional = models.CharField(max_length=100, null=True, blank=True)
    municipio = models.CharField(max_length=100, null=True, blank=True)
    localidade = models.CharField(max_length=100, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    complemento = models.CharField(max_length=100, null=True, blank=True)
    quarteiroes = models.CharField(max_length=50, null=True, blank=True)
    imovel = models.CharField(max_length=100, null=True, blank=True)
    deposito = models.CharField(max_length=100, null=True, blank=True)
    tipo_atividade = models.CharField(max_length=100, null=True, blank=True)
    data_coleta = models.DateField(null=True, blank=True)
    data_entrada = models.DateField(null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    a_aegypti_form_aquaticas = models.IntegerField(default=0)
    a_albopictus_form_aquaticas = models.IntegerField(default=0)
    latitude = models.CharField(max_length=50, null=True, blank=True)
    longitude = models.CharField(max_length=50, null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)

    class Meta:
        db_table = 'pontos_estrategicos_temp'
        managed = False



class ArmadilhaTemp(models.Model):
    numero = models.CharField(max_length=50, null=True, blank=True)
    municipio = models.CharField(max_length=100, null=True, blank=True)
    localidade = models.CharField(max_length=100, null=True, blank=True)
    endereco = models.CharField(max_length=150, null=True, blank=True)
    complemento = models.CharField(max_length=225, null=True, blank=True)
    quarteiroes = models.CharField(max_length=50, null=True, blank=True)
    tipo_imovel = models.CharField(max_length=50, null=True, blank=True)
    tipo_armadilha = models.CharField(max_length=50, null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True) 
    geometry = models.PointField(srid=4674, null=True, blank=True, editable=False)
    hash_registro = models.CharField(max_length=64, null=True, blank=True, db_index=True, editable=False)
    class Meta:
        db_table = "relat_arm_temp"
        managed = False

class Ovitrampa(models.Model):
    id_ovitrampa = models.CharField(max_length=50, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    numero = models.CharField(max_length=20, null=True, blank=True)
    complemento_tipo = models.CharField(max_length=100, null=True, blank=True)
    bairro = models.CharField(max_length=100, null=True, blank=True)
    localizacao = models.CharField(max_length=150, null=True, blank=True)
    setor_distrito = models.CharField(max_length=100, null=True, blank=True)
    responsavel = models.CharField(max_length=150, null=True, blank=True)
    quarteirao = models.CharField(max_length=50, null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    ovos_aegypti = models.IntegerField(null=True, blank=True, default=0)
    ovos_albopictus = models.IntegerField(null=True, blank=True, default=0)
    outros_ovos = models.IntegerField(null=True, blank=True, default=0)
    tipo = models.CharField(max_length=50, null=True, blank=True)
    acoes = models.TextField(null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True)
    hash_registro = models.CharField(max_length=64, null=True, blank=True, db_index=True)

    class Meta:
        db_table = "ovitrampas"
        managed = False


class OvitrampaTemp(models.Model):
    id_ovitrampa = models.CharField(max_length=50, null=True, blank=True)
    endereco = models.CharField(max_length=255, null=True, blank=True)
    numero = models.CharField(max_length=20, null=True, blank=True)
    complemento_tipo = models.CharField(max_length=100, null=True, blank=True)
    bairro = models.CharField(max_length=100, null=True, blank=True)
    localizacao = models.CharField(max_length=150, null=True, blank=True)
    setor_distrito = models.CharField(max_length=100, null=True, blank=True)
    responsavel = models.CharField(max_length=150, null=True, blank=True)
    quarteirao = models.CharField(max_length=50, null=True, blank=True)
    data_exame = models.DateField(null=True, blank=True)
    ovos_aegypti = models.IntegerField(null=True, blank=True, default=0)
    ovos_albopictus = models.IntegerField(null=True, blank=True, default=0)
    outros_ovos = models.IntegerField(null=True, blank=True, default=0)
    tipo = models.CharField(max_length=50, null=True, blank=True)
    latitude = models.CharField(max_length=100, null=True, blank=True)
    longitude = models.CharField(max_length=100, null=True, blank=True)
    acoes = models.TextField(null=True, blank=True)
    geometry = models.PointField(srid=4674, null=True, blank=True, editable=False)
    hash_registro = models.CharField(max_length=64, null=True, blank=True, db_index=True, editable=False)

    class Meta:
        db_table = "ovitrampas_temp"
        managed = False
    
def caminho_imagem_noticia(instance, filename):
    ext = os.path.splitext(filename)[1].lower() or '.jpg'
    nome = str(instance.id) if instance.id else timezone.now().strftime('%Y%m%d%H%M%S')
    return f'noticias/{nome}{ext}'


class Noticia(models.Model):
    title = models.CharField(max_length=255, verbose_name="Título")
    publication_date = models.DateTimeField(default=timezone.now, verbose_name="Data de Publicação")
    image = models.ImageField(upload_to=caminho_imagem_noticia, blank=True, null=True, verbose_name="Imagem")
    text = models.TextField(verbose_name="Conteúdo")
    expiration_date = models.DateTimeField(blank=True, null=True, verbose_name="Data de Expiração")

    class Meta:
        db_table = 'noticias'
        ordering = ['-publication_date']
        verbose_name = 'Notícia'
        verbose_name_plural = 'Notícias'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        imagem_nova = self.image if self.pk is None else None
        if self.pk is None and imagem_nova:
            self.image = None
            super().save(*args, **kwargs)
            self.image = imagem_nova
            super().save(update_fields=['image'])
        else:
            super().save(*args, **kwargs)
            
class SinonimoLocalidade(models.Model):
    TIPO_CHOICES = [
        ("bairro", "Bairro / Localidade"),
        ("logradouro", "Logradouro / Endereço"),
    ]

    municipio = models.CharField(
        max_length=120,
        blank=True,
        default="",
        help_text="Deixe vazio para valer em qualquer município ou informe em caixa alta sem acento (ex: CAMBORIU).",
    )
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default="bairro")
    termo_variacao = models.CharField(
        max_length=150,
        help_text="Texto como costuma vir errado (ex: TABOLEIRO, CONDE, CEDRO).",
    )
    termo_oficial = models.CharField(
        max_length=150,
        help_text="Nome padronizado oficial (ex: TABULEIRO, CONDE VILA VERDE, CEDROS).",
    )

    class Meta:
        verbose_name = "Sinônimo de Localidade"
        verbose_name_plural = "Sinônimos de Localidades"
        unique_together = ("municipio", "tipo", "termo_variacao")

    def save(self, *args, **kwargs):
        from casos.utils.normalizacao import limpar_texto_base
        self.municipio = limpar_texto_base(self.municipio)
        self.termo_variacao = limpar_texto_base(self.termo_variacao)
        self.termo_oficial = limpar_texto_base(self.termo_oficial)
        super().save(*args, **kwargs)

    def __str__(self):
        mun = self.municipio or "GERAL"
        return f"[{mun}] {self.termo_variacao} → {self.termo_oficial}"