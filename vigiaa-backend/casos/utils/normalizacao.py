import re
import unicodedata

PREFIXOS_LOGRADOURO = [
    (r"^R\.?\s+", "RUA "),
    (r"^AV\.?\s+", "AVENIDA "),
    (r"^AL\.?\s+", "ALAMEDA "),
    (r"^TV\.?\s+", "TRAVESSA "),
    (r"^TRV\.?\s+", "TRAVESSA "),
    (r"^EST\.?\s+", "ESTRADA "),
    (r"^ROD\.?\s+", "RODOVIA "),
    (r"^SER\.?\s+", "SERVIDAO "),
    (r"^PCA\.?\s+", "PRACA "),
    (r"^PR\.?\s+", "PRACA "),
]

VALORES_VAZIOS = {"", "NAN", "NONE", "NULL", "NA", "N A", "NAO INFORMADO", "SEM INFORMACAO"}


def limpar_texto_base(texto) -> str:
    """Remove acentos, caracteres de pontuação soltos, espaços duplos e coloca em caixa alta."""
    if texto is None:
        return ""
    s = str(texto).strip()
    if not s:
        return ""

    nfkd = unicodedata.normalize("NFKD", s)
    sem_acento = "".join(c for c in nfkd if not unicodedata.combining(c)).upper()

    # Troca pontuação por espaço (mantendo apenas letras, números, espaço e barra)
    limpo = re.sub(r"[^\w\s/]", " ", sem_acento)
    limpo = re.sub(r"\s+", " ", limpo).strip()
    return limpo


def carregar_mapa_sinonimos(tipo="bairro") -> dict:
    """
    Carrega os sinônimos do banco 'oficial' em memória: {(municipio, termo_variacao): termo_oficial}.
    """
    from casos.models import SinonimoLocalidade

    mapa = {}
    try:
        for item in SinonimoLocalidade.objects.using("oficial").filter(tipo=tipo):
            mapa[(item.municipio, item.termo_variacao)] = item.termo_oficial
    except Exception:
        # Caso a tabela ainda não tenha sido migrada
        pass
    return mapa


def padronizar_bairro(bairro, municipio="", mapa_sinonimos=None) -> str:
    """
    Padroniza nomes de bairros:
    - Tira acentos e espaços duplos (CONDE  VILA VERDE -> CONDE VILA VERDE)
    - Converte vazios, '..', '-' em 'NAO INFORMADO'
    - Aplica 'De-Para' configurado no banco (ex: TABOLEIRO -> TABULEIRO, CONDE -> CONDE VILA VERDE)
    """
    limpo = limpar_texto_base(bairro)
    limpo = re.sub(r"^(B|BAIRRO)\s+", "", limpo).strip()

    # Se sobrou vazio ou apenas símbolos/números sem letras (ex: "..")
    if limpo in VALORES_VAZIOS or not re.search(r"[A-Z]", limpo):
        return "NAO INFORMADO"

    if mapa_sinonimos is None:
        mapa_sinonimos = carregar_mapa_sinonimos(tipo="bairro")

    mun_norm = limpar_texto_base(municipio)

    # 1º tenta sinônimo específico do município; 2º tenta sinônimo global ("")
    if (mun_norm, limpo) in mapa_sinonimos:
        return mapa_sinonimos[(mun_norm, limpo)]
    if ("", limpo) in mapa_sinonimos:
        return mapa_sinonimos[("", limpo)]

    return limpo


def padronizar_logradouro(endereco, municipio="", mapa_sinonimos=None) -> str:
    """Padroniza prefixos de rua (R. -> RUA, AV. -> AVENIDA) e limpa pontuação."""
    limpo = limpar_texto_base(endereco)
    if limpo in VALORES_VAZIOS or not re.search(r"[A-Z0-9]", limpo):
        return ""

    for padrao, substituicao in PREFIXOS_LOGRADOURO:
        limpo = re.sub(padrao, substituicao, limpo)

    limpo = re.sub(r"\b(N|NUM|NUMERO)\s+(?=\d+)", "", limpo)
    limpo = re.sub(r"\s+", " ", limpo).strip()

    if mapa_sinonimos:
        mun_norm = limpar_texto_base(municipio)
        if (mun_norm, limpo) in mapa_sinonimos:
            return mapa_sinonimos[(mun_norm, limpo)]
        if ("", limpo) in mapa_sinonimos:
            return mapa_sinonimos[("", limpo)]

    return limpo