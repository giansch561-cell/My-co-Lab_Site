# Até à publicação do My-co-Lab

**Data prevista** — 15 de janeiro de 2027

**Estado a 30 de novembro de 2026** — 3 de 7 marcos concluídos

- [x] Definir a estrutura, a navegação e a identidade visual.
- [x] Ter a prévia em Django a funcionar no Raspberry Pi em PT, DE e EN.
- [x] Verificar o [artigo da primeira frutificação](../articles/primeira-frutificacao-cogumelo-ostra.md) com fotografias, legendas e timelapse nos três idiomas.
- [ ] Fechar os conteúdos de lançamento e a reserva editorial do primeiro mês.
- [ ] Preparar domínio, alojamento, HTTPS e cópias da base de dados e dos ficheiros carregados.
- [ ] Testar fora de casa, no telemóvel e nos três idiomas com alguns conhecidos.
- [ ] Publicar e divulgar a primeira versão.

## Plano de ação até ao lançamento

**Uma prioridade de cada vez.** Em cada sessão de 30 a 45 minutos, trabalhar no próximo resultado da etapa em curso. Antes de fechar a sessão, registar o que foi concluído e o próximo passo. Confirmar o resultado antes de passar à etapa seguinte.

| Período | Prioridade | Resultado a confirmar |
|---|---|---|
| 30 de novembro a 6 de dezembro de 2026 | Primeira semana da reserva editorial | Concluído. A primeira semana de publicação tem três artigos e a reserva tem quatro artigos agendados no total. |
| 7 a 13 de dezembro | Continuar a reserva editorial | Oito artigos revistos e agendados, cada um em PT, DE e EN. |
| 14 a 20 de dezembro | Fechar a reserva editorial | Doze artigos agendados, com pelo menos três em cada uma das quatro semanas da reserva. |
| 21 a 27 de dezembro | Primeiro PDF pago | Rever «Cultivar cogumelos-ostra num saco pronto», da abertura à primeira colheita, com imagens próprias e uma folha de acompanhamento. Confirmar que a versão final abre no telemóvel. |
| 28 de dezembro a 3 de janeiro de 2027 | Preparar a publicação | Ter domínio, alojamento e HTTPS preparados. Fazer uma cópia da base de dados e dos ficheiros carregados e confirmar que se podem recuperar. |
| 4 a 10 de janeiro | Segundo PDF pago | Escolher o tema a partir do material mais adiantado e rever a versão para a data prevista na reserva. |
| 11 a 14 de janeiro | Testar a versão de lançamento | Com alguns conhecidos, abrir o site fora da rede de casa e no telemóvel. Testar PT, DE e EN, ligações, imagens, vídeos e a publicação agendada. Corrigir os problemas que impedem a publicação. |
| 15 de janeiro | Publicar | Abrir o endereço público num telemóvel fora da rede de casa e confirmar que a página inicial e os conteúdos de lançamento estão acessíveis. |

As metas de quatro, oito e doze artigos são pontos de revisão. Se a prévia por HTTPS ainda não estiver pronta a 3 de janeiro, dar prioridade à publicação na semana seguinte e decidir em conjunto a nova data do segundo PDF.

Registar novas ideias na [lista de retoma](ideas.md). Os avisos por e-mail têm um ponto de retoma no fim deste plano. A loja completa, a área privada, o vídeo promocional e alterações à GrowBox podem ser tratados em sessões próprias depois do lançamento.

## Trabalhos até à publicação

### 1. Decidir domínio e alojamento

- [ ] Confirmar o nome público e escolher o domínio principal.
- [ ] Escolher entre publicar no Raspberry Pi e usar alojamento externo. Confirmar o que fica no Raspberry Pi, incluindo a origem das imagens e medições da MycoBox Live.
- [ ] Registar o domínio escolhido e anotar onde se gerem o domínio, o DNS e o alojamento.

A decisão sobre domínio e alojamento pode ser preparada enquanto a produção de novos artigos está em pausa.

### 2. Fechar os conteúdos de lançamento e retomar a reserva

- [ ] Rever em PT, DE e EN as páginas Início, Como tudo começou, À volta dos cogumelos, Cogumelos, Cultivo, MycoBox e Bibliografia. Confirmar títulos, resumos, imagens e ligações.
- [ ] Confirmar o percurso do artigo da primeira frutificação para a ficha Cogumelo-ostra e o método Cultivo num saco pronto. Rever a introdução ao projeto na página inicial e a secção «O que há de novo».
- [ ] Decidir se basta mostrar o e-mail de contacto ou se se inclui uma página de contacto. Rever a informação de privacidade aplicável à versão que será publicada.
- [ ] Retomar a reserva quando combinado. Confirmar «O que é uma micorriza?» no Django e preencher os horários em falta até perfazer três artigos por semana durante quatro semanas.
- [ ] Acabar o PDF «Cultivar cogumelos-ostra num saco pronto». Preparar o segundo PDF a partir do conteúdo mais adiantado. Rever fontes, imagens e legibilidade no telemóvel.

### 3. Preparar a versão pública

- [ ] Configurar o domínio, o DNS, o HTTPS e o serviço Django de produção. Confirmar o arranque após reinício.
- [ ] Rever as definições de produção do Django, as credenciais, o acesso à administração, o serviço de ficheiros estáticos e os ficheiros carregados. Executar `manage.py check --deploy` com as definições de produção. [Lista de publicação do Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).
- [ ] Copiar a base de dados e os ficheiros carregados, incluindo imagens e vídeos. Testar o restauro numa cópia separada.
- [ ] Preparar título e descrição da página inicial para pesquisa e partilha. Confirmar que o endereço público e o sitemap estão prontos.

