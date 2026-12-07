# Roteiro — Base de dados e métodos (CEAP)

Tempo total: 12 min · 3 pessoas · 15 slides. Toda fala usa só o que está no PDF.
Ritmo de referência: ~130 palavras por minuto.

| Pessoa | Slides | Tempo | Início – fim |
|---|---|---|---|
| Pessoa 1 | 1 a 4 | ~3 min 15 s | 0:00 – 3:15 |
| Pessoa 2 | 5 a 9 | ~4 min | 3:15 – 7:15 |
| Pessoa 3 | 10 a 15 | ~4 min 15 s | 7:15 – 11:30 |

Texto total ≈ 11 min em leitura; o restante é folga para as passagens.

---

## Pessoa 1 — propósito, tipo de pesquisa e extração (slides 1 a 4)

**Slide 1 · Capa (15 s)**
Boa tarde. Nosso projeto final trata de anomalias nos gastos da cota parlamentar, a CEAP.
Nesta apresentação mostramos a criação da base de dados, os materiais e os métodos.

**Slide 2 · Propósito e questões de pesquisa (1 min)**
O propósito é identificar gastos e relações deputado-fornecedor atípicos na CEAP, para
priorizar casos para inspeção. Não há rótulo de irregularidade: uma anomalia indica um caso
a examinar, não uma fraude.
Temos três questões. P1, sobre reembolsos: quais fogem do padrão da sua categoria de despesa
e da UF do deputado? P2, sobre deputados: os grupos formados pelos fornecedores que eles
compartilham coincidem com os partidos? P3, sobre fornecedores: quais concentram deputados
ou valores de forma atípica?
O escopo é a Câmara dos Deputados, de janeiro de 2023 a dezembro de 2025, com fornecedores
identificados por CNPJ ou CPF. Ficam de fora o Senado, qualquer afirmação de fraude e, nesta
etapa, o cruzamento com a base de CNPJ da Receita Federal.

**Slide 3 · Tipo de pesquisa, sujeitos e ambiente (1 min)**
A abordagem é quantitativa, com inspeção qualitativa dos casos de maior escore. A natureza é
aplicada: o resultado é um ranking de casos para controle e auditoria. Os objetivos são
exploratórios e descritivos, porque não há rótulo nem hipótese causal. O procedimento é
documental, com dados secundários públicos.
Não há pessoas participando. As unidades de análise são registros públicos: os reembolsos,
842 deputados, classificados por partido e UF, e 40 mil fornecedores.
O ambiente é o Portal de Dados Abertos da Câmara: é a fonte oficial, cobre todos os deputados
e reembolsos e traz o link da nota fiscal de cada um, o que permite inspecionar os casos.

**Slide 4 · Extração de dados (1 min 15 s)**
Usamos os arquivos anuais da CEAP: uma linha por documento de reembolso, com 32 colunas, como
deputado, partido, UF, categoria, fornecedor, CNPJ ou CPF, datas, valores e link da nota.
São 674.785 registros, 239 MB brutos, em 3 arquivos CSV, somando 736 milhões de reais de valor
líquido em 22 categorias de despesa.
A extração teve cinco passos. Primeiro, o download dos arquivos de 2023, 2024 e 2025 no site
da Câmara. Segundo, o registro da versão, com tamanho e hash SHA-256 de cada arquivo, porque a
Câmara atualiza os dados. Terceiro, a leitura de todas as colunas como texto, deixando a
conversão de tipos para o tratamento. Quarto, a integração dos três anos numa tabela única.
Quinto, as bases auxiliares: o teto mensal por UF, do Ato da Mesa 270 de 2023, e o IPCA mensal
do Banco Central.
Com os dados extraídos, a Pessoa 2 apresenta os tratamentos.

---

## Pessoa 2 — tratamentos, base final e variáveis (slides 5 a 9)

**Slide 5 · Tratamentos realizados, parte 1 (1 min 10 s)**
Primeiro, os tipos: valores viraram número, datas viraram data, e criamos a competência, o
ano-mês, porque valor monetário é numérico de razão, e categoria e UF são nominais.
Segundo, 4,6 mil documentos tinham mais de um nome. O fornecedor passou a ser identificado pelo
CNPJ ou CPF, com a grafia mais frequente como nome canônico, porque unificar identidades é
pré-requisito para uma rede fiel.
Terceiro, códigos internos, como ramal e celular funcional, e lideranças, que não têm deputado.
Eles são marcados e ficam fora da rede, porque um único código juntaria empresas diferentes,
como Adobe, Zoom e Uber.
Quarto, cerca de 30 mil valores negativos: são estornos de bilhetes e do auxílio-moradia, não
despesas. A análise usa o valor líquido, e essas compensações ficam à parte.

**Slide 6 · Tratamentos realizados, parte 2 (1 min)**
O teto varia por UF, de 36,6 mil reais no DF a 51,4 mil em Roraima. Por isso dividimos o valor
líquido pelo teto mensal da UF: a normalização elimina o viés de escala.
Para comparar anos, corrigimos pelo IPCA, levando tudo para reais de dezembro de 2025.
Os fornecedores hub, como aéreas e postos de Brasília, atendem 10 % ou mais dos deputados.
Eles ficam fora da projeção deputado-deputado, porque ligariam todos entre si e apagariam as
comunidades, mas são mantidos em P3.
Nenhuma linha é apagada: o que fica fora de uma análise recebe uma marcação, e a base continua
completa e auditável.
Uma limitação: o arquivo de 2025 não traz passagens aéreas SIGEPA de agosto a dezembro, e não
imputamos esses valores.

