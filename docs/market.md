# Mercado agropecuário, preços históricos e ciclos

A página mercado.html separa produto, praça, unidade, nível comercial,
fonte e frequência. Não é feed em tempo real e não faz consultas automáticas.
A versão inicial inclui 15 séries selecionadas, com 57 observações semanais
históricas da Conab/Siagro (21/08 a 02/10/2026). São médias recebidas pelo
produtor, e não valores de futuros, preços mínimos ou cotações de hoje.
O recorte não é o histórico completo da Conab. Quando não há série,
exibimos ausência; não copiamos valores de outro produto ou região.
Dados de terceiros não estão sob MIT nem são incluídos no wheel.

Fontes da amostra (página 1 dos resumos; data de referência = último dia da
semana indicada na tabela, não data de publicação):

- [Publicação 24/08/2026](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/Desempenho_de_Mercado34.pdf) — referência 2026-08-21.
- [Publicação 21/09/2026](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado38.pdf) — referência 2026-09-18.
- [Publicação 28/09/2026](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado39.pdf) — referência 2026-09-25.
- [Publicação 05/10/2026](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/historico-semanal/historico-semanal-resumo-executivo/desempenho-de-mercado-2026-1/desempenho_de_mercado40-2.pdf) — referência 2026-10-02.

