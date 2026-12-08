# Roteiro de revisão técnica independente (proposto)

Não há aprovação externa registrada. Este roteiro é um convite a revisão
voluntária, não um selo de qualidade. Utilize somente dados sintéticos ou
referências públicas cuja reutilização seja permitida. Não solicite
documentos, dados pessoais, credenciais ou orçamentos reais. Registre a
versão, hipótese, cálculo independente, resultado esperado e divergência.
Se houver falha de segurança, siga SECURITY.md e não publique segredos.

| Área | Verificação independente | Resultado de referência fictício |
|---|---|---|
| Crédito | R$ 120.000, 10% efetivos anuais, amortizações iguais a cada 12 meses | Pagamentos R$ 52.000, R$ 48.000 e R$ 44.000; R$ 44.000 posteriores ao segundo exercício |
| Seguro | 100 ha, rendimento esperado 60, cobertura 80%, realizado 30, valor segurado 140, franquia fixa 10.000 e teto 200.000 | Garantia 48, perda bruta 252.000, indenização hipotética 200.000; evento excluído não indeniza |
| Preço | Venda de 4.000 un a 110, custo 500.000, proteção 5.000 un, futuro de 150 para 120, despesas 1.000 | Resultado físico -60.000, ajuste líquido 149.000; resultado 89.000 e alerta de proteção excedente |
| Alimentação | 20 kg consumidos a 30% MS, 8% PB na MS, custo 0,25/kg e perda de 20%; mais 5 kg a 90% MS, 18% PB, custo 2/kg | Compra 30 kg, MS 10,5 kg, PB 1,29 kg, custo 16,25/cab/dia |
| Referência | Indicador da propriedade 3.600 kg/ha, referência fictícia 3.000 kg/ha, mesmo período | Diferença 600 kg/ha e +20%; referência ausente não gera diferença |

Revisores sugeridos: profissional de crédito rural para calendário e
reconciliação; profissional de seguros para delimitação do modelo
hipotético; especialista em derivativos para sinal e riscos de base;
zootecnista ou nutricionista animal para unidades, perdas e limitações;
agrônomo/economista para comparabilidade regional; desenvolvedor para
arquivos, entradas inválidas, limites, exposição de dados e acessibilidade.

## Procedimento

1. Fixar o commit e usar um ambiente isolado. Instalar apenas o pacote
   oficial ou construir pelo procedimento documentado.
2. Calcular manualmente ou em ferramenta independente, antes de consultar
   o código. Conferir sinais, unidades, períodos e casos de referência
   zero, ausência de dados, cenário excluído e sobreproteção.
3. Executar os testes documentados. Testar o navegador com teclado e
   leitores de tela, em dispositivos próprios e dados fictícios.
4. Registrar divergências verificáveis: resultado, reprodução mínima,
   impacto, fonte metodológica e correção sugerida. Não incluir dados privados.
5. Após correções, repetir o caso original e os testes de regressão.

A revisão deve distinguir precisão matemática de adequação profissional.
Modelos de seguros não determinam indenização real; futuros não simulam
ajuste diário; dieta não é formulação nem prescrição; referências regionais
não medem lucro ou preço atual; cronogramas não são contratos bancários.
A revisão só será considerada realizada após recebimento e análise de
evidências concretas. Não se presume endosso das instituições citadas.

## Extensão: modelos integrados

- Continuidade patrimonial: conferir manualmente o exemplo de R$ 445.000 de insuficiência de caixa, distinguir passivos totais e dívida imediata e verificar soma de centavos. Solicitar revisão contábil/jurídica sem dados pessoais.
- Risco conjunto: comparar a variância teórica 1/3 e 2/3 de duas triangulares (0,1,2) independentes e perfeitamente compartilhadas; revisar os pressupostos de dependência com especialista em risco.
- Planejamento: provar o limite 15 somando x+y<=8, y+z<=10, x+z<=12 e conferir a solução (5,3,7).
- Relatório: conferir valores contra o orçamento de origem e impressão, teclado e leitura de tabelas em ambiente independente.

Consulte [métodos e limitações](integrated-differentials.md). Nenhuma revisão externa é afirmada.

Na interface continuidade.html, confira entradas com vírgula decimal, soma das participações, invalidação de resultados após edição, impressão com premissas e resultados, e ausência de comunicações de rede. Teste também com teclado e leitor de tela.

Para estudos comparativos, confira a mesma data inicial em todas as alternativas, o cálculo manual de R$ 6.000 de diferença no caixa final do exemplo, as frequências condicionais com alvos distintos e a separação entre insuficiência de caixa do orçamento e da sucessão. Não interprete o relatório como aprovação de crédito.
