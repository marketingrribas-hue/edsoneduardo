# Recorta as pranchas exportadas do Figma em PNGs por data e gera LEGENDA.txt / ROTEIRO_REEL.txt.
# Uso: python3 empacotar.py <roteiro.md> <pasta_pranchas> <pasta_saida>
import re, sys, os, datetime
from PIL import Image
md, boards, outroot = sys.argv[1:4]
txt = open(md, encoding='utf-8').read()
secs = re.split(r'\n## (\d\d/\d\d) · ([^\n]+)\n', txt)
days = []
for i in range(1, len(secs), 3):
    dm, tipo, body = secs[i], secs[i+1].strip(), secs[i+2]
    d, m = dm.split('/'); y = '2026' if m == '12' else '2027'
    days.append((f'{y}-{m}-{d}', tipo, body))
assert len(days) == 32, len(days)

def sub(body, title):
    m = re.search(r'### ' + re.escape(title) + r'[^\n]*\n(.*?)(?=\n### |\n\*\*Fonte|\n---|\Z)', body, re.S)
    return m.group(1).strip() if m else None
def clean(s):
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1 (\2)', s)
    return s.replace('**', '').strip()
def items(s):
    return [re.sub(r'^\d+\.\s*', '', l).strip() for l in s.splitlines() if re.match(r'^\d+\.', l)]

STICK = {
 '2026-12-05': 'STORY_03: caixinha de perguntas no espaço livre abaixo do texto: "Você sabe qual relatório alimenta a sua guia?"',
 '2026-12-08': 'STORY_03: sticker de link no espaço livre: https://portal.stf.jus.br/processos/detalhe.asp?incidente=4630911 (rótulo sugerido: STF · Tema 843)',
 '2026-12-09': 'STORY_03: caixinha de perguntas no espaço livre: "Qual arquivo costuma dar mais trabalho para encontrar?"',
 '2026-12-12': 'STORY_03: sticker de link no espaço livre: https://portal.tcu.gov.br/imprensa/noticias/presidente-do-tcu-entrega-ao-senado-acordao-sobre-aliquota-de-referencia-da-cbs (rótulo sugerido: TCU · CBS 11,3%)',
 '2026-12-13': 'STORY_03: caixinha de perguntas no espaço livre: "Seu time acompanha margem por produto?"',
 '2026-12-17': 'STORY_03: caixinha de perguntas no espaço livre: "Que notícia você gostaria que eu explicasse?"',
 '2026-12-18': 'STORY_03: sticker de link no espaço livre: https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/reforma-tributaria-do-consumo/orientacoes-da-reforma-tributaria/cronograma (rótulo sugerido: Receita · cronograma)',
 '2026-12-20': 'STORY_03: caixinha de perguntas no espaço livre: "Qual mudança ficou para conversar em janeiro?"',
 '2026-12-24': 'STORY_03: sticker de pergunta no espaço livre (resposta com uma palavra).',
 '2026-12-25': 'STORY_03: sticker de pergunta no espaço livre (resposta com uma palavra).',
 '2026-12-26': 'STORY_03: caixinha de perguntas no espaço livre: "O que você quer resolver primeiro em janeiro?"',
 '2026-12-30': 'STORY_03: caixinha de perguntas no espaço livre: "Qual das três é sua prioridade?"',
 '2026-12-31': 'STORY_03: sticker de pergunta no espaço livre (resposta com uma palavra).',
 '2027-01-01': 'STORY_03: caixinha de perguntas no espaço livre: "Qual desejo você tem para este ano?"',
 '2027-01-03': 'STORY_03: caixinha de perguntas no espaço livre: "Qual documento você separaria agora?"',
}
report = []
for key, tipo, body in days:
    dd = datetime.date.fromisoformat(key); dstr = dd.strftime('%d/%m/%Y')
    out = os.path.join(outroot, key); os.makedirs(out, exist_ok=True)
    pieces = []
    bp = os.path.join(boards, key + '.png')
    if os.path.exists(bp):
        im = Image.open(bp).convert('RGB')
        if 'Carrossel' in tipo:
            for i in range(7): pieces.append((f'FEED_{i+1:02d}.png', (i*1180, 0, i*1180+1080, 1350)))
            sy, sx = 1450, 0
        elif 'Card' in tipo:
            pieces.append(('FEED_01.png', (0, 0, 1080, 1350))); sy, sx = 1450, 0
        elif 'Reel' in tipo:
            pieces.append(('REEL_CAPA.png', (0, 0, 1080, 1920))); sy, sx = 0, 1180
        else:
            sy, sx = 0, 0
        for i in range(3): pieces.append((f'STORY_{i+1:02d}.png', (sx+i*1180, sy, sx+i*1180+1080, sy+1920)))
        for name, box in pieces:
            c = im.crop(box); c.save(os.path.join(out, name), optimize=True)
    # LEGENDA.txt
    L = [f'CLÍCIA NASCIMENTO · @cliciatributarista', f'{dstr} · {tipo}', '']
    leg = sub(body, 'Legenda pronta')
    if leg: L += ['LEGENDA PRONTA (' + ('REEL' if 'Reel' in tipo else 'FEED') + ')', clean(leg), '']
    ab = sub(body, 'Abertura pronta')
    if ab: L += ['ABERTURA DA SEQUÊNCIA DE STORIES', clean(ab), '']
    ch = items(sub(body, 'Chamadas para o LEGENDA.txt') or '')
    assert len(ch) == 3, key
    L += ['CHAMADAS DOS STORIES (texto curto opcional por tela)'] + [f'STORY_{i+1:02d}: {c}' for i, c in enumerate(ch)] + ['']
    if key in STICK: L += ['RECURSO NATIVO DO INSTAGRAM (aplicar na publicação)', STICK[key], '']
    fm = re.search(r'\*\*Fonte e validação editorial:\*\*\s*(.+)', body)
    if fm: L += ['FONTE OFICIAL E VALIDAÇÃO (não publicar sem a conferência da Clícia)', clean(fm.group(1)), '']
    open(os.path.join(out, 'LEGENDA.txt'), 'w', encoding='utf-8').write('\n'.join(L).rstrip() + '\n')
    if 'Reel' in tipo:
        cf = sub(body, 'Capa e fala')
        capa = re.search(r'\*\*Capa:\*\*\s*(.+)', cf).group(1).strip()
        fala = re.search(r'\*\*Fala:\*\*\s*(.*?)(?=\n\*\*Orientação)', cf, re.S).group(1).strip()
        ori = re.search(r'\*\*Orientação de gravação:\*\*\s*(.+)', cf, re.S).group(1).strip()
        R = ['CLÍCIA NASCIMENTO · ROTEIRO DO REEL', dstr, '', 'CAPA (REEL_CAPA.png)', capa, '', 'FALA', clean(fala), '',
             'ORIENTAÇÃO DE GRAVAÇÃO', clean(ori), '', 'LEGENDA DO REEL', clean(leg), '',
             'Gravação a cargo da Clícia. Capa tipográfica: não há foto autorizada da Clícia no material recebido.']
        open(os.path.join(out, 'ROTEIRO_REEL.txt'), 'w', encoding='utf-8').write('\n'.join(R) + '\n')
    report.append((key, tipo, [p[0] for p in pieces], os.path.exists(bp)))
for r in report: print(r[0], r[1], len(r[2]), 'OK' if r[3] else 'SEM PRANCHA')
