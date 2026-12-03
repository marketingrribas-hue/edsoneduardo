#!/usr/bin/env python3
"""Gera HTML (camadas editáveis), manifest de render e textos (LEGENDA/ROTEIRO) da série Mayra Souza."""
import re, json, os, shutil, html, sys

BUILD = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.dirname(BUILD)
OUT = sys.argv[1]  # pasta final de entrega
PROJ = os.path.join(OUT, '_projeto_editavel')

PET, MAR, CHA = '#123E48', '#F5F1E9', '#C5AB78'
HANDLE = '@mayrafc.souza'

# ---------------------------------------------------------------- parse
src = open(os.path.join(BUILD, 'roteiro.md'), encoding='utf-8').read()
days = []
for chunk in re.split(r'\n## ', src)[1:]:
    head, _, body = chunk.partition('\n')
    date, _, kind = head.partition(' · ')
    d = {'date': date.strip(), 'kind': kind.strip(), 'sections': {}, 'fontes': []}
    secs = re.split(r'\n### ', '\n' + body)
    for s in secs[1:]:
        t, _, b = s.partition('\n')
        b = b.split('**Fontes para conferência:**')[0]
        b = b.split('\n---')[0].strip()
        d['sections'][t.strip()] = b
    m = re.search(r'\*\*Fontes para conferência:\*\*(.*?)(\n---|\Z)', chunk, re.S)
    if m:
        d['fontes'] = re.findall(r'- \[(.+?)\]\((.+?)\)', m.group(1))
    days.append(d)
assert len(days) == 32, len(days)


def numbered(b):
    items = re.findall(r'^\d+\. (.+)$', b, re.M)
    return items


def paras(b):
    return [p.strip() for p in b.split('\n\n') if p.strip()]


# ---------------------------------------------------------------- editorial maps
CAT = {'04/12': 'Reforma Tributária', '05/12': 'Reforma Tributária', '06/12': 'Precificação',
       '07/12': 'ICMS no agro', '08/12': 'Reforma Tributária', '09/12': 'Reforma Tributária',
       '10/12': 'IBS e CBS', '11/12': 'ICMS no agro', '12/12': 'Precificação', '13/12': 'Precificação',
       '14/12': 'Reforma Tributária', '15/12': 'Cadastro fiscal', '16/12': 'IBS e CBS',
       '17/12': 'Reforma Tributária', '18/12': 'Venda futura', '19/12': 'Precificação',
       '20/12': 'Rotina fiscal', '21/12': 'ICMS no agro', '22/12': 'Precificação', '23/12': 'ICMS',
       '24/12': 'Véspera de Natal', '25/12': 'Natal', '26/12': 'Recesso', '27/12': 'Precificação no agro',
       '28/12': 'Reforma Tributária', '29/12': 'Precificação', '30/12': 'Reforma Tributária',
       '31/12': 'Ano Novo', '01/01': '2027', '02/01': 'ICMS', '03/01': 'Rotina fiscal',
       '04/01': 'Reunião fiscal'}
HOLIDAY = {'24/12', '25/12', '31/12', '01/01'}
COVER_HL = {'04/12': 'por onde começar', '07/12': 'Confira a operação', '08/12': 'fornecimento',
            '11/12': 'Diferimento', '12/12': 'Dois preços.', '14/12': 'funcionando',
            '16/12': 'provar', '21/12': 'conversar',
            '23/12': 'vale uma conversa', '27/12': 'por saca', '28/12': 'com a Reforma',
            '02/01': 'copiar uma nota'}
REEL_HL = {'10/12': 'diferentes.', '18/12': 'Releia o combinado.', '22/12': 'Margem em reais',
           '29/12': 'uma mudança', '04/01': 'pedido inteiro.'}
ITAL = {'06/12': 'errado', '15/12': 'conhece', '19/12': 'margem', '24/12': 'perto',
        '25/12': 'lembrar', '31/12': 'pensadas'}
