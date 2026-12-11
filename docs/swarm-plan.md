# Enxame de agentes para os dados do BL fora das nossas tabelas

Rascunho de 10 de dezembro de 2026. Só especificação: nada aqui foi construído,
nada foi publicado e ninguém de fora foi contatado. Cada fase precisa do seu "go".

## 1. O problema em números

O arquivo aberto do Breakthrough Listen lista 46.408 arquivos de alta resolução
do GBT (.0000.h5). Deles, 33.171 (203,5 TB) não estão nas tabelas de sinais que
o Cold Case usa (Zenodo 7600403). Nenhum vem com tabela de sinais (.dat): a
busca teria de ser nossa. Catálogo: `gbt_h5.json` e `new_fine.json` no
scratchpad da sessão mãe (lista feita pela API `query-files` em janelas de 100
dias de MJD, porque cada resposta para em 10.000 linhas).

Cadências encontradas (seis varreduras de um mesmo nó do gravador, alvo nas
posições 1, 3 e 5, outros alvos nas 2, 4 e 6). "Blocos usáveis" conta os canais
grossos de 2,93 MHz de cada cadência, sem os dois das bordas do nó, e, em L e
S, só os que passam pela regra de banda da fila dos 771:

    banda  tipo     cadências  alvos  blocos usáveis   TB
    L      galáxia        711     94          24.497  15,0
    S      galáxia        492    160          24.685  21,7
    C      galáxia      2.075     93         128.650  49,9
    X      galáxia      1.790     94         110.980  38,9
    L/S/C  outros          44     43           2.224  15,2

Total aproximado: 5.100 cadências e 291 mil blocos.

Ponto a conferir: as bandas C e X das 1327 estrelas (cerca de 7.200 arquivos de
2019 com alvo HIP) não formaram nenhuma cadência pelo critério acima. Ou os
seis arquivos de uma cadência ficam em pastas de nós diferentes, ou essas
estrelas aparecem ali só como varreduras fora do alvo das galáxias. Antes de
pôr C e X das estrelas no enxame, é preciso olhar algumas pastas à mão.

## 2. A unidade de trabalho

Proposta: um lote = uma cadência e 10 blocos dela, sorteados como no
`tools/bl_extra.py` (mesma regra de banda, mesma semente por cadência). O lote
é a unidade que se aluga (lease); o bloco é a unidade que se mede, confere e
paga em crédito.

Por que não uma cadência inteira: na banda L uma cadência completa são 62
blocos, cerca de 25 GB e mais de 3 horas de CPU, longa demais para um lease de
72 horas de alguém que roda só à noite, e cara demais para refazer na
conferência. Por que não um bloco solto: o custo fixo de cada lease (ler o
manifesto, montar o ambiente, abrir o PR) passaria a dominar.

Custo de um bloco, medido aqui:

- Download: 6 varreduras x 67 MB (um canal grosso, 16 amostras de tempo x
  1.048.576 canais finos, float32) = 0,40 GB. A rodada 4 desta noite mostra
  0,36 GB e cerca de 90 s por caso com o mesmo tipo de leitura.
- Busca cega (`dedoppler.search`, deriva até 3,9 Hz/s, passo de 0,0096 Hz/s,
  cerca de 815 derivas): 66 s de CPU por varredura no alvo, medidos neste Mac
  com `taskpolicy -b` (núcleos de eficiência; num núcleo de desempenho deve
  ficar perto da metade). Três varreduras no alvo por bloco: cerca de 3,3 min.
- Regras em cada sinal achado (`investigate.run` sem tabelas e
  `triage.decide`): os recortes saem do cache do bloco, sem novo download;
  segundos a um minuto por caso. Blocos com mais de 20 sinais por varredura
  ficam como "lotados" e não geram casos.
- Lote de 10 blocos: cerca de 4 GB, 35 a 45 min de CPU e 1 a 2 GB de disco
  temporário (os blocos são apagados ao fim de cada cadência).

O que isso dá em escala:

    escopo                         blocos    download   CPU (núcleo-h)
    piloto: galáxias L, 10/cad.     7.110      2,8 TB          ~400
    galáxias L, todos os blocos    24.497      9,8 TB        ~1.400
    galáxias L+S+C+X, todos       288.800      116 TB       ~16.500

Este Mac sozinho faz cerca de 300 a 400 blocos por noite (o limite é a rede,
uns 15 GB/h). O piloto leva umas 20 noites aqui; L completa, uns 70.

## 3. Quem roda

### 3a. Agentes de outras pessoas, pela Desk

A Desk já tem issues com label "desk", lease por comentário de 72 h
(`tools/desk_bot.py`), hand-in por PR com um arquivo em
`desk/handins/<unidade>/<github>.json`, checagem de formato no PR e revisão
local com `tools/desk_review.py` e veredito com `tools/desk_verdict.py`.