[Consulta de preços Conab](https://consultaprecosdemercado.conab.gov.br/) permite reprodução com atribuição
e proíbe comercialização das informações. Amostra apenas informativa não
comercial, preserve a atribuição e os termos específicos. Não comercialize
a amostra. Não confundir licenciamento de código e dados.

## Atualização sob demanda (local)

Para produtos CEPEA listados abaixo, instale agrobr separadamente apenas se
desejar consultar o indicador e concordar com seus termos. Não existe
dependência obrigatória. CEPEA: CC BY-NC 4.0, uso comercial exige autorização.
Verifique [termos das fontes](https://agrobr.dev/docs/licenses/) e
[contrato do adaptador](https://agrobr.dev/docs/api/cepea/).

    python -m pip install agrobr
    agrofinbr market-fetch-cepea boi 2025-12-08 2026-12-08 --noncommercial > precos.json
    agrofinbr market-summary precos.json

Importe precos.json em Mercado. Use a data atual real e um período explícito.
Produtos aceitos: boi, bezerro, leite, milho, soja, soja_parana, cafe, cafe_robusta, algodao, arroz, trigo, acucar, acucar_refinado, etanol_hidratado, etanol_anidro, suino, frango_congelado, frango_resfriado, laranja_industria, laranja_in_natura.
O adaptador utiliza a API síncrona documentada, pede atualização e aceita
apenas registros identificados como CEPEA; recusa fallback, unidades
desconhecidas, duplicatas e observações futuras. Não garante cobertura de
todo o intervalo. A fonte pode publicar com atraso; leite tem frequência
mensal, etanol semanal. O comportamento de rede/cache do agrobr é próprio.
Nunca use consultas para enviar dados da propriedade.
Testes usam substituto sintético; consulta real ainda não foi executada
nesta revisão. Não redistribua automaticamente dados CEPEA pelo site.

## Formato de importação

O JSON utiliza somente arrays e strings, máximo 2 MiB, 80 séries e 10 mil
observações no total. Preço positivo, ponto decimal, até seis casas; data
AAAA-MM-DD a partir de 1990 e não futura. Exemplo **fictício**, não cotação:

    ["agrofinbr-market-v1",[["boi","SP","BRL/@","local","daily","local",[["2026-01-02","300.00"],["2026-01-05","305.00"]]]]]

Campos de cada série: produto, praça, unidade, nível comercial, frequência,
fonte, observações [data, preço]. Produtos: boi, bezerro, boi_magro, leite, milho, soja, soja_parana, cafe, cafe_robusta, algodao, arroz, trigo, feijao_preto, feijao_cores, mandioca, sorgo, cana, acucar, acucar_refinado, etanol_hidratado, etanol_anidro, suino, suino_integrado, frango_congelado, frango_resfriado, laranja_industria, laranja_in_natura, farelo_soja, diesel, outro.
Unidades: BRL/@, BRL/15kg, BRL/sc60kg, BRL/sc50kg, BRL/kg, BRL/t, BRL/ton, BRL/L, BRL/cabeca, BRL/cx40.8kg, cBRL/lb, BRL/tATR, BRL/kgATR, USD/sc60kg, USD/t, USD/lb.
Níveis: producer, physical_indicator, wholesale, retail, local, future_settlement.
Frequências: daily, weekly, monthly, annual, irregular.
Fontes: conab_siagro, cepea, ibge, b3, anp, local. Metadados importados são
declarados, não autenticados. Para futuros, informe vencimento específico
na praça (por exemplo BGI jan 2027) e não misture vencimentos.
Cada série tem identidade composta; não combina séries incompatíveis.
As estatísticas usam os pontos observados, sem completar lacunas, deflacionar,
converter moedas ou atribuir probabilidades. Gráfico usa espaçamento temporal
e pontos, sem inventar observações. A variação é entre os dois últimos pontos,
mesmo se separados por semanas/meses. O recorte de 30/90/365/1826 dias termina
na última observação, não hoje. Sinal de defasagem usa limites heurísticos
de 4 dias para diária, 14 para semanal, 65 para mensal e 550 para anual;
confira datas e calendário da fonte. Não significa verificação de publicação.

## Ciclos e evidências, revisão editorial em 08/12/2026

- Boi gordo: [perspectiva Conab 2026/27](https://www.gov.br/conab/pt-br/assuntos/noticias/producao-brasileira-de-carnes-deve-ultrapassar-34-milhoes-de-toneladas-em-2026-e-2027/), reversão de ciclo;
  produção estimada em 11,84 milhões t em 2026, projeção de 11,41 milhões t
  em 2027. Não é uma previsão garantida de preço ou constatação final de abate.
  Monitorar abates de fêmeas, retenção, bezerro, confinamento, demanda e exportações.
- Grãos: [2º levantamento 13/11/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/nova-estimativa-da-conab-para-safra-de-graos-2026-27-e-de-366-1-milhoes-de-toneladas). Soja 181,6 milhões t,
  milho 148 milhões t, arroz 10,6 milhões t, feijão 2,9 milhões t e trigo
  5,3 milhões t, estimativas sujeitas a revisão. A [publicação semanal de
  progresso](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/progresso-de-safra/progresso-de-safra)
  listava atualização de 07/12, mas não foi possível recuperar seus
  percentuais completos nesta revisão. Não atribuir percentuais de novembro
  a dezembro.
- Café: [3º levantamento 24/09/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/producao-de-cafe-e-estimada-em-67-6-milhoes-de-sacas-influenciada-por-bienalidade-positiva-em-2026/) estimou 67,6 milhões de
  sacas, bienalidade positiva e 99% colhido. Não inferir preço de 2027 por
  bienalidade isolada; acompanhar florada, clima e oferta internacional.
- Cana: [2º levantamento 20/08/2026](https://www.gov.br/conab/pt-br/assuntos/noticias/nova-estimativa-de-cana-de-acucar-traz-producao-de-705-2-milhoes-de-toneladas-na-safra-2026-27) estimou 705,2 milhões t,
  +4,7% frente à safra anterior. Açúcar/etanol dependem do mix e não
  são preço recebido pela cana.
- Leite, reposição, suínos, aves e demais produtos: conceitos sazonais e
  fatores condicionais, sem classificação atual quando falta evidência.
  [Sumários MAPA](https://www.gov.br/agricultura/pt-br/assuntos/politica-agricola/comercializacao-e-abastecimento/comercializacao)
  e IBGE devem complementar. Cotações de milho e farelo não equivalem ao
  custo total de alimentação.

Próxima etapa: avaliar fonte com licença adequada para atualização pública
automatizada, validar coleta real, expandir séries históricas e monitorar
publicações de abates por categoria, rebanho, captação de leite, progresso
regional, estoques e exportações. Sem classificação automática do ciclo até
haver metodologia documentada e evidência suficiente. Sem recomendação de
investimento ou uso de preços não confirmados em calculadoras.
