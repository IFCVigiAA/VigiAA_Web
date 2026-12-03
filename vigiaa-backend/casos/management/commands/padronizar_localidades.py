from django.core.management.base import BaseCommand
from django.db import connections
from casos.models import SinonimoLocalidade
from casos.utils.normalizacao import (
    carregar_mapa_sinonimos,
    padronizar_bairro,
    padronizar_logradouro,
)

SINONIMOS_INICIAIS = [
    ("CAMBORIU", "bairro", "TABOLEIRO", "TABULEIRO"),
    ("CAMBORIU", "bairro", "CEDRO", "CEDROS"),
    ("CAMBORIU", "bairro", "CONDE", "CONDE VILA VERDE"),
    ("CAMBORIU", "bairro", "SAO FRANCISCO", "SAO FRANCISCO DE ASSIS"),
]

TABELAS_ALVO = [
    "casos_positivos",
    "focos_aedes",
    "pontos_estrategicos",
    "relat_arm",
    "ovitrampas",
]

CANDIDATOS_BAIRRO = ("bairro", "localidade")
CANDIDATOS_RUA = ("endereco", "rua_numero")


class Command(BaseCommand):
    help = "Cadastra sinônimos iniciais e padroniza bairros/endereços já salvos no banco oficial."

    def handle(self, *args, **options):
        for mun, tipo, var, oficial in SINONIMOS_INICIAIS:
            SinonimoLocalidade.objects.using("oficial").get_or_create(
                municipio=mun,
                tipo=tipo,
                termo_variacao=var,
                defaults={"termo_oficial": oficial},
            )

        mapa_bairros = carregar_mapa_sinonimos(tipo="bairro")
        mapa_ruas = carregar_mapa_sinonimos(tipo="logradouro")

        with connections["oficial"].cursor() as cursor:
            for tabela in TABELAS_ALVO:
                cursor.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public' AND table_name = %s
                    """,
                    [tabela],
                )
                colunas_reais = {row[0] for row in cursor.fetchall()}
                if not colunas_reais or "id" not in colunas_reais:
                    continue

                col_bairro = next((c for c in CANDIDATOS_BAIRRO if c in colunas_reais), None)
                col_rua = next((c for c in CANDIDATOS_RUA if c in colunas_reais), None)
                col_mun = "municipio" if "municipio" in colunas_reais else None

                if not col_bairro and not col_rua:
                    continue

                cols_select = ["id"]
                if col_bairro:
                    cols_select.append(col_bairro)
                if col_rua:
                    cols_select.append(col_rua)
                if col_mun:
                    cols_select.append(col_mun)

                cursor.execute(f"SELECT {', '.join(cols_select)} FROM {tabela}")
                linhas = cursor.fetchall()
                atualizados = 0

                for linha in linhas:
                    dados = dict(zip(cols_select, linha))
                    reg_id = dados["id"]
                    mun = dados.get(col_mun) if col_mun else "CAMBORIU"

                    sets = []
                    params = []

                    if col_bairro:
                        bairro_atual = dados[col_bairro]
                        novo_bairro = padronizar_bairro(
                            bairro_atual, municipio=mun, mapa_sinonimos=mapa_bairros
                        )
                        if novo_bairro != bairro_atual:
                            sets.append(f"{col_bairro} = %s")
                            params.append(novo_bairro)

                    if col_rua:
                        rua_atual = dados[col_rua]
                        if rua_atual:
                            nova_rua = padronizar_logradouro(
                                rua_atual, municipio=mun, mapa_sinonimos=mapa_ruas
                            )
                            if nova_rua != rua_atual:
                                sets.append(f"{col_rua} = %s")
                                params.append(nova_rua)

                    if sets:
                        params.append(reg_id)
                        cursor.execute(
                            f"UPDATE {tabela} SET {', '.join(sets)} WHERE id = %s",
                            params,
                        )
                        atualizados += 1

                self.stdout.write(
                    self.style.SUCCESS(f"{tabela}: {atualizados} registros padronizados.")
                )