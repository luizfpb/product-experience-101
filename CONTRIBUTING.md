# Contribuir com o Product Experience 101

Uma contribuição é mais fácil de avaliar quando começa com um pedido que outra pessoa pode repetir.

1. Abra uma issue com o cenário, o resultado observado e a mudança esperada. Remova dados pessoais, URLs privadas, credenciais e capturas de produção.
2. Crie uma branch curta a partir da versão atual da branch principal. Para contribuir de outra conta, trabalhe em um fork.
3. Edite a fonte em [skills/product-experience-101](skills/product-experience-101). Mantenha as orientações centrais concisas. Coloque detalhes específicos de tarefa nas referências e adicione um link no arquivo de entrada.
4. Rode a suíte abaixo. Para mudanças de comportamento, compare o caso novo e pelo menos um cenário anterior em [docs/cenarios.md](docs/cenarios.md) ou siga o [roteiro de avaliação](evals/README.md). Informe os limites do teste e marque como pendente o que não foi executado.
5. Atualize a documentação de uso e o histórico quando a mudança afetar usuários. Abra um pull request com a tarefa, a alteração e a evidência da melhoria.

~~~sh
python -m unittest discover -s tests -v
~~~

Use Python 3.10 ou superior. A suíte usa a biblioteca padrão. Ela verifica estrutura, links, exemplos, avisos de licença e utilitários. A qualidade das respostas do agente precisa de revisão separada.

## Critérios de revisão

- Manter instruções aplicáveis a outros produtos. Casos específicos devem ser exemplos opcionais, com dados sintéticos.
- Evitar ampliar o escopo de uma correção pontual, introduzir chamadas externas desnecessárias ou exigir ferramentas pagas.
- Verificar se a mudança preserva ações existentes, acessibilidade e tratamento honesto de limitações.
- Manter a documentação em português e o resumo em inglês coerentes. Não editar cópias instaladas como se fossem a fonte do projeto.
- Manter o aviso MIT na raiz e na pasta instalável. Use apenas contribuições que você possa oferecer sob essa licença.

## Preparar uma versão

Revisar as mudanças desde a última tag, executar a suíte e repetir cenários de uso. Registrar o que mudou em CHANGELOG.md. Criar uma tag de versão a partir do commit revisado e publicar uma release com notas breves. Testar a instalação em uma pasta de exemplo limpa.
