# Até à publicação do My-co-Lab

**Data prevista** — 15 de janeiro de 2027

**Estado a 1 de dezembro de 2026** — 3 de 7 marcos concluídos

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
| Até 6 de dezembro | Preparar o primeiro PDF | Escolher a estrutura do guia, reunir fotografias e notas do Projeto 1 e guardar os registos da segunda frutificação. |
| 7 a 20 de dezembro | Escrever e rever o guia de cultivo em saco | Terminar o texto base, escolher fotografias e preparar a folha de acompanhamento. Redigir as versões PT, DE e EN a partir do texto revisto. |
| 21 a 27 de dezembro | Preparar a primeira ficha paga | Proposta de tema «Cogumelo-ostra». Criar um modelo reutilizável e avaliar 1–2 CHF como preço inicial. Preparar a nota da segunda frutificação quando houver resultados. |
| 28 de dezembro a 3 de janeiro de 2027 | Preparar a publicação | Ter domínio, alojamento e HTTPS preparados. Fazer uma cópia da base de dados e dos ficheiros carregados e confirmar que se podem recuperar. |
| 4 a 10 de janeiro | Fechar os dois PDFs e decidir a disponibilização | Rever ficheiros, fontes, imagens e leitura no telemóvel. Decidir se ficam disponíveis para compra a 15 de janeiro e, nesse caso, testar pagamento e entrega antes do lançamento. |
| 11 a 14 de janeiro | Testar a versão de lançamento | Com alguns conhecidos, abrir o site fora da rede de casa e no telemóvel. Testar PT, DE e EN, ligações, imagens, vídeos e a publicação agendada. Corrigir os problemas que impedem a publicação. |
| 15 de janeiro | Publicar | Abrir o endereço público num telemóvel fora da rede de casa e confirmar que a página inicial e os conteúdos de lançamento estão acessíveis. |

A reserva editorial fica em pausa e o primeiro guia pode avançar já. A meta de 12 artigos mantém-se para quando se retomar a reserva. Se a prévia por HTTPS ainda não estiver pronta a 3 de janeiro, dar prioridade à publicação e rever em conjunto o que cabe na última semana.

Registar novas ideias na [lista de retoma](ideas.md). A loja inicial e a biblioteca pessoal entram no plano comercial. Funcionalidades adicionais da conta e o vídeo promocional ficam para depois do lançamento. A afinação da GrowBox pode avançar em sessões próprias, antes de se iniciar o Projeto 2.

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
- [ ] Acabar o guia e a primeira ficha paga até ao lançamento. Rever fontes, imagens e legibilidade no telemóvel.
- [ ] Documentar a segunda frutificação do Projeto 1 com datas, fotografias e notas. Preparar um artigo curto em PT, DE e EN, ligado ao registo da primeira frutificação. A nota no guia já inclui a fotografia e o peso da segunda colheita, de 86 g em fresco, a 2 de dezembro de 2026 às 21h15. O artigo e o timelapse final estão em preparação.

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

A análise de visitas e o vídeo promocional ficam na lista de retoma. Os avisos por e-mail da reserva continuam em pausa.

## Loja inicial e PayPal