EMPH = {
    '04/12': ['o pedido, a nota e o comprovante de recebimento', 'registra a operação', 'quando e quanto entrou',
              'Coloque os três lado a lado', 'ligar o fato ao pedido original', 'uma tarefa para cada área',
              'revisar cadastro, testar o emissor'],
    '05/12': ['modelos próprios', 'os documentos que sua empresa usa', 'procure o modelo e a situação da sua empresa',
              'o resultado do teste e a versão do emissor'],
    '06/12': ['o custo, as despesas variáveis e as condições do pedido', 'antes de liberar o desconto'],
    '07/12': ['A origem, o destino e a operação', 'duas linhas na planilha',
              'comprador, estado de destino, finalidade da remessa', 'confirme com o fiscal a regra vigente'],
    '08/12': ['em até cinco dias do pagamento', 'Separe o valor do sinal', 'A segunda fica para depois',
              'registro do débito no período do pagamento', 'Confirme o enquadramento', 'financeiro e faturamento'],
    '09/12': ['quem identifica o pedido', 'anote o que cabe a cada uma', 'conferir o documento aplicável',
              'se a entrega for remarcada'],
    '10/12': ['separando cadastro e enquadramento tributário'],
    '11/12': ['etapa prevista na regra aplicável', 'pelo estado, pelo produto e pela operação',
              'qual evento encerra o tratamento', 'o fundamento e a orientação', 'RICMS e a orientação atual da Sefaz'],
    '12/12': ['o canal, o frete, o desconto', 'R$ 40 de contribuição', 'a contribuição passa a R$ 25',
              'quais custos mudam por canal', 'quais tributos a contabilidade precisa validar'],
    '13/12': ['quem contrata o transporte e quem paga', 'custo comercial do frete', 'confira o tratamento nos documentos',
              'Veja quanto sobra'],
    '14/12': ['O ICMS permanece em 2027', 'extinção prevista em 2033', 'o cadastro, os documentos e os testes',
              'a rotina que continua', 'o que já funciona e o que exige teste'],
    '15/12': ['Revise a ficha do fornecedor'],
    '16/12': ['condições para apropriação de créditos', 'o documento fiscal, o registro da entrada e os dados do fornecedor',
              'dá direito ao crédito', 'o que a equipe já confirmou', 'deixa perguntas abertas'],
    '17/12': ['Grave o modelo, a versão do emissor e a operação testada', 'um teste com situação comum e outro com exceção',
              'repetir o teste depois da correção'],
    '18/12': ['preço, frete, sinal e data de entrega'],
    '19/12': ['Registre a condição e quando foi concedida'],
    '20/12': ['em qual documento o comprador precisa da informação', 'quem conhece a operação e quem valida a regra',
              'o pedido e a nota de exemplo', 'com data'],
    '21/12': ['por entrega', 'o que saiu, o que foi faturado e o que o comprador pagou',
              'identifique primeiro o registro que mudou', 'diferença, evidência, responsável e dia de retorno',
              'sem refazer a negociação'],
    '22/12': ['custos e despesas variáveis'],
    '23/12': ['cadastro repetido, mudança de destino', 'se as operações eram iguais',
              'as notas, os pedidos, a descrição do produto', 'qual fato ou regra explica a diferença'],
    '24/12': ['tempo para conversar'],
    '25/12': ['descanso e afeto'],
    '26/12': ['um ponto que precisa de resposta', 'quem tem o documento', 'o exemplo ao lado da pendência'],
    '27/12': ['preço efetivo', 'R$ 13 por saca', 'a contribuição cai para R$ 9', 'em reais por saca',
              'o frete, o armazenamento e a comissão'],
    '28/12': ['perguntas diferentes', 'o motivo e um exemplo da operação', 'Evite prometer antes de validar',
              'repita o teste'],
    '29/12': ['o preço atual, o custo, o frete'],
    '30/12': ['o modelo da nota, uma operação para testar', 'registre a data aplicável',
              'a versão do sistema e o resultado registrado'],
    '31/12': ['dividiu situações do dia a dia'],
    '01/01': ['preço, compras ou faturamento'],
    '02/01': ['origem, destino, cliente e finalidade', 'quem contrata o transporte', 'Guarde o fundamento usado',
              'quem confere a primeira emissão'],
    '03/01': ['um pedido comum, a nota da venda e a planilha de preço', 'frete, desconto ou tributação',
              'os mesmos arquivos'],
    '04/01': ['uma venda que acontece toda semana e outra que deu trabalho'],
}
ICMS_UF = {'07/12', '11/12', '13/12', '21/12', '23/12', '02/01', '20/12', '15/12'}
PRICE = {'06/12', '12/12', '13/12', '19/12', '22/12', '27/12', '29/12', '18/12', '21/12'}
TECH_NONE = {'24/12', '25/12', '31/12', '01/01', '26/12', '03/01'}

