# Manutenção do perfil

O perfil usa Python 3.10+ e apenas a biblioteca padrão. Imagens e ícones essenciais ficam no próprio repositório. As ilustrações e os ícones funcionais foram criados para este perfil; os rótulos das tecnologias são texto, não selos de certificação.

## Editar

O conteúdo está em `profile.json`. Mantenha as versões `en` e `pt-BR` coerentes. Depois de editar, execute a partir da raiz:

```bash
python3 scripts/build_profile.py
python3 scripts/check_profile.py
python3 -m unittest discover -s examples/evaluation-lab -p 'test_*.py' -v
```

O gerador atualiza os dois READMEs e os SVGs. Arquivos de documentação e código da demonstração são editados diretamente. O gerador não modifica repositórios externos nem a conta do GitHub.

## Calendário de atividade de 2026

O calendário no README é um registro de 31 de dezembro de 2026. Ele combina o calendário de contribuições do GitHub com a visualização diária de tokens do perfil do Codex. O gráfico oficial do GitHub continua independente.

O arquivo [activity-2026.json](../data/activity-2026.json) contém apenas níveis diários. Cada linha de uma fonte representa um mês de janeiro a dezembro. Cada caractere representa um dia do mês, em ordem. O nível `0` indica ausência de atividade registrada e os níveis `1` a `4` seguem a intensidade da cor na fonte correspondente. O símbolo `-` marca os dias de 1 a 3 de janeiro, fora da captura do Codex.

O [gerador do calendário](../scripts/activity.py) usa as datas exibidas em cada fonte. A divisão verde e azul indica uso das duas ferramentas no mesmo dia. A soma de dias distintos é 107 + 116 − 6 = 217. Os números de tokens e as sequências no texto vieram do resumo do Codex. A cor de uma célula indica apenas uma faixa de uso.

Para atualizar o registro, use dados agregados das duas fontes, confira o período e os números dos textos nos dois idiomas e rode os comandos de geração e validação acima. Mantenha capturas, nomes de repositórios privados e históricos de conversa fora do perfil público.

## Adicionar contatos

O campo `contact` aceita uma lista de objetos com `label` e `url`. Adicione apenas destinos atuais e verificados. O campo vazio omite a seção, evitando links fictícios.

## Adicionar projetos reais

`selected_projects` recebe objetos com `name`, `url` e `summary`, sendo `summary` um objeto com textos `en` e `pt-BR`. Inclua apenas trabalhos que possam ser publicados. A lista vazia omite a seção.

Projetos profissionais privados podem ser descritos em nível geral, respeitando o que pode ser divulgado. As notas incluídas neste pacote são referências independentes, não estudos de caso corporativos.

## Automação

O workflow verifica se os arquivos gerados estão atualizados, valida referências locais e SVGs e executa os testes e a demonstração. Ele é acionado por push, pull request ou manualmente. Não escreve na conta nem produz commits artificiais. A política de Dependabot acompanha a dependência do GitHub Actions mensalmente.

Confira o resultado da publicação em [Verify profile](https://github.com/RuhamPires/ruhampires/actions/workflows/verify.yml).

## Conferir a apresentação

Confira o perfil no GitHub em inglês e português, nos temas claro e escuro. Em telas de até 600 pixels, o calendário usa duas linhas de seis meses para manter os dias legíveis.

[Voltar ao perfil](../README.pt-BR.md)
