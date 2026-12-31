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

## Resumo de atividade de 2026

O arquivo [summary-2026.json](../data/summary-2026.json) guarda o levantamento pessoal do autor para suas contas do GitHub e do Codex. O painel mostra os dias ativos, a maior sequência e o total de tokens em bilhões. Esses números abrangem várias contas e foram informados pelo autor. A atualização é manual.

A seção expansível usa o [gerador do resumo](../scripts/activity.py), que desenha um quadrado por dia do ano. Ele agrupa os dias da maior sequência, os demais dias ativos e os dias sem atividade. As posições indicam quantidades. Para reproduzir um calendário por data, seria necessário reunir as séries diárias de todas as contas.

O [calendário](../scripts/calendar_view.py) usa as intensidades diárias da captura parcial em [activity-2026.json](../data/activity-2026.json). Há 107 dias de GitHub e 116 dias de Codex. Seis datas aparecem nas duas fontes. O calendário cobre 217 dos 343 dias informados. Os 126 dias adicionais entram no total anual e ficam fora da distribuição por data até que haja registros diários. O cabeçalho apresenta o levantamento pessoal entre contas.

Ao atualizar o painel, confira o ano e a unidade de cada indicador, edite os totais e rode a geração e os testes acima. Guarde capturas e históricos particulares fora do repositório público.

## Adicionar contatos

O campo `contact` aceita uma lista de objetos com `label` e `url`. Adicione apenas destinos atuais e verificados. O campo vazio omite a seção, evitando links fictícios.

## Adicionar projetos reais

`selected_projects` recebe objetos com `name`, `url` e `summary`, sendo `summary` um objeto com textos `en` e `pt-BR`. Inclua apenas trabalhos que possam ser publicados. A lista vazia omite a seção.

Projetos profissionais privados podem ser descritos em nível geral, respeitando o que pode ser divulgado. As notas incluídas neste pacote são referências independentes, não estudos de caso corporativos.

## Automação

O workflow verifica se os arquivos gerados estão atualizados, valida referências locais e SVGs e executa os testes e a demonstração. Ele é acionado por push, pull request ou manualmente. Não escreve na conta nem produz commits artificiais. A política de Dependabot acompanha a dependência do GitHub Actions mensalmente.

Confira o resultado da publicação em [Verify profile](https://github.com/RuhamPires/ruhampires/actions/workflows/verify.yml).

## Conferir a apresentação

Confira o perfil no GitHub em inglês e português, nos temas claro e escuro. Em telas de até 600 pixels, o calendário se divide em semestres e o resumo usa uma grade mais estreita.

[Voltar ao perfil](../README.pt-BR.md)