# ---------------------------------------------------------------- text helpers
SENT = re.compile(r'(?<=[.?!])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9"“])')


def sentences(t):
    return [s.strip() for s in SENT.split(t.strip()) if s.strip()]


def esc(t):
    return html.escape(t, quote=False)


def emph(text, date, cls='b'):
    """Escapa e aplica UMA expressão de destaque por bloco."""
    for ph in EMPH.get(date, []):
        i = text.find(ph)
        if i >= 0:
            return esc(text[:i]) + f'<span class="{cls}">' + esc(ph) + '</span>' + esc(text[i + len(ph):])
    return esc(text)


def hl(text, phrase, cls):
    i = text.find(phrase) if phrase else -1
    if i < 0:
        return esc(text)
    return esc(text[:i]) + f'<span class="{cls}">' + esc(phrase) + '</span>' + esc(text[i + len(phrase):])


def split_title(t):
    """Retorna (titulo, [sentencas do corpo]). Não altera palavras, só a hierarquia visual."""
    s = sentences(t)
    if len(s) >= 2 and len(s[0]) <= 95:
        return s[0], s[1:]
    if len(s) == 1 and len(t) > 105:
        colon = [m.start() for m in re.finditer(r': ', t) if 25 <= m.start() <= 110]
        if colon:
            k = colon[0]
            return t[:k + 1], [t[k + 2:]]
    if len(s) == 1:
        return t, []
    return None, s


def blocks(sents, n=3):
    if not sents:
        return []
    if len(sents) <= n:
        return sents
    out = [[] for _ in range(n)]
    per = len(sents) / n
    for i, s in enumerate(sents):
        out[min(int(i / per), n - 1)].append(s)
    return [' '.join(b) for b in out]


EX_PREFIX = re.compile(r'^(Exemplo ilustrativo|Exemplo|Por exemplo): ?')


# ---------------------------------------------------------------- html pieces
def page(w, h, bg, inner, title, bgimg):
    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{esc(title)}</title>