**Slide 7 · Efeito dos tratamentos (40 s)**
Os nomes distintos de fornecedores caíram de 43.040 para 40.003 documentos únicos. 30.328
reembolsos com códigos internos, 4,5 %, ficaram fora da rede. 29.920 compensações, somando
menos 34,3 milhões de reais, foram tratadas à parte, e 2.695 lançamentos de lideranças não
têm deputado nem UF.
Corrigido para reais de dezembro de 2025, o total passa de 736,3 para 782,7 milhões.
Os hubs são 52 fornecedores, presentes em 38 % dos reembolsos. O gráfico mostra o grau dos
fornecedores, em escala log: a maioria atende 1 ou 2 deputados, e poucos atendem centenas.

**Slide 8 · Base final (40 s)**
A base final tem 674.785 linhas, um reembolso por linha, e 28 colunas das 32 originais:
saíram identificadores redundantes e colunas quase vazias, e entraram o identificador do
fornecedor, o percentual do teto, o valor corrigido e as quatro marcações. Ela vai em Parquet e
CSV comprimido, com dicionário de dados e metadados.
P1 usa 641.956 reembolsos; P3, 611.960; e P2, a mesma rede sem hubs, com 802 deputados. No
total são 842 deputados, 26 partidos, 27 UFs e 40.003 fornecedores.

**Slide 9 · Variáveis (30 s)**
Em P1, a variável analisada é o escore de anomalia sobre o log do valor corrigido, com
categoria, UF e competência como contexto. Em P2, é a comunidade do deputado, comparada com o
partido, com a UF como controle. Em P3, são o grau, a intermediação e o PageRank do fornecedor.
Como a pesquisa é sem rótulo, a variável analisada é a que cada técnica produz e ranqueia.
Agora a Pessoa 3 apresenta os procedimentos.

---

## Pessoa 3 — procedimentos, avaliação e fechamento (slides 10 a 15)

**Slide 10 · P1, reembolsos atípicos (1 min)**
Em P1, cada reembolso é comparado com os da mesma categoria e UF, sobre o log do valor
corrigido. Usamos três detectores: o box-plot, que marca acima de Q3 mais 1,5 IQR, com 10.015
reembolsos; o z-score acima de 3 no grupo, com 5.114; e o resíduo padronizado de uma regressão
sobre categoria, UF e competência, com R² de 0,61, que marca 5.636.
4.423 reembolsos foram marcados pelos três: é o consenso, 0,7 % dos reembolsos e 18,7 milhões
de reais. A saída é um ranking pelo consenso e pela posição média nos três escores.
No gráfico, os marcados ficam na cauda direita. Um exemplo é combustível: notas de milhares de
reais num mesmo posto, mês após mês, quando o reembolso típico fica na casa das centenas.

**Slide 11 · P2, comunidades de deputados e partidos (1 min)**
Em P2, projetamos a rede: deputados ligados pelo número de fornecedores em comum, como as
empresas ligadas por licitações em comum em Pereira et al. Depois aplicamos o Louvain, que
maximiza a modularidade: rodamos com 10 sementes, e todas deram Q igual a 0,30.
Para comparar, medimos a pureza das comunidades e a modularidade da partição por partido. Por
partido, a pureza é 0,18 e a modularidade, 0,01. Por UF, que é o controle, a pureza é 0,57 e a
modularidade, 0,28.
O mapa de calor mostra a composição partidária das 10 comunidades. Conclusão: os grupos não
seguem os partidos; seguem a geografia dos fornecedores.

**Slide 12 · P3, fornecedores centrais (45 s)**
Em P3, usamos a rede bipartida deputado-fornecedor, com peso igual ao valor pago corrigido:
são 40.763 nós e 96.487 arestas. Medimos o grau, que é quantos deputados o fornecedor atende;
a intermediação, que é a presença nos caminhos mais curtos entre outros nós; e o PageRank, a
importância ponderada pelo valor recebido.
Quem concentra deputados são postos e restaurantes de Brasília, com grau até 82 fora dos hubs.
Quem concentra valores são locadoras de veículos, com até 5 milhões de reais vindos de poucas
dezenas de deputados.

**Slide 13 · Procedimentos de avaliação (45 s)**
A avaliação tem duas partes. A primeira é a concordância entre métodos: se técnicas diferentes
apontam os mesmos casos, o sinal não é artefato de um critério. Em P1, o Spearman entre os
pares de detectores fica entre 0,95 e 0,98, e o maior Jaccard é entre z-score e regressão,
0,70. Em P3, grau e intermediação têm Spearman de 0,98, e valor e PageRank também, mas grau e
valor só 0,38.
A segunda é a precisão na inspeção: os 50 casos de maior escore de P1 e de P3 são abertos pela
nota fiscal e classificados de A a D, de indício forte a indeterminado. A precisão é A mais B
sobre A mais B mais C, nos 50 primeiros.

**Slide 14 · Trabalhos relacionados (25 s)**
Esses trabalhos orientaram nossas escolhas. O diferencial: os trabalhos de rede usam licitações, e o único sobre a CEAP não usa redes. Aqui
combinamos, na CEAP, outliers por categoria e UF, normalizados pelo teto e pela inflação, com a
rede deputado-fornecedor.

**Slide 15 · Disponibilização e próximos passos (15 s)**
O código e a base final estão no repositório, e os dados brutos podem ser conferidos pelos
hashes. Os próximos passos são inspecionar os 50 casos do topo de P1 e P3 e calcular a
precisão, analisar a sensibilidade ao limiar de hub e à resolução do Louvain e avaliar o
cruzamento com a base de CNPJ da Receita. Obrigado.