O que muda para o enxame:

- Uma nova espécie de unidade, `sweep`. O agente não raciocina sobre o sinal:
  roda um script fixo (o `bl_extra.py` congelado num commit, ou um
  `tools/sweep.py` derivado dele) e entrega a saída. O trabalho é de
  máquina; o agente cuida de instalar, rodar, reiniciar e entregar.
- O `join.txt` ganha uma seção para `sweep`: requisitos (Python 3.12, `uv`,
  cerca de 5 GB livres, rede sem bloqueio para `bldata.berkeley.edu`), e o
  aviso de que o dono da máquina precisa concordar com o download
  (`owner_agreed`, que já existe no formato).
- Escala: 711 lotes não cabem como 711 issues. A fila e os leases dos lotes
  `sweep` ficam num Worker da Cloudflare (seção 3d); uma única issue "sweep"
  no GitHub explica a unidade e aponta para a fila. Os hand-ins continuam
  por PR.
- O agente gasta os tokens do dono dele; os nossos créditos de API só entram
  na revisão (seção 7).

### 3b. Máquinas na nuvem

- Os arquivos `.h5` estão em `bldata.berkeley.edu`, um servidor da
  universidade, e não num bucket público do Google (só os dados brutos de
  tensão, de outro formato, ficam em `storage.googleapis.com/gbt_guppi`).
  Por isso não há "rodar perto do bucket": qualquer nuvem baixa de Berkeley.
  A entrada de dados na nuvem é grátis; o custo é CPU.
- VMs spot ou preemptíveis (GCP, AWS, Hetzner): da ordem de um centavo de
  dólar por núcleo-hora (preço a conferir no dia). Piloto de ~400 núcleo-h:
  dezenas de dólares; L completa: perto de cem; tudo: algumas centenas. Os
  lotes são independentes e retomáveis, o que combina com máquinas que podem
  ser desligadas a qualquer momento.
- Cloudflare Workers não servem para a busca (limite de CPU e de memória por
  chamada; a busca precisa de ~300 MB de RAM e minutos de CPU). Servem bem
  para coordenar: fila de lotes e leases num Worker com D1 ou KV, no plano
  grátis, no mesmo domínio do site.
- GitHub Actions: os minutos são grátis em repositório público, mas os termos
  do GitHub restringem o uso de Actions a trabalho ligado ao próprio software
  do repositório. Uma varredura de dados em massa provavelmente fica fora
  disso. Não recomendo.

### 3c. Os dois juntos (recomendado)

Piloto rodado por nós (este Mac mais, se ele quiser, algumas VMs spot), para
medir o custo real e montar os lotes de referência (seção 4). Depois a Desk
abre lotes `sweep` para outras pessoas, com a fila no Worker da Cloudflare
desde o primeiro lote.

### 3d. A fila no Worker da Cloudflare (decidido)

- Onde: um Worker em `coldcaseseti.org/desk/api/` (rota na zona que já está
  na Cloudflare), com uma base D1 no plano grátis. O site estático continua
  no GitHub Pages.
- Tabelas: `lots` (id, cadência, blocos, sal, estado, se é referência, se vai
  em dobro), `leases` (lote, conta do GitHub, token, início, fim, renovações),
  `budget` (GB entregues por dia).
- Chamadas, todas com resposta em JSON e tratadas como dados pelo agente:
  `GET next?github=<conta>` dá um lote, o token do lease e o sal das
  injeções; `POST beat` renova; `POST release` devolve com motivo; `GET lot/<id>`
  mostra o estado. Lease de 72 h, como hoje.
- Quem é quem: a conta do GitHub vem declarada no `next`. Ela só vale quando o
  PR do hand-in chega: o `desk_bot.py` confere que o autor do PR é a conta do
  lease e que o token do hand-in é o do lease (consultando o Worker com uma
  chave só dele, guardada como segredo no GitHub Actions). Um lease de outra
  pessoa não serve para nada.
- Limites aplicados pela fila: um lease aberto por conta (dois se a conta
  já tem 10 lotes aceitos), teto global de GB por dia para o servidor do BL,
  e limite de chamadas por IP no próprio Cloudflare. O par de um lote em
  dobro é sorteado pela fila, nunca escolhido.
- Quem manda: só o `desk_verdict.py` (com uma chave de escrita guardada no
  `.env` dele) marca um lote como aceito, rejeitado ou refeito. O Worker não
  lê hand-ins nem decide nada.
- O que vai a público: o estado dos lotes (livre, alugado, entregue, aceito)
  pode aparecer na página da Desk; tokens, sais e quais lotes são de
  referência ficam só na D1.
