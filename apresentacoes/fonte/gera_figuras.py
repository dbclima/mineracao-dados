"""Gera as figuras (SVG, texto editável) da apresentação a partir da base final do notebook."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.preprocessing import OneHotEncoder

PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_FIGURAS = Path(__file__).resolve().parent / "figuras"
PASTA_FIGURAS.mkdir(exist_ok=True)

TINTA, TINTA_SECUNDARIA, GRADE = "#131313", "#55554f", "#e4e3de"
COR_PRINCIPAL, COR_DESTAQUE, COR_NEUTRA = "#2a78d6", "#eb6834", "#a9a8a2"
plt.rcParams.update({
    "svg.fonttype": "none", "font.family": "DejaVu Sans", "font.size": 11,
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.transparent": True,
    "axes.edgecolor": "#c9c8c2", "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.7,
    "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
    "axes.labelcolor": TINTA_SECUNDARIA, "xtick.color": TINTA_SECUNDARIA, "ytick.color": TINTA_SECUNDARIA,
    "text.color": TINTA, "legend.frameon": False,
})

def salvar(figura, nome):
    caminho = PASTA_FIGURAS / f"{nome}.svg"
    figura.savefig(caminho, bbox_inches="tight", dpi=220)
    plt.close(figura)
    # o texto fica como texto no SVG; a fonte passa a ser a mesma dos slides
    caminho.write_text(caminho.read_text().replace("DejaVu Sans", "Inter"))

base = pd.read_parquet(PASTA_PROJETO / "dados" / "final" / "ceap_2023_2025.parquet")
filtro_rede = ~base.eh_lideranca & ~base.eh_codigo_interno & ~base.eh_compensacao
filtro_p1 = ~base.eh_lideranca & ~base.eh_compensacao & (base.vlr_liquido > 0)

# ---------------------------------------------------------------- grau dos fornecedores (T6)
rede = base[filtro_rede]
total_deputados = base.loc[~base.eh_lideranca, "deputado_id"].nunique()
grau_fornecedor = rede.groupby("fornecedor_id")["deputado_id"].nunique()
figura, eixo = plt.subplots(figsize=(6.4, 3.3))
eixo.hist(grau_fornecedor, bins=np.logspace(0, np.log10(grau_fornecedor.max()), 40), color=COR_PRINCIPAL)
eixo.axvline(0.10 * total_deputados, color=COR_DESTAQUE, lw=1.6)
eixo.text(0.10 * total_deputados * 1.12, 3e3, "hub: ≥ 10 % dos\ndeputados", color=TINTA_SECUNDARIA, fontsize=10)
eixo.set_xscale("log"); eixo.set_yscale("log")
eixo.set_xlabel("deputados atendidos pelo fornecedor"); eixo.set_ylabel("fornecedores")
salvar(figura, "grau_fornecedores")

# ---------------------------------------------------------------- P1 (mesmo cálculo do notebook)
p1 = base.loc[filtro_p1, ["categoria", "sgUF", "competencia", "vlr_real"]].copy()
p1["log_valor"] = np.log(p1.vlr_real)
tamanho = p1.groupby(["categoria", "sgUF"])["log_valor"].transform("size")
p1["grupo"] = np.where(tamanho >= 30, p1.categoria + "|" + p1.sgUF, p1.categoria + "|todas")
grupo = p1.groupby("grupo")["log_valor"]
q1 = grupo.transform(lambda valores: valores.quantile(0.25))
q3 = grupo.transform(lambda valores: valores.quantile(0.75))
iqr = (q3 - q1).replace(0, np.nan)
atipico_iqr = p1.log_valor > q3 + 1.5 * iqr
atipico_z = ((p1.log_valor - grupo.transform("mean")) / grupo.transform("std")) > 3
indicadoras = OneHotEncoder(handle_unknown="ignore").fit_transform(p1[["categoria", "sgUF", "competencia"]].astype(str))
matriz = sparse.hstack([np.ones((indicadoras.shape[0], 1)), indicadoras]).tocsr()
coeficientes = np.linalg.lstsq((matriz.T @ matriz).toarray(), matriz.T @ p1.log_valor.to_numpy(), rcond=None)[0]
residuo = p1.log_valor - matriz @ coeficientes
atipico_regressao = (residuo / residuo.groupby(p1.categoria).transform("std")) > 3
p1["consenso"] = atipico_iqr & atipico_z & atipico_regressao
print("consenso P1:", int(p1.consenso.sum()))

combustivel = p1[p1.categoria == "COMBUSTÍVEIS E LUBRIFICANTES."]
faixa = (combustivel.log_valor.min(), combustivel.log_valor.max())
figura, eixo = plt.subplots(figsize=(6.4, 3.1))
eixo.hist(combustivel.log_valor, bins=70, range=faixa, color=COR_PRINCIPAL, label="todos os reembolsos")
eixo.hist(combustivel.loc[combustivel.consenso, "log_valor"], bins=70, range=faixa, color=COR_DESTAQUE,
          label="marcados pelos 3 métodos")
marcas = [1e1, 1e2, 1e3, 1e4]
eixo.set_xticks(np.log(marcas), [f"R$ {marca:,.0f}".replace(",", ".") for marca in marcas])
eixo.set_yscale("log"); eixo.set_ylabel("reembolsos (escala log)")
eixo.legend(loc="upper left", fontsize=10)
salvar(figura, "p1_combustivel")

# ---------------------------------------------------------------- P2 (Louvain, mesmo cálculo do notebook)
pares = rede[~rede.eh_fornecedor_hub].drop_duplicates(["deputado_id", "fornecedor_id"])
deputados = np.sort(pares.deputado_id.unique()); fornecedores = pares.fornecedor_id.unique()
incidencia = sparse.csr_matrix((np.ones(len(pares)), (pd.Index(deputados).get_indexer(pares.deputado_id),
                                                       pd.Index(fornecedores).get_indexer(pares.fornecedor_id))),
                               shape=(len(deputados), len(fornecedores)))
comum = (incidencia @ incidencia.T).tocoo(); acima = comum.row < comum.col
rede_deputados = nx.Graph()
rede_deputados.add_weighted_edges_from(zip(deputados[comum.row[acima]], deputados[comum.col[acima]], comum.data[acima]))
execucoes = []
for deslocamento in range(10):
    comunidades = nx.community.louvain_communities(rede_deputados, weight="weight", seed=42 + deslocamento)
    execucoes.append((nx.community.modularity(rede_deputados, comunidades, weight="weight"), comunidades))
modularidade, comunidades = max(execucoes, key=lambda execucao: execucao[0])
na_rede = rede[rede.deputado_id.isin(rede_deputados.nodes)]
partido = na_rede.groupby("deputado_id")["sgPartido"].agg(lambda valores: valores.value_counts().index[0])
uf = na_rede.groupby("deputado_id")["sgUF"].agg(lambda valores: valores.value_counts().index[0])
comunidade = pd.Series({deputado: numero for numero, membros in enumerate(comunidades) for deputado in membros})
tabela = pd.DataFrame({"comunidade": comunidade, "partido": partido.reindex(comunidade.index), "UF": uf.reindex(comunidade.index)})
print("P2 modularidade:", round(modularidade, 3), "comunidades:", len(comunidades))

tamanho_comunidade = tabela.comunidade.value_counts()
ordem = tamanho_comunidade.index[:10]
partidos_principais = tabela.partido.value_counts().index[:10]
matriz_cp = pd.crosstab(tabela.comunidade, tabela.partido, normalize="index").loc[ordem, partidos_principais] * 100
uf_dominante = tabela.groupby("comunidade")["UF"].agg(lambda valores: f"{valores.value_counts().index[0]} {valores.value_counts(normalize=True).iloc[0]:.0%}")
figura, eixo = plt.subplots(figsize=(6.6, 3.6))
imagem = eixo.imshow(matriz_cp.values, cmap="Blues", vmin=0, vmax=matriz_cp.values.max(), aspect="auto")
eixo.set_xticks(range(len(partidos_principais)), partidos_principais, rotation=45, ha="right", fontsize=9.5)
eixo.set_yticks(range(len(ordem)), [f"{tamanho_comunidade[numero]} dep. · UF {uf_dominante[numero]}" for numero in ordem], fontsize=9.5)
eixo.grid(False)
barra = figura.colorbar(imagem, ax=eixo, fraction=0.035, pad=0.02)
barra.set_label("% da comunidade", color=TINTA_SECUNDARIA); barra.outline.set_visible(False)
salvar(figura, "p2_comunidades_partidos")

# ---------------------------------------------------------------- P3
valor_par = rede.groupby(["fornecedor_id", "deputado_id"])["vlr_real"].sum().loc[lambda serie: serie > 0].reset_index()
rede_bipartida = nx.Graph()
rede_bipartida.add_weighted_edges_from(zip("D" + valor_par.deputado_id.astype(str), "F" + valor_par.fornecedor_id, valor_par.vlr_real))
pagerank = nx.pagerank(rede_bipartida, weight="weight")
metricas = rede.groupby("fornecedor_id").agg(grau=("deputado_id", "nunique"), valor=("vlr_real", "sum"),
                                             hub=("eh_fornecedor_hub", "first"))
metricas["pagerank"] = [pagerank.get("F" + fornecedor, 0) for fornecedor in metricas.index]
metricas = metricas[metricas.valor > 0]
figura, eixo = plt.subplots(figsize=(6.4, 3.4))
eixo.scatter(metricas.grau, metricas.valor, s=7, color=COR_NEUTRA, alpha=0.35, linewidths=0, label="fornecedores", rasterized=True)
destaque = metricas[~metricas.hub].nlargest(25, "pagerank")
eixo.scatter(destaque.grau, destaque.valor, s=26, color=COR_DESTAQUE, edgecolors="white", linewidths=0.8,
             label="25 maiores PageRank")
hubs = metricas[metricas.hub]
eixo.scatter(hubs.grau, hubs.valor, s=26, color=COR_PRINCIPAL, edgecolors="white", linewidths=0.8, label="hubs")
eixo.set_xscale("log"); eixo.set_yscale("log")
eixo.yaxis.set_major_formatter(lambda valor, _: f"R$ {valor:,.0f}".replace(",", "."))
eixo.set_xlabel("deputados atendidos (grau)"); eixo.legend(loc="upper left", fontsize=10)
salvar(figura, "p3_fornecedores")
print("figuras em", PASTA_FIGURAS)
