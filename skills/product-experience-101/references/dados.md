# Visualizar dados com rigor

Escrever a pergunta, a decisão que ela apoia e a unidade de análise antes de escolher uma forma. Se ninguém decide nada com o número, ele provavelmente não precisa estar na tela.

## Texto, tabela, gráfico ou combinação

| Forma | Usar quando | Cuidado |
| --- | --- | --- |
| Texto | Há um ou dois valores e a leitura é uma frase | Dizer unidade, período e referência na própria frase |
| Tabela | A pessoa procura valores exatos, compara linhas ou vai agir sobre um item | Alinhar números pela casa decimal, ordenar pelo valor e não pelo texto |
| Gráfico | O que importa é forma, tendência, distribuição ou exceção entre muitos pontos | Não usar para dois números nem para preencher espaço |
| Combinação | A forma orienta e o valor exato decide | Uma seleção só, compartilhada entre gráfico e tabela |

Em cada leitura conferir: unidade, intervalo, referência de comparação, escala, **denominador** de toda taxa, diferença entre zero e ausência, incerteza conhecida, mudança de definição, rótulos diretos, critério de ordenação, filtros ativos visíveis, exportação com os mesmos valores e filtros da tela, e leitura acessível sem cor, hover ou mouse. O texto que acompanha um número precisa dizer o mesmo que o número: conferir título, legenda e resumo contra os dados depois de cada mudança.

Distinguir **pontos percentuais** de **variação relativa**. De 91,0% para 93,5% são +2,5 pontos percentuais, ou cerca de +2,7% em termos relativos. Usar um, nomear qual e não misturar os dois na mesma tela.

## Escolher o desenho

Especificar objeto, medida, unidade, precisão, origem, método, datas, referência, ausências, incerteza conhecida, permissões e próxima ação. Mostrar o período selecionado, o sentido da variação e o valor original. Nunca inferir o que é desejável pela direção da mudança.

| Pergunta | Desenho inicial | Detalhe que faz diferença |
| --- | --- | --- |
| Como mudou entre duas datas? | Dois pontos conectados ou valores pareados com diferença | Valor inicial, final, unidade e intervalo visíveis, sem depender de hover |
| O que mudou em conjunto? | Pequenos gráficos alinhados pelo tempo | Uma seleção compartilhada, escalas declaradas e detalhe acessível |
| Em que momento o padrão se alterou? | Linha com marcadores nos dias medidos | Tempo proporcional, intervalos explícitos, sem suavização que invente extremos |
| Como se distribuem várias observações? | Pontos, histograma ou caixa com amostra e quartis | Informar população, contagem, filtros, ausências e definição de agrupamentos |
| Como partes compõem o todo? | Barras empilhadas quando as partes forem exclusivas e cobrirem o total | Conferir soma e arredondamentos. Separar medidas sobrepostas ou independentes |
| Qual item precisa de revisão? | Tabela ordenável com valores alinhados e contexto em detalhe | Ordenar pelo valor numérico e tratar nulos de forma explícita |
| Como comparar duas opções? | Marcas pareadas na mesma escala | Manter os mesmos filtros e critérios em cada opção |

## Contrato de interação

- Diferenciar medida registrada, estimativa e texto interpretativo. Exibir o método perto da leitura que ele afeta. Explicar como chegar à origem sem navegar por várias telas.
- Usar eixo zero em barras quantitativas. Em linhas com domínio restrito, mostrar a escala e a amplitude real. Evitar dois eixos verticais sobrepostos, 3D decorativo, roscas sem denominador, radares de unidades incompatíveis e escalas que amplificam ruído. Alinhar escalas ao comparar a mesma grandeza.
- Preservar lacunas. Se uma estimativa fizer parte do produto, distingui-la das observações. Tratar nulo, zero, abaixo do limite, não coletado e indisponível como condições diferentes. Marcar quebra de método sem apagar o histórico. Calcular diferenças com os valores de origem segundo as regras do app. Se a referência for zero, não calcular variação relativa.
- Usar rótulos diretos, padrões e formas junto de cor. Manter identidade de série entre telas e relatórios. Garantir legenda, indicador de foco, unidades e leitura sem mouse. Oferecer tabela equivalente ou valores textuais acessíveis. Formatar números conforme o idioma. Distinguir variação relativa de pontos percentuais. Nunca inventar faixas, escores ou precisão.
- Permitir selecionar data ou intervalo por toque, mouse e teclado. Vincular apenas as vistas que usam a mesma seleção. Ao fixar uma data, mostrar as observações efetivas daquela data. Quando a série for longa, manter extremos, lacunas e acesso ao valor original ao aproximar.
- Fazer a transição acompanhar o elemento selecionado, respeitando movimento reduzido. Bloquear mistura entre períodos por respostas assíncronas atrasadas. Preservar filtros ao voltar e evitar dados de outra pessoa em carregamento.
- Testar uma única data, duas, intervalos irregulares, séries constantes, nulos, revisões, empates, mudanças de método, valores extremos e centenas de observações. Conferir recortes, rótulos e contraste em temas disponíveis, impressão, telas estreitas e zoom.

## Gabarito do caso sintético

Em assets/serie.json, cada linha representa uma janela de 24 horas. O percentual usa tentativas elegíveis. A regra de elegibilidade mudou e não é possível recalculá-la com os dados agregados. A contagem de tarefas e o tempo mediano continuam com a mesma definição.

- Entre 3 e 30 de abril, esperar +36 tarefas e −24 ms. Interromper apenas a série de conclusão na mudança de definição. Não atribuir uma variação a esse percentual entre as duas datas.
- De 18 a 30 de abril, esperar +12 tarefas, −9 ms e +2,5 pontos percentuais. A última taxa passou de 91,0% para 93,5%.
- Em 12 de abril, a latência não foi registrada. Manter a lacuna na tabela, na visualização e na exportação.
- Em 7 de abril, o total de tarefas foi zero. Não calcular variação relativa tomando essa contagem como base. A taxa está ausente, pois não houve tentativas elegíveis.

Aplicar estas convenções apenas ao exemplo. Respeitar definições, arredondamentos e comparabilidade do produto real.