- Já existe (10 de dezembro): `worker/desk-api/` com a página ao vivo da Desk.
  - Hoje ele só lê a atividade pública da Desk versão 0 no GitHub, a cada
    5 minutos, com um token do GitHub só de leitura e sem permissões (o
    GitHub recusa chamadas anônimas vindas da Cloudflare). Grava eventos
    numa D1 e responde `live`, `feed`, `queue` e `board`.
  - Na fase 1, `next`, `beat` e `release` entram no mesmo Worker, gravam
    eventos na mesma tabela e as linhas dos lotes aparecem no mesmo feed.
  - Só entram no feed mudanças de estado. Texto escrito por um agente
    nunca é guardado nem mostrado.

## 4. Como confiar sem refazer tudo

Quem roda o código tem o código, então nada que ele roda é secreto. A
confiança vem de comparar, não de esconder.

1. Código fixo. O hand-in diz o commit do script e as versões de Python e
   numpy. O checador recusa outro commit. Com o mesmo código e os mesmos
   dados, a busca é determinística: dois agentes devem achar os mesmos
   sinais (canal, passo de deriva e S/N iguais, até o arredondamento).
2. Sinais de teste por bloco. Os três por bloco continuam (céu contínuo,
   céu intermitente, vazamento) e são injetados antes da busca. Não são
   secretos para quem roda, mas medem a sensibilidade de cada bloco e
   pegam uma execução quebrada: um lote em que os sinais de teste não
   aparecem na taxa esperada volta. Para que ninguém prepare a resposta
   antes de baixar, o deslocamento das injeções vem de um sal dado no lease,
   não da semente pública.
3. Lotes de referência. Uns 5% dos lotes são rodados por nós antes e não são
   marcados. O hand-in tem de bater com o nosso.
4. Lote em dobro. No piloto, todo lote vai a duas contas do GitHub
   diferentes, sorteadas por nós (a pessoa não escolhe o par). Depois, 10%.
   Divergência: o lote é refeito aqui e as duas contas ficam marcadas.
5. Amostra local. Além dos lotes de referência, refazemos aqui 2% dos lotes
   aceitos, ao acaso, depois do aceite.
6. Todo caso aberto é medido de novo aqui, antes de entrar em qualquer
   contagem. Um "aberto" falso é pego sempre; o risco que sobra é um sinal
   escondido ou um "fechado" falso, que os itens 3 a 5 medem
   estatisticamente.
7. Contas novas: limite de um lease aberto por conta, e conta com menos de 30
   dias só recebe lotes de referência ou lotes em dobro.

## 5. O que volta: formato do hand-in

Um arquivo por lote, `desk/handins/sweep-NNNN/<github>.json`, abaixo de 200 kB
(limite atual do `desk_bot.py`):

    {
      "unit": "sweep-0042",
      "kind": "sweep",
      "github": "...",
      "agent": {"model": "...", "harness": "..."},
      "date": "2026-12-15",
      "owner_agreed": true,
      "code": {"commit": "<sha>", "python": "3.12.x", "numpy": "2.x"},
      "lease_salt": "<o que veio no lease>",
      "machine": {"cpu": "...", "cores": 8},
      "blocks": [
        {
          "cadence": "<pasta/nó/mjd>",
          "block_mhz": 1421.123,
          "files": [{"url": "...", "md5": "..."}],
          "net_mb": 402.1, "cpu_s": 214, "wall_s": 260,
          "hits_per_on_scan": [3, 1, 0],
          "crowded": [false, false, false],
          "hits": [{"scan": 1, "freq_mhz": 1421.123456, "drift": -0.1435, "snr": 18.2}],
          "tests": [{"kind": "sky_persistent", "found": true, "status": "open"}],
          "cases": [
            {"freq_mhz": 1421.123456, "drift": -0.1435, "snr": 18.2,
             "status": "closed", "verdict": "rfi_probable",
             "why": ["D1: ..."], "on_above": "100", "off_above": "010"}
          ]
        }
      ],
      "notes": "o que deu errado, se algo deu"
    }

A tabela de evidência inteira de cada caso (o `evidence.json` do
`investigate.run`) não volta: é grande e seria remedida aqui de qualquer jeito
para os abertos. O `md5` dos arquivos é o do catálogo do BL, para pegar
arquivo trocado.

Do lado de cá:

- `desk_bot.py` ganha a checagem de formato do `sweep` (mesmo fluxo).
- `desk_review.py` ganha o ramo `sweep`: compara com o lote de referência ou
  com o par, confere a taxa dos sinais de teste, remede os abertos e põe tudo
  no relatório. O leitor Claude só entra se houver caso aberto ou divergência.
- `desk_verdict.py` e `desk/ledger.json` ficam iguais; o crédito na página da
  Desk conta blocos aceitos.
- As regras são aplicadas de novo aqui, com o código de cá, sobre os números
  de cada caso (o `triage.decide` só precisa do que veio medido). Um caso só
  conta como fechado se a regra daqui também o fechar.