<link rel="stylesheet" href="../_assets/fonts.css"><link rel="stylesheet" href="../_assets/mayra.css">
</head><body><div class="cv {bg}" style="width:{w}px;height:{h}px">
<img class="bg" data-layer="fundo" src="../_assets/{bgimg}" alt="">
{inner}
</div></body></html>'''


def logo(bg, fmt):
    f = 'Mayra_Souza_horizontal_reversa_transparente.png' if bg == 'pet' else 'Mayra_Souza_horizontal_fundo_marfim.png'
    cy = 1215 if fmt == 'feed' else 1530
    return f'<img class="logo" data-layer="marca" src="../_assets/{f}" style="top:{cy - 45}px" alt="Mayra Souza · Especialista em ICMS">'


def topbar(right, top=110, handle=True):
    left = f'<span class="h">{HANDLE}</span>' if handle else '<span></span>'
    return f'<div class="top" data-layer="topo" style="top:{top}px">{left}<span class="r">{esc(right)}</span></div>'


def topbar_n(counter, top=110):
    return f'<div class="top" data-layer="topo" style="top:{top}px"><span class="h">{HANDLE}</span><span class="n">{counter}</span></div>'


def body_blocks(sents, date, cls='b'):
    # no máximo UMA faixa de destaque por peça; os demais blocos recebem negrito sublinhado
    out = []
    for b in blocks(sents):
        h = emph(b, date, cls)
        if cls == 'band' and 'class="band"' in h:
            cls = 'b'
        out.append(f'<p class="blk" data-layer="texto">{h}</p>')
    return ''.join(out)


def content(inner, fmt, top=None, bottom=None, just='center', extra='', cls=''):
    if fmt == 'feed':
        top = top or 200; bottom = bottom or 1350 - 1130
    else:
        top = top or 340; bottom = bottom or 1920 - 1450
        cls += ' st'
    return (f'<div class="content {cls}" data-layer="conteudo" '
            f'style="top:{top}px;bottom:{bottom}px;justify-content:{just};{extra}">{inner}</div>')


def spaced(t, sm=False):
    return f'<div class="spaced{" sm" if sm else ""}" data-layer="selo">{esc(t)}</div>'


ARROW = '<div class="arrow" data-layer="seta">→|</div>'
ROT = {}


def rot(key, opts):
    ROT[key] = ROT.get(key, -1) + 1
    return opts[ROT[key] % len(opts)]


def first_word_italic(t):
    m = re.match(r'^(\S{1,3} \S+|\S+)(.*)$', t) if len(t.split()[0]) <= 3 else re.match(r'^(\S+)(.*)$', t)
    return f'<em>{esc(m.group(1))}</em>{esc(m.group(2))}'


# ---- feed carousel
def car_cover(d, t, n):
    date = d['date']
    inner = topbar('Especialista em ICMS')
    c = (f'<h1 class="cover" data-layer="titulo">{hl(t, COVER_HL.get(date), "band")}</h1>'
         + spaced(CAT[date]) + ARROW)
    inner += content(c, 'feed', cls='center')
    return 'pet', inner, rot('seda_feed', ['bg_seda_feed_a.png', 'bg_seda_feed_b.png'])


def car_mid(d, t, i, n, bg, layout):
    date = d['date']
    m = EX_PREFIX.match(t)
    is_ex = bool(m) or t.startswith('Imagine')
    if m:
        t = t[m.end():]
        t = t[0].upper() + t[1:]
    title, rest = split_title(t)
    inner = topbar_n(f'{i:02d}/{n:02d}')
    if layout == 'list':  # petróleo, IMG_5111
        c = spaced('Exemplo ilustrativo' if is_ex else CAT[date], sm=True)
        c += (f'<h2 class="mute" data-layer="titulo">{esc(title)}</h2>' if title else '') + body_blocks(rest, date) + ARROW
        inner += content(c, 'feed')
        return 'pet', inner, 'bg_petroleo_feed.png'
    if layout == 'example':  # marfim com faixa
        c = spaced('Exemplo ilustrativo' if is_ex else CAT[date], sm=True)
        c += (f'<h2 data-layer="titulo">{esc(title)}</h2>' if title else '') + body_blocks(rest, date, 'band' if is_ex else 'b') + ARROW
        inner += content(c, 'feed')
        return 'mar', inner, 'bg_marfim_feed_a.png'
    if layout == 'conn':  # marfim, bloco escuro ligado a caixa (IMG_5113)
        if not title:
            title, rest = rest[0], rest[1:]
        c = (spaced('Exemplo ilustrativo', sm=True) if is_ex else '')
        c += f'<div class="dark" data-layer="bloco-escuro"><h2 data-layer="titulo">{esc(title)}</h2></div>'
        if rest:
            c += ('<div class="conn" data-layer="conector"><i></i><b></b><i></i></div>'
                  f'<div class="box" data-layer="caixa">{body_blocks(rest, date)}</div>')
        inner += content(c, 'feed')
        return 'mar', inner, 'bg_marfim_feed_b.png'
    # panel (IMG_5112)
    c = '<div class="panel" data-layer="painel"><div class="plabel">Na prática</div>'
    if title:
        c += f'<h3 data-layer="titulo">{esc(title)}</h3>'
    c += body_blocks(rest, date) + '</div>'
    inner += content(c, 'feed', extra='left:130px;width:820px')
    return 'pet', inner, rot('seda_feed', ['bg_seda_feed_a.png', 'bg_seda_feed_b.png'])


def car_cta(d, t, n):
    inner = topbar_n(f'{n:02d}/{n:02d}')
    c = (f'<h2 class="ed" data-layer="cta">{first_word_italic(t)}</h2><div class="vline" data-layer="filete"></div>'
         f'<div class="handle" data-layer="perfil">{HANDLE}</div>')
    inner += content(c, 'feed', cls='center')
    return 'pet', inner, 'bg_petroleo_feed.png'


def card_unico(d, title, sub):
    date = d['date']
    bg = 'mar' if date in HOLIDAY else 'pet'
    w = ITAL.get(date)
    t = esc(title)
    sub = sub.replace('Mayra Souza', 'Mayra Souza')
    if w:
        t = re.sub(r'\b' + re.escape(w) + r'\b', f'<em>{w}</em>', t, count=1)
    inner = topbar(CAT[date])
    c = (f'<h1 class="ed" data-layer="titulo">{t}</h1><div class="vline" data-layer="filete"></div>'
         f'<p class="sub" data-layer="complemento">{emph(sub, date)}</p>')
    inner += content(c, 'feed', cls='center')
    img = 'bg_marfim_feed_b.png' if bg == 'mar' else rot('seda_feed', ['bg_seda_feed_a.png', 'bg_seda_feed_b.png'])
    return bg, inner, img


# ---- stories / reel
def story_q(d, t):
    date = d['date']
    inner = topbar('Especialista em ICMS', top=250)
    if date in HOLIDAY:
        c = f'<h1 class="ed st" data-layer="pergunta">{first_word_italic(t)}</h1>' + spaced(CAT[date])
    else:
        c = f'<h1 class="cover" data-layer="pergunta">{esc(t)}</h1>' + spaced(CAT[date])
    inner += content(c, 'story', cls='center')
    return 'pet', inner, rot('seda_story', ['bg_seda_story_a.png', 'bg_seda_story_b.png'])


def story_txt(d, t):
    date = d['date']
    title, rest = split_title(t)
    inner = topbar('Especialista em ICMS', top=250)
    c = spaced(CAT[date], sm=True)
    c += (f'<h2 data-layer="titulo">{esc(title)}</h2>' if title else '') + body_blocks(rest, date)
    inner += content(c, 'story')
    return 'mar', inner, rot('mar_story', ['bg_marfim_story_a.png', 'bg_marfim_story_b.png'])


def story_cta(d, t, sticker):
    date = d['date']
    inner = topbar('Especialista em ICMS', top=250)
    if sticker:
        c = f'<h2 class="ed" data-layer="texto">{first_word_italic(t)}</h2><div class="vline" data-layer="filete"></div>'
        ytop = 960 if sticker[0] == 'caixinha' else 1040
        inner += content(c, 'story', just='flex-start', top=380, bottom=1920 - ytop + 30, cls='center')
        inner += f'<div class="sticker-area" data-layer="area-sticker ({sticker[0]})" style="top:{ytop}px"></div>'
    else:
        c = (f'<h2 class="ed" data-layer="cta">{first_word_italic(t)}</h2><div class="vline" data-layer="filete"></div>'
             f'<div class="handle" data-layer="perfil">{HANDLE}</div>')
        inner += content(c, 'story', cls='center')
    return 'pet', inner, 'bg_petroleo_story.png'


def reel_capa(d, t):
    date = d['date']
    inner = topbar('Especialista em ICMS', top=300)
    c = (f'<h1 class="cover" data-layer="titulo">{hl(t, REEL_HL.get(date), "band")}</h1>' + spaced(CAT[date]))
    inner += content(c, 'story', top=400, bottom=1920 - 1440, cls='center')
    return 'pet', inner, rot('seda_story', ['bg_seda_story_a.png', 'bg_seda_story_b.png'])


# ---------------------------------------------------------------- build
os.makedirs(PROJ, exist_ok=True)
assets = os.path.join(PROJ, '_assets')
os.makedirs(assets, exist_ok=True)
for f in os.listdir(os.path.join(SCR, 'fonts')):
    if f.endswith('.woff2') or f == 'fonts.css':
        shutil.copy(os.path.join(SCR, 'fonts', f), assets)
for f in os.listdir(os.path.join(SCR, 'logos')):
    if not f.startswith('_'):
        shutil.copy(os.path.join(SCR, 'logos', f), assets)
shutil.copy(os.path.join(BUILD, 'mayra.css'), assets)
for f in os.listdir(os.path.join(SCR, 'tex')):
    if f.startswith('bg_'):
        shutil.copy(os.path.join(SCR, 'tex', f), assets)

manifest = []
summary = []


def iso(date):
    dd, mm = date.split('/')
    return f"{'2026' if mm == '12' else '2027'}-{mm}-{dd}"


for d in days:
    date = d['date']
    folder = iso(date)
    od = os.path.join(OUT, folder); pd = os.path.join(PROJ, folder)
    os.makedirs(od, exist_ok=True); os.makedirs(pd, exist_ok=True)
    S = d['sections']
    pieces = []  # (name, w, h, bg, inner)

    if 'Texto dos cards' in S:
        cards = numbered(S['Texto dos cards'])
        n = len(cards)
        pieces.append(('FEED_01', 1080, 1350, *car_cover(d, cards[0], n)))
        lay = {2: ('pet', 'list'), 3: ('mar', 'example'), 4: ('mar', 'conn'), 5: ('pet', 'panel')}
        for i in range(2, n):
            bg, layout = lay.get(i, ('pet', 'list'))
            pieces.append((f'FEED_{i:02d}', 1080, 1350, *car_mid(d, cards[i - 1], i, n, bg, layout)))
        pieces.append((f'FEED_{n:02d}', 1080, 1350, *car_cta(d, cards[-1], n)))
    if 'Texto da arte' in S:
        ps = paras(S['Texto da arte'])
        title = ps[0].strip('*'); sub = ps[1]
        pieces.append(('FEED_01', 1080, 1350, *card_unico(d, title, sub)))
    fala = None
    if 'Capa e fala para gravar' in S:
        ps = paras(S['Capa e fala para gravar'])
        capa = ps[0].replace('**Capa:** ', '').strip()
        fala = ps[1:]
        pieces.append(('REEL_CAPA', 1080, 1920, *reel_capa(d, capa)))

    st = numbered(S['Stories · três telas'])
    sticker = None
    clean = []
    for s in st:
        m = re.search(r'\s*\*\*Caixinha:\*\*\s*(.+)$', s)
        if m:
            sticker = ('caixinha', m.group(1).strip()); s = s[:m.start()].strip()
        if '**Sticker de link.**' in s:
            sticker = ('link', d['fontes'][0][1] if d['fontes'] else ''); s = s.replace('**Sticker de link.**', '').strip()
        clean.append(s)
    pieces.append(('STORY_01', 1080, 1920, *story_q(d, clean[0])))
    pieces.append(('STORY_02', 1080, 1920, *story_txt(d, clean[1])))
    pieces.append(('STORY_03', 1080, 1920, *story_cta(d, clean[2], sticker)))

    for name, w, h, bg, inner, bgimg in pieces:
        inner += logo(bg, 'feed' if h == 1350 else 'story')
        hp = os.path.join(pd, name + '.html')
        open(hp, 'w', encoding='utf-8').write(page(w, h, bg, inner, f'{date} {name}', bgimg))
        manifest.append({'html': hp, 'png': os.path.join(od, name + '.png'), 'w': w, 'h': h})

    # ---------------- LEGENDA.txt
    L = []
    L.append(f'MAYRA SOUZA · @mayrafc.souza · {date}/{"2026" if date.endswith("/12") else "2027"} · {d["kind"]}')
    L.append('Tema: ' + CAT[date])
    L.append('')
    feedkey = next((k for k in S if k.startswith('LEGENDA.txt · legenda')), None)
    if feedkey:
        lab = 'LEGENDA DO REEL' if 'Reel' in feedkey else 'LEGENDA DO FEED'
        L += ['=' * 60, lab, '=' * 60, '', S[feedkey].strip(), '']
    if 'LEGENDA.txt · abertura dos Stories' in S:
        L += ['=' * 60, 'ABERTURA DOS STORIES', '=' * 60, '', S['LEGENDA.txt · abertura dos Stories'].strip(), '']
    L += ['=' * 60, 'STORIES · TEXTO NA TELA E CHAMADA DE APOIO', '=' * 60, '']
    apoio = numbered(S['LEGENDA.txt · chamadas de apoio dos Stories'])
    for i in range(3):
        L.append(f'STORY_{i + 1:02d}.png')
        L.append(f'  Tela: {clean[i]}')
        L.append(f'  Chamada de apoio: {apoio[i]}')
        if i == 2 and sticker:
            if sticker[0] == 'caixinha':
                L.append(f'  Sticker: Caixinha de perguntas · "{sticker[1]}" (área livre reservada na metade inferior da tela)')
            else:
                L.append(f'  Sticker: Link · {sticker[1]} (área livre reservada na metade inferior da tela)')
        L.append('')
    L += ['=' * 60, 'BLOCO DE APOIO', '=' * 60, '']
    L.append('Peças desta pasta: ' + ', '.join(p[0] + '.png' for p in pieces) + (', ROTEIRO_REEL.txt' if fala else ''))
    if sticker:
        L.append('Sticker: ' + ('Caixinha de perguntas em STORY_03 · "' + sticker[1] + '"' if sticker[0] == 'caixinha'
                                 else 'Link em STORY_03 · ' + sticker[1]))
    if d['fontes']:
        L.append('')
        L.append('Fontes para conferência:')
        for lab, url in d['fontes']:
            L.append(f'- {lab}: {url}')
    notes = []
    if date not in TECH_NONE:
        notes.append('Pauta técnica: a Mayra valida vigência, abrangência e exceções antes de publicar.')
    if date in ICMS_UF:
        notes.append('ICMS estadual: validar a UF e o regulamento vigente da operação.')
    if date in PRICE:
        notes.append('Precificação: os valores são exemplos ilustrativos e didáticos de margem de contribuição em reais.')
    if notes:
        L.append('')
        L.append('Validação antes de publicar:')
        L += ['- ' + x for x in notes]
    open(os.path.join(od, 'LEGENDA.txt'), 'w', encoding='utf-8').write('\n'.join(L).rstrip() + '\n')

    if fala:
        R = [f'MAYRA SOUZA · ROTEIRO DO REEL · {date}', '', 'CAPA (REEL_CAPA.png)', capa, '', 'FALA PARA GRAVAR', '']
        for i, p in enumerate(fala, 1):
            R += [f'[{i}] {p}', '']
        R += ['Legenda do Reel: ver LEGENDA.txt nesta pasta.']
        open(os.path.join(od, 'ROTEIRO_REEL.txt'), 'w', encoding='utf-8').write('\n'.join(R).rstrip() + '\n')
    summary.append((folder, d['kind'], [p[0] for p in pieces]))

json.dump(manifest, open(os.path.join(BUILD, 'manifest.json'), 'w'), indent=0)
print(len(manifest), 'peças')
from collections import Counter
print(Counter(k for _, k, _ in summary))