- [x] Criar a conta empresarial PayPal do My-co-Lab separada da conta pessoal, em CHF.
- [x] Confirmar as contas Sandbox de comprador e vendedor. Validar as credenciais da aplicação de teste a partir do Raspberry Pi do site em 1 de dezembro de 2026.
- [ ] Escolher e confirmar um IBAN para receber as transferências da conta empresarial. A conta bancária do ordenado está associada ao PayPal pessoal.
- [x] Implementar no Django o produto de demonstração, a conta de cliente, o pagamento Sandbox em CHF e a biblioteca pessoal. Verificar o acesso privado ao PDF nos testes locais.
- [x] Ativar a loja na prévia do Raspberry Pi e concluir uma compra de 2 CHF no PayPal Sandbox. Em 1 de dezembro de 2026, o guia apareceu em «A minha biblioteca», com a data da compra e o botão para descarregar o PDF. [Instalar a loja de demonstração](../../django_site/README.md#loja-de-demonstração-no-raspberry-pi).
- [x] Confirmar a compra numa nova conta de cliente na prévia do Raspberry Pi, voltar a iniciar sessão e descarregar o PDF da biblioteca. Teste concluído em 1 de dezembro de 2026.
- [x] Mostrar a conta ativa na biblioteca e implementar a recuperação de palavra-passe em PT, DE e EN. O teste local confirmou que a compra se mantém após recuperar o acesso.
- [ ] Configurar o envio de e-mail no serviço da loja e testar a receção de uma ligação de recuperação no Raspberry Pi.
- [ ] Antes de ativar vendas reais, concluir as verificações da conta empresarial e testar o percurso completo do cliente.

## PDFs pagos para o lançamento

1. **Guia de cultivo de cogumelos-ostra num saco pronto.** O rascunho em português inclui a sequência da abertura à primeira colheita, três fotografias da primeira frutificação, uma folha de acompanhamento e o registo fotográfico da segunda colheita. Faltam rever o texto e preparar a edição final. [Rascunho do guia](../guides/cogumelo-ostra-saco-pronto.md).
2. **Ficha detalhada de cogumelo-ostra.** Proposta para o primeiro PDF curto, com características, habitat, imagens e fontes. Manter a ficha breve gratuita no site e usar o modelo da ficha paga nas próximas espécies. Avaliar 1–2 CHF por ficha como preço inicial. O preço do guia e o meio de venda ficam por decidir.

## GrowBox e próximo cultivo

- [ ] Guardar as fotografias e os registos de temperatura, humidade e funcionamento do ventilador e do humidificador da segunda frutificação. Anotar o aspeto dos cogumelos à medida que crescem.
- [ ] Verificar a renovação de ar da caixa e observar a evolução da humidade após os ciclos do ventilador. Se houver medidor, acompanhar o CO₂ no interior. Pés compridos e chapéus pequenos no cogumelo-ostra justificam investigar a renovação de ar. [Cornell Small Farms · Seven Stages of Cultivation](https://smallfarms.cornell.edu/resources/methods-of-commercial-mushroom-cultivation-in-the-northeastern-united-states/2-seven-stages-of-cultivation/).
- [ ] Testar um ajuste de ventilação ou de humidificação de cada vez e registar o efeito. Agendar alterações maiores entre cultivos.
- [ ] Escolher uma espécie para o Projeto 2 depois de afinar a caixa. Considerar primeiro um Pleurotus rosa (Rosenseitling) ou amarelo (Zitronenseitling), com requisitos adequados à caixa. O champignon continua como opção para um projeto com outro método de cultivo. [Penn State Extension · Mushrooms Substrate Management](https://extension.psu.edu/forage-and-food-crops/mushrooms/substrate-management).

O Projeto 2 pode começar antes de 15 de janeiro se a caixa estiver pronta e houver tempo. A publicação do site tem o seu próprio calendário.

## Conteúdo em preparação

O percurso da [primeira frutificação](../articles/primeira-frutificacao-cogumelo-ostra.md) à ficha [Cogumelo-ostra](../articles/cogumelo-ostra.md) e ao método [Cultivo num saco pronto](../articles/cultivo-num-saco-pronto.md) está ligado na prévia.

A apresentação das imagens das duas fichas foi confirmada no telemóvel.

As primeiras fontes das fichas já estão na Bibliografia da prévia. [Royal Botanic Gardens, Kew · Oyster](https://growwild.kew.org/plants/oyster) · [Fine Funghi · Pilzbox](https://biopilz.ch/produkte/pilzbox/).

A migração `0009_livros_da_bibliografia` acrescenta os sete livros do catálogo editorial. O autor e a edição do «Pilzführer» ficam por confirmar no exemplar.

As sessões de trabalho são normalmente de 30 minutos.

## Reserva editorial

**Em pausa a 30 de novembro de 2026.** Seis artigos têm agendamento confirmado e cobrem as duas primeiras semanas. «O que é uma micorriza?» está pronto em PT, DE e EN, com o agendamento de 5 de fevereiro por confirmar no Django. Ao retomar, rever o estado no admin e preparar os cinco artigos ainda por escrever.

Publicar **3 a 5 artigos por semana**. Cada artigo conta como uma publicação e é preparado em PT, DE e EN.

A meta para quatro semanas de avanço é ter pelo menos **12 artigos revistos e agendados**. Uma cadência de cinco por semana requer **20 artigos** para as quatro semanas. O artigo da primeira frutificação faz parte dos conteúdos de lançamento.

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