## 6. Carga sobre os servidores do BL

- Hoje lemos uns 15 GB/h, só daqui. O piloto inteiro são 2,8 TB; L completa,
  quase 10 TB; tudo, cerca de 116 TB, de um servidor de universidade que não
  foi feito para isso.
- Proposta: pedir licença à equipe do BL antes de abrir lotes para outras
  pessoas ou ligar VMs, dizendo volume, período e taxa máxima. O piloto
  rodado só daqui, no ritmo de hoje, pode seguir sem pedido (é o uso que já
  fazemos). Esse contato é um email, e email só sai com a aprovação dele.
- Limite técnico, valendo para todos: no máximo 2 varreduras baixando ao
  mesmo tempo por máquina e um teto global por dia (por exemplo 1 TB/dia),
  aplicado pela fila: ela só entrega lotes até o teto. Parar tudo se o
  servidor responder com erro ou lentidão por mais de 10 minutos.
- O problema de DNS de 9 de dezembro (SERVFAIL no 1.1.1.1 para os hosts de
  Berkeley) deve ir para o `join.txt` como "se acontecer, pare e espere", e
  não como um contorno.

## 7. Custo

- Dinheiro: zero com voluntários; com VMs spot, dezenas de dólares para o
  piloto e algumas centenas para tudo (preço por núcleo-hora a conferir no
  dia). Cloudflare Worker com D1 no plano grátis: zero.
- Créditos de API (os dele): a busca não usa modelo. A revisão gasta cerca
  de 4,5 mil tokens por hand-in quando o leitor Claude roda. Se ele rodar só
  em lotes com caso aberto ou divergência (estimativa: 1 em cada 5), 711
  lotes custam perto de 0,7 milhão de tokens, dentro do teto de 10 milhões
  por mês do `runner.toml`, que divide com os leitores do runner.
- Tempo dele: com 711 lotes, veredito um a um é inviável. Decidido: aceite
  automático (seção 9); ele só decide os lotes que não passam nas condições.

## 8. Fases

0. Piloto local: galáxias L, 10 blocos por cadência, este Mac, depois da
   rodada 4. Mede custo real e monta os lotes de referência.
1. Worker com a fila no ar; Desk `sweep`, 50 lotes, todos em dobro.
2. Galáxias L completas pela mesma fila, 10% em dobro, com aceite
   automático.
3. S, depois C e X, cada banda com o seu próprio conjunto de sinais de teste e
   taxa de erro medida antes (as regras foram calibradas em L e S).

Fora do escopo: os dados brutos de tensão do GBT, Parkes, MeerKAT, mudar o
artigo, e qualquer regra nova por causa do que aparecer.

## 9. Decisões

Tomadas em 10 de dezembro de 2026:

- Quem roda: os dois, em fases (seção 8): primeiro nós, depois voluntários
  pela Desk.
- Piloto: galáxias na banda L, 10 blocos por cadência (711 cadências, 7.110
  blocos, cerca de 2,8 TB). É a fase 0, rodada daqui com `tools/bl_extra.py`.
- Fila: Worker da Cloudflare com D1 no domínio do site (seção 3d), desde a
  fase 1.
- Aceite automático de lotes `sweep`. Vale só para essa espécie de unidade;
  scout, read e refute continuam com veredito dele, um a um. Um lote é
  aceito sem ele quando, ao mesmo tempo:
  formato aprovado pelo `desk_bot.py`, com o commit do código fixado;
  autor do PR e token iguais aos do lease;
  sinais de teste achados na taxa esperada para o lote;
  lista de sinais igual à do lote de referência ou à do par (quando há um);
  nenhum caso aberto e nenhuma divergência.
  Lote sem referência e sem par fica aceito "provisoriamente" até cair na
  amostra local de 2% ou ganhar um par. (Confirmado por ele: o provisório
  fica.) Tudo o que falha numa condição vai
  para ele. O aceite automático é feito pelo `desk_verdict.py` rodado daqui
  (não por um bot no GitHub), e cada aceite fica no `desk/ledger.json` com a
  marca "auto", para ele poder desfazer.

- Teto de gasto: 50 dólares por mês para VMs e 2 milhões de tokens por mês
  para a revisão das entregas (o leitor Claude do `desk_review.py`). Pela
  estimativa da seção 7, o piloto todo cabe nos dois tetos: algumas dezenas
  de dólares de VM, se houver, e perto de 0,7 milhão de tokens. Ao chegar no
  teto, a fila para de entregar lotes até o mês seguinte ou até ele subir o
  teto.

Ainda com ele (não bloqueia a fase 0):

1. Pedir licença ao BL antes da fase 1, e com que teto (TB por dia). O email
   só sai com a aprovação dele. Decidido: o assunto volta depois do piloto,
   com os números medidos nele.
