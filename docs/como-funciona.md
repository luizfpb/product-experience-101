# Como funciona o Product Experience 101

[Voltar ao início](../README.md) · [Prompts](prompts.md) · [Testes de comportamento](cenarios.md)

## O que você instala

O arquivo [SKILL.md](../skills/product-experience-101/SKILL.md) ensina um agente de programação a conduzir uma revisão de experiência de uso. O agente lê o pedido, escolhe um modo de trabalho e consulta as referências relevantes. A skill não instala um aplicativo independente, não adiciona uma biblioteca visual ao seu produto e não precisa de um serviço próprio.

Para uma revisão útil, informe a pessoa que usa o produto, o que ela quer concluir e quais mudanças são permitidas. Se quiser que o agente teste o app, disponibilize um ambiente local com dados fictícios. Ele pode trabalhar com imagens ou trechos de código quando isso for tudo que existe, indicando o que ficou sem confirmação.

## Exemplo de uma revisão

Uma pessoa começa a preencher um formulário no celular. A conexão cai depois do envio. O botão volta a ficar ativo sem dizer se a operação terminou. Ela toca de novo.

| Etapa | Pergunta ou decisão |
| --- | --- |
| Reproduzir | O que a pessoa vê entre o primeiro toque e a confirmação? O sistema conhece o resultado da primeira tentativa? |
| Distinguir estados | Separar rascunho, envio em andamento, confirmação recebida, falha confirmada e resultado desconhecido. |
| Propor | Manter as entradas visíveis, comunicar o estado observado e oferecer consulta ou recuperação quando o serviço permitir. |
| Implementar | Usar o suporte real da aplicação. Se faltar uma garantia no servidor, registrar a dependência e não prometer que um botão desativado impede duplicidade. |
| Testar | Simular interrupção, envio repetido, retorno à tela e navegação por teclado em um ambiente descartável. Verificar o resultado registrado e a mensagem apresentada. |

O critério de sucesso é a pessoa conseguir descobrir o que aconteceu e continuar sem perder trabalho. Em um teste automatizado, conferir estados e transições. Para saber se a mensagem foi compreendida, observar pessoas usando a interface.

## Como a análise se adapta

1. **Descoberta.** Cruzar caminhos do produto com o código e o que aparece em execução. Incluir ações de segundo plano, diálogos, permissões e estados funcionais relevantes. Em um pedido pequeno, manter a revisão proporcional à mudança.
2. **Jornada.** Seguir uma tarefa completa. Quando um menu muda, demonstrar onde ficou cada ação que dependia dele. Ao alternar de contexto, especificar o que volta selecionado.
3. **Composição.** Testar a hierarquia com conteúdo realista, nomes longos, números, dados vazios e várias larguras. Em uma direção visual aberta, variar a organização do trabalho e comparar o mesmo cenário em duas propostas.
4. **Detalhe.** Distinguir padrões necessários de soluções repetidas sem propósito. Uma linha de tempo, uma régua ou uma tabela podem exigir linhas de referência. Fundos decorativos que competem com o conteúdo devem ser removidos.
5. **Dados.** Determinar a pergunta antes de escolher um gráfico. Verificar a definição de cada indicador e manter a mesma seleção nas vistas relacionadas. Em um editor sem dados quantitativos, pular essa etapa.
6. **Implementação.** Aplicar a direção aprovada por grupos de tarefas. Manter os componentes compartilhados coerentes e testar o impacto em outros caminhos. Adaptar a composição de cada tela à tarefa.
7. **Verificação.** Repetir os casos importantes, comparar o antes e o depois e separar o que foi observado do que precisa de mais acesso ou pesquisa.

## Os dois utilitários opcionais

Os comandos abaixo partem da raiz deste repositório. Ajuste os caminhos quando a skill estiver instalada em outro projeto. No Windows, pode-se trocar `python` por `py -3`. Nenhum desses utilitários envia o código ou as evidências para a rede.

### Localizar padrões de interface

~~~sh
python skills/product-experience-101/scripts/sinais.py caminho/para/interface
~~~

Lê arquivos de interface e informa nomes, linhas e tipos de ocorrência. Procura padrões de fundo, camadas visuais, escolhas tipográficas, paletas recorrentes, repetição de cartões e expressões genéricas. Ignora arquivos grandes e diretórios de dependências comuns. A leitura é textual. Código gerado, estilos indiretos e imagens podem escapar, e uma escolha legítima pode aparecer na lista. O código de saída 0 indica que houve arquivos lidos. O código 1 indica que nenhum arquivo elegível foi encontrado. Erros de entrada da linha de comando usam 2.

### Conferir registros e imagens

~~~sh
python skills/product-experience-101/scripts/cobertura.py skills/product-experience-101/assets/inventario.json skills/product-experience-101/assets/evidencias.json
~~~

O exemplo incluído está propositalmente pendente. A saída esperada é **0 de 1 telas completas e 0 de 2 pares verificados**, com código 1. Não atribua a ele uma captura de tela inventada para obter aprovação automática.

Para uma revisão real, copie os modelos para uma pasta de trabalho separada, substitua o exemplo e registre as evidências conforme o [guia de verificação](../skills/product-experience-101/references/verificacao.md). O inventário define o conjunto de telas e dispositivos. Cada linha de evidência descreve um desses pares. Use caminhos PNG relativos à pasta do arquivo de evidências.

| Saída | Significado |
| --- | --- |
| 0 | Todos os pares declarados possuem registros de verificação estruturalmente completos. |
| 1 | O trabalho ainda tem itens sem evidência, pendências, prévias ou bloqueios. |
| 2 | Há inconsistência no formato, nos registros ou nas capturas. |

O cruzamento confere campos, IDs, arquivos, partes da estrutura PNG e repetições de imagens idênticas em bytes. Não interpreta os pixels. O relatório não descobre rotas ausentes do inventário, nem comprova que um teste descrito foi executado.

## O que esperar de uma entrega

Pedir ao agente a forma de reproduzir o cenário, a consequência para o usuário, as alternativas consideradas, a ação tomada, a evidência antes/depois e os limites. Um resultado bem documentado pode ser tão específico quanto “o filtro voltou no desktop, mas a restauração de foco no celular ainda não foi testada”.

Para orientar a evolução do próprio projeto, use os [cenários](cenarios.md) em sessões separadas. Uma versão nova só demonstra vantagem quando melhora uma tarefa sem prejudicar as anteriores.
