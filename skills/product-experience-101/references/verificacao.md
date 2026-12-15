# Verificar o trabalho

Separar três coisas: o que foi lido no código, o que foi visto renderizado e o que é julgamento. Um relato só afirma o que uma delas sustenta. As ferramentas imprimem pouco por padrão e gravam o detalhe em arquivo: ler o resumo e abrir o detalhe só do que for investigar.

## Página renderizada

Com um navegador Chromium já instalado, para páginas locais com dados fictícios:

~~~text
python scripts/navegador.py PAGINA [...] --saida PASTA [--tamanhos essencial] [--varrer]
    [--roteiro PASSOS.json] [--seguir N] [--capturas auto|todas|nenhuma] [--tema escuro] [--json]
~~~

- **Tamanhos e geometria.** Mede cada tamanho e agrupa os achados por causa, defeitos funcionais primeiro. Critérios e seleção de tamanhos em [adaptação](adaptacao.md).
- **Estilo computado.** Faixas em bordas e pseudo-elementos, famílias de cor por papel, fonte efetivamente usada, percurso de foco por teclado, alvos pequenos e ações só por mouse.
- **Capturas.** `auto` grava a página base e os tamanhos com achado. Usar `nenhuma` em medições repetidas e `todas` só quando for comparar o conjunto.
- **Navegação.** `--seguir N` percorre links internos e grava a navegação alcançada como fonte de descoberta.
- **Estados em uso.** `--roteiro` executa um percurso e mede a tela a cada observação:

~~~json
[{"observar": "inicial"},
 {"clicar": "#enviar"},
 {"observar": "com erro", "capturar": "form"},
 {"preencher": "#email", "texto": "ana@exemplo.test"},
 {"tecla": "Enter"},
 {"esperar": ".confirmacao"},
 {"observar": "enviado"}]
~~~

Passos: `abrir`, `clicar`, `preencher` com `texto`, `tecla`, `rolar`, `esperar` (milissegundos ou seletor), `tamanho` e `observar`. Cada observação informa diálogos abertos, campos inválidos, avisos e o que apareceu de novo desde a anterior, como sobreposição ou conteúdo fora da tela. `capturar` recorta o seletor indicado em vez de fotografar a página inteira. Guardar o roteiro junto ao trabalho: ele repete a conferência depois de cada correção.

Não instala nada, recusa endereços que não sejam locais e não envia dados. Sem navegador sai com código 1, não gera arquivo e pede a rota manual. Havendo no projeto testes de interface ou uma ferramenta de automação já configurada, preferir o que existe. Emulação não é aparelho físico.

### Rota manual

Vale sem navegador, em aplicativo nativo e em qualquer plataforma que a ferramenta não alcança. Usar simulador, aparelho ou ferramenta de inspeção do ambiente e dizer qual foi.

1. Abrir a superfície no estado em questão e fazer a tarefa até o fim.
2. Percorrer com teclado: ordem, indicador visível, nada cobrindo o foco, saída de diálogos.
3. Variar a largura do menor ao maior tamanho, ampliar a 200%, trocar tema e movimento reduzido.
4. Provocar os estados que a mudança toca. A lista está em [autocrítica](critica.md).

Sem nenhum meio de renderizar, registrar o que foi inspecionado só no código, deixar a validação visual pendente e não descrever aparência, foco ou comportamento como vistos.

## Leitura do código

~~~text
python scripts/sinais.py PASTA_DA_INTERFACE [--detalhe] [--json]
~~~

Agrupa por arquivo faixas de borda, cor em muitos papéis, padrões de fundo, símbolos recorrentes em rótulos distintos, foco removido, zoom bloqueado, movimento sem redução, fonte sem fallback, `100vh` sem alternativa dinâmica e largura fixa em pixels. `--detalhe` traz motivo, alternativa e exceção de cada grupo. O código não revela a aparência da textura, o sentido do ícone, estilos computados, temas, estados ou área visível. Ausência de alertas não aprova o design.

## Capturas comparáveis

Fixar entre antes e depois: tamanho da janela, tema, dados, relógio e fuso (`--relogio`, `--fuso`), idioma, rolagem e ambiente.

~~~text
python scripts/imagens.py ANTES.png DEPOIS.png
~~~

Compara pelos pixels. Arquivos que diferem só em metadados são a mesma imagem. Pixels diferentes provam que algo mudou, não que melhorou. Captura de proposta não é resultado implementado, e evidência de um aparelho não serve a outro.

## Acessibilidade e entrada

Para web, os números da WCAG 2.2. Nas demais plataformas, o equivalente.

| Verificar | Referência |
| --- | --- |
| Contraste de texto 4,5:1, texto grande 3:1, componentes e gráficos 3:1 | 1.4.3 e 1.4.11, AA |
| Informação que não depende só de cor | 1.4.1, A |
| Texto ampliado a 200% e conteúdo em 320 px de largura sem rolagem nas duas direções | 1.4.4 e 1.4.10, AA |
| Foco visível e não totalmente encoberto por conteúdo fixo | 2.4.7 e 2.4.11, AA |
| Alvo de 24 por 24 px ou espaçamento equivalente. 44 px é o critério AAA | 2.5.8 e 2.5.5 |
| Arrastar tem alternativa de um toque | 2.5.7, AA |
| Erro identificado em texto, com sugestão, e prevenção em ações com consequência | 3.3.1, 3.3.3 e 3.3.4 |
| Nome, função e estado dos controles, e mensagens de estado anunciadas | 4.1.2 e 4.1.3 |

## Projeto e regressão

Rodar lint, testes e build do projeto e separar falhas que já existiam das introduzidas. Conferir as operações originais, inclusive as raras. Comparar a mesma tarefa antes e depois por ações, idas e voltas e campos redigitados. Afirmar ganho de tempo, peso ou latência só quando medido, com o método.

Resultado válido se reaproveita. Ele vence quando muda algo de que depende: leiaute compartilhado, tokens, dados de teste, regra de negócio, largura ou tema. Nesse caso, inspecionar de novo só os contextos afetados.

## O que relatar

Em poucas linhas: o que mudou, onde abrir, o que foi visto renderizado e em quais tamanhos, o que ficou só no código e o que não pôde ser acessado. Em alcance integral, os números da conferência com a origem do denominador. Não usar nomes reais, endereços com tokens, credenciais nem dados pessoais em registros e capturas.