### 4. Testar e publicar

- [ ] Entre 11 e 14 de janeiro, pedir a alguns conhecidos para abrir a prévia fora da rede de casa. Testar também no próprio telemóvel com dados móveis.
- [ ] Em PT, DE e EN, rever navegação, mudança de idioma, fichas, páginas, imagens, timelapses e MycoBox Live. Confirmar que um artigo agendado só aparece na data prevista e que entra em «O que há de novo».
- [ ] Corrigir os problemas que impedem a publicação e guardar uma cópia final.
- [ ] A 15 de janeiro, publicar pelo domínio oficial, repetir as verificações principais, submeter o sitemap e partilhar o link com os primeiros conhecidos. Recolher as primeiras opiniões.

A loja, o PayPal, a área pessoal, a análise de visitas, o vídeo promocional e as melhorias da GrowBox ficam na lista de retoma. Os avisos por e-mail da reserva continuam em pausa.

## Conteúdo em preparação

O percurso da [primeira frutificação](../articles/primeira-frutificacao-cogumelo-ostra.md) à ficha [Cogumelo-ostra](../articles/cogumelo-ostra.md) e ao método [Cultivo num saco pronto](../articles/cultivo-num-saco-pronto.md) está ligado na prévia.

A apresentação das imagens das duas fichas foi confirmada no telemóvel.

As primeiras fontes das fichas já estão na Bibliografia da prévia. [Royal Botanic Gardens, Kew · Oyster](https://growwild.kew.org/plants/oyster) · [Fine Funghi · Pilzbox](https://biopilz.ch/produkte/pilzbox/).

A migração `0009_livros_da_bibliografia` acrescenta os sete livros do catálogo editorial. O autor e a edição do «Pilzführer» ficam por confirmar no exemplar.

As sessões de trabalho são normalmente de 30 minutos.

## Reserva editorial

**Em pausa a 30 de novembro de 2026.** Seis artigos têm agendamento confirmado e cobrem as duas primeiras semanas. «O que é uma micorriza?» está pronto em PT, DE e EN, com o agendamento de 5 de fevereiro por confirmar no Django. Ao retomar, rever o estado no admin e preparar os cinco artigos ainda por escrever.

Publicar **3 a 5 artigos por semana**. Cada artigo conta como uma publicação e é preparado em PT, DE e EN.

Para lançar com quatro semanas de avanço, ter pelo menos **12 artigos revistos e agendados**. Uma cadência de cinco por semana requer **20 artigos** para as quatro semanas. Ter também dois PDFs acabados à data do lançamento. O artigo da primeira frutificação faz parte dos conteúdos de lançamento.

Depois de agendar os 12 artigos da reserva mínima, começar o primeiro guia em PDF pago, **Cultivar cogumelos-ostra num saco pronto**. [Notas para o guia](ideas.md#guia-de-cultivo-de-cogumelo-ostra-num-saco-pronto).

Guardar cada artigo revisto na administração do Django e usar **Agendar publicação** para definir a data e a hora da Suíça. Os textos de referência ficam no GitHub. [Como agendar artigos](../../django_site/README.md#agendar-artigos).

Para cada artigo, entregar o comando completo pronto a colar no terminal do VS Code ligado ao `myco-site`. O bloco obtém o texto do GitHub e confirma o horário depois de guardar no Django.

| Semana da reserva | Artigos | Guia em PDF |
|---|---|---|
| 22 a 28 de janeiro de 2027 | 3 a 5. [Como vive um fungo?](../articles/como-vive-um-fungo.md) agendado para dia 22 às 09h00. [O que são os primórdios?](../articles/o-que-sao-os-primordios.md) agendado para dia 25 às 09h00. [Como se espalham os esporos?](../articles/como-se-espalham-os-esporos.md) agendado para dia 27 às 09h00. Horas da Suíça. | |
| 29 de janeiro a 4 de fevereiro | 3 a 5. [O que é o substrato no cultivo de cogumelos?](../articles/o-que-e-o-substrato.md) agendado para dia 29 às 09h00. [Da colonização à frutificação](../articles/da-colonizacao-a-frutificacao.md) agendado para 1 de fevereiro às 09h00. [O que se vê debaixo do chapéu?](../articles/debaixo-do-chapeu.md) agendado para 3 de fevereiro às 09h00. Horas da Suíça. | 29 de janeiro |
| 5 a 11 de fevereiro | 3 a 5. [O que é uma micorriza?](../articles/o-que-e-uma-micorriza.md) em rascunho nos três idiomas para 5 de fevereiro às 09h00, hora da Suíça. | |
| 12 a 18 de fevereiro | 3 a 5 | 12 de fevereiro |

### Aviso de falta de artigos

- [x] Preparar a verificação diária das quatro semanas da reserva, com um mínimo de três artigos por semana. Cada artigo conta uma vez para os três idiomas. Na semana em curso, somam-se os artigos já publicados e os agendados.
- [ ] Ativação do aviso por e-mail em pausa. A verificação da reserva funciona no Raspberry Pi. Para retomar, ativar a verificação em dois passos na conta Gmail do projeto, criar a palavra-passe de aplicação e confirmar a entrega do primeiro aviso. [Configurar os avisos](../../django_site/README.md#avisos-por-e-mail-da-reserva-editorial).
