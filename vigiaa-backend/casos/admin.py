from django.contrib import admin
from django.contrib import admin
from .models import (
    CasoPositivo,
    Foco,
    Armadilha,
    PontoEstrategico,
    Municipio,
    PerfilUsuario
)
@admin.register(Municipio)
class MunicipioAdmin(admin.ModelAdmin):
    list_display = ("nome", "uf", "codigo_ibge", "schema_nome", "ativo")

@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ("user",)
    filter_horizontal = ("municipios",)
    
    
admin.site.register(CasoPositivo)
admin.site.register(Foco)
admin.site.register(Armadilha)
admin.site.register(PontoEstrategico)
