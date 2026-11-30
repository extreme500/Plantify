"""Análise das respostas do questionário do Plantify (Sprint 3). Gera results.json."""
import csv, json, sys, statistics as st
from scipy import stats

CSV = sys.argv[1]
OUT = sys.argv[2]
rows = list(csv.reader(open(CSV, encoding='utf-8')))[1:]
N = len(rows)

FEATURES = [
    ('mapa', 'Ver as árvores no mapa e usar o botão "Localizar"', 'Mapa e "Localizar"'),
    ('filtro', 'Filtrar o mapa (Minhas, Verificadas, Pendentes, Invasoras…)', 'Filtrar o mapa'),
    ('ficha', 'Abrir a prévia ou a ficha de uma árvore', 'Prévia / ficha'),
    ('ver_instants', 'Ver os instants (fotos) de uma árvore', 'Ver instants'),
    ('postar_instant', 'Postar um instant', 'Postar instant'),
    ('ler_coment', 'Ler os comentários', 'Ler comentários'),
    ('escrever_coment', 'Escrever, editar ou excluir um comentário', 'Escrever comentário'),
    ('cad_rapido', 'Cadastro rápido de árvore (só a foto)', 'Cadastro rápido'),
    ('cad_detalhado', 'Cadastro detalhado de árvore (nome, espécie, fontes)', 'Cadastro detalhado'),
    ('identificar', 'Identificar ou completar uma árvore de outra pessoa ("Ajude a identificar")', 'Ajude a identificar'),
    ('sugerir', 'Sugerir uma alteração em uma árvore verificada', 'Sugerir alteração'),
    ('minhas', 'Acompanhar minhas contribuições ("Minhas contribuições" / notificações)', 'Minhas contribuições'),
    ('denunciar', 'Denunciar um comentário, instant ou árvore', 'Denunciar'),
    ('curadoria', 'Curadoria de especialista (verificar espécie, aprovar ou rejeitar sugestões)', 'Curadoria'),
    ('config', 'Configurações (modo escuro, simular sem conexão)', 'Configurações'),
]
TIME = {'Menos de 3 minutos': 1, 'De 3 a 5 minutos': 2, 'De 5 a 10 minutos': 3, 'De 10 a 15 minutos': 4, 'Mais de 15 minutos': 5}
VALE = {'Raramente ou nunca': 1, 'Algumas vezes por mês': 2, 'Algumas vezes por semana': 3, 'Todos os dias úteis': 4}

# UEQ: itens (ordem oficial 1..26) cujo polo positivo está à esquerda -> invertidos
UEQ_INV = {3, 4, 5, 9, 10, 12, 17, 18, 19, 21, 23, 24, 25}
UEQ_SCALES = {
    'Atratividade': [1, 12, 14, 16, 24, 25],
    'Perspicuidade': [2, 4, 13, 21],
    'Eficiência': [9, 20, 22, 23],
    'Confiabilidade': [8, 11, 17, 19],
    'Estimulação': [5, 6, 7, 18],
    'Inovação': [3, 10, 15, 26],
}
# Benchmark do UEQ (Schrepp, Hinderks & Thomaschewski, 2017): limites inferiores de Excelente, Bom, Acima da média, Abaixo da média
BENCH = {
    'Atratividade': [1.75, 1.52, 1.17, 0.70],
    'Perspicuidade': [1.87, 1.56, 1.08, 0.64],
    'Eficiência': [1.78, 1.47, 0.98, 0.54],
    'Confiabilidade': [1.65, 1.48, 1.14, 0.78],
    'Estimulação': [1.55, 1.31, 0.99, 0.50],
    'Inovação': [1.40, 1.05, 0.71, 0.30],
}
BENCH_LABELS = ['Excelente', 'Bom', 'Acima da média', 'Abaixo da média', 'Ruim']


def bench_class(scale, v):
    for lim, lab in zip(BENCH[scale], BENCH_LABELS):
        if v >= lim:
            return lab
    return 'Ruim'


def sus_class(v):  # adjetivos de Bangor, Kortum & Miller (2009)
    if v >= 85.5: return 'Excelente'
    if v >= 72.75: return 'Bom'
    if v >= 52.01: return 'OK'
    if v >= 39.17: return 'Ruim'
    return 'Péssimo'


P = []
for i, r in enumerate(rows):
    feats = [x.strip() for x in r[13].split(';') if x.strip()]
    used = {k: (full in feats) for k, full, _ in FEATURES}
    ueq_raw = [int(x) for x in r[17:43]]
    ueq = [(4 - v) if (j + 1) in UEQ_INV else (v - 4) for j, v in enumerate(ueq_raw)]
    sus_raw = [int(x) for x in r[43:53]]
    sus = sum((v - 1) if j % 2 == 0 else (5 - v) for j, v in enumerate(sus_raw)) * 2.5
    scales = {s: st.mean(ueq[k - 1] for k in items) for s, items in UEQ_SCALES.items()}
    # checagem de consistência do UEQ: escala "inconsistente" se a diferença entre itens for > 3
    incons = sum(1 for items in UEQ_SCALES.values() if max(ueq[k - 1] for k in items) - min(ueq[k - 1] for k in items) > 3)
    P.append({
        'id': f'P{i + 1:02d}', 'idade': int(r[2]), 'curso': r[3].strip(), 'semestre': r[4].strip(),
        'vale': r[5], 'vale_n': VALE[r[5]], 'mapas': int(r[6]), 'crowd': int(r[7]), 'botanica': int(r[8]),
        'sistema': r[9], 'tempo': r[10], 'tempo_n': TIME[r[10]], 'uso': r[11], 'tutorial': r[12],
        'features': used, 'n_feat': sum(used.values()), 'conseguiu': r[14], 'nao_conseguiu': r[15].strip(),
        'atencao': r[16], 'comentario': r[53].strip(),
        'ueq_raw': ueq_raw, 'ueq': ueq, 'ueq_scales': scales, 'ueq_media': st.mean(ueq), 'ueq_incons': incons,
        'sus_raw': sus_raw, 'sus': sus,
    })


def spear(x, y):
    rho, p = stats.spearmanr(x, y)
    return round(float(rho), 3), round(float(p), 4)


def mwu(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    return round(float(stats.mannwhitneyu(a, b, alternative='two-sided').pvalue), 4)


def grp(vals):
    return {'n': len(vals), 'media': round(st.mean(vals), 2) if vals else None, 'mediana': st.median(vals) if vals else None}


col = lambda k: [p[k] for p in P]
age, crowd, tempo, nfeat, sus = col('idade'), col('crowd'), col('tempo_n'), col('n_feat'), col('sus')
persp = [p['ueq_scales']['Perspicuidade'] for p in P]
novel = [p['ueq_scales']['Inovação'] for p in P]
learn = [p['ueq'][3] for p in P]       # item 4: fácil × difícil de aprender (já recodificado: + = fácil)
orig = [p['ueq'][9] for p in P]        # item 10: original × convencional (+ = original)
sus3 = [p['sus_raw'][2] for p in P]    # "achei intuitiva e fácil de usar"
YOUNG = 21  # mediana de idade

H = {}
young = [p for p in P if p['idade'] <= YOUNG]; old = [p for p in P if p['idade'] > YOUNG]
active = [p for p in P if p['crowd'] >= 3]; passive = [p for p in P if p['crowd'] <= 2]

H['H1'] = {
    'grupos': {'ativos (3–5)': {k: grp([p[k] if k != 'persp' else p['ueq_scales']['Perspicuidade'] for p in active]) for k in ['sus', 'persp']},
               'pouco ativos (1–2)': {k: grp([p[k] if k != 'persp' else p['ueq_scales']['Perspicuidade'] for p in passive]) for k in ['sus', 'persp']}},
    'n_ativos': len(active), 'n_passivos': len(passive),
    'rho_sus': spear(crowd, sus), 'rho_persp': spear(crowd, persp), 'rho_sus3': spear(crowd, sus3),
    'mwu_sus': mwu([p['sus'] for p in active], [p['sus'] for p in passive]),
    'mwu_persp': mwu([p['ueq_scales']['Perspicuidade'] for p in active], [p['ueq_scales']['Perspicuidade'] for p in passive]),
}
H['H2'] = {
    'jovens': {'n': len(young), 'n_feat': grp([p['n_feat'] for p in young]), 'sus': grp([p['sus'] for p in young]), 'persp': grp([p['ueq_scales']['Perspicuidade'] for p in young])},
    'velhos': {'n': len(old), 'n_feat': grp([p['n_feat'] for p in old]), 'sus': grp([p['sus'] for p in old]), 'persp': grp([p['ueq_scales']['Perspicuidade'] for p in old])},
    'rho_feat': spear(age, nfeat), 'rho_sus': spear(age, sus), 'rho_persp': spear(age, persp),
    'mwu_feat': mwu([p['n_feat'] for p in young], [p['n_feat'] for p in old]),
}
com = [p for p in P if p['features']['ler_coment'] or p['features']['escrever_coment']]
nocom = [p for p in P if not (p['features']['ler_coment'] or p['features']['escrever_coment'])]
wr = [p for p in P if p['features']['escrever_coment']]
H['H3'] = {
    'usaram': {'n': len(com), 'idade': grp([p['idade'] for p in com]), 'jovens': sum(p['idade'] <= YOUNG for p in com)},
    'nao_usaram': {'n': len(nocom), 'idade': grp([p['idade'] for p in nocom]), 'jovens': sum(p['idade'] <= YOUNG for p in nocom)},
    'escreveram': [{'id': p['id'], 'idade': p['idade']} for p in wr],
    'mwu_idade': mwu([p['idade'] for p in com], [p['idade'] for p in nocom]),
    'pct_jovens_geral': round(len(young) / N * 100, 1),
}
H['H4'] = {'rho_learn': spear(tempo, learn), 'rho_persp': spear(tempo, persp),
           'por_tempo': {t: {'n': sum(p['tempo_n'] == v for p in P), 'persp': grp([p['ueq_scales']['Perspicuidade'] for p in P if p['tempo_n'] == v])} for t, v in TIME.items()}}
H['H5'] = {'rho_novel': spear(age, novel), 'rho_orig': spear(age, orig),
           'jovens_novel': grp([p['ueq_scales']['Inovação'] for p in young]), 'velhos_novel': grp([p['ueq_scales']['Inovação'] for p in old]),
           'mwu_novel': mwu([p['ueq_scales']['Inovação'] for p in young], [p['ueq_scales']['Inovação'] for p in old])}
spec = [p for p in P if p['features']['identificar'] or p['features']['sugerir'] or p['features']['curadoria']]
H['H6'] = {'usaram': [{'id': p['id'], 'botanica': p['botanica'], 'uso': p['uso']} for p in spec],
           'botanica_dist': {b: sum(p['botanica'] == b for p in P) for b in range(1, 6)},
           'curadoria': sum(p['features']['curadoria'] for p in P), 'contas_especialista': sum('especialista' in p['uso'] for p in P)}
tudo = [p for p in P if p['conseguiu'] == 'Sim, tudo']; parte = [p for p in P if p['conseguiu'] != 'Sim, tudo']
H['H7'] = {'tudo': {'n': len(tudo), 'ueq': grp([p['ueq_media'] for p in tudo])},
           'parte': {'n': len(parte), 'ueq': grp([p['ueq_media'] for p in parte]), 'ids': [p['id'] for p in parte],
                     'detalhe': [{'id': p['id'], 'ueq': round(p['ueq_media'], 2), 'texto': p['nao_conseguiu']} for p in parte]}}
cad = [p for p in P if p['features']['cad_rapido'] or p['features']['cad_detalhado']]
H['H8'] = {'cadastraram': [{'id': p['id'], 'vale': p['vale'], 'uso': p['uso']} for p in cad],
           'vale_dist': {k: sum(p['vale'] == k for p in P) for k in VALE},
           'frequentes_pct_cad': None}
H['H9'] = {'rho': spear(tempo, nfeat), 'por_tempo': {t: grp([p['n_feat'] for p in P if p['tempo_n'] == v]) for t, v in TIME.items()}}
H['H10'] = {'rho': spear(age, tempo), 'jovens_tempo': grp([p['tempo_n'] for p in young]), 'velhos_tempo': grp([p['tempo_n'] for p in old]),
            'mwu': mwu([p['tempo_n'] for p in young], [p['tempo_n'] for p in old]),
            'jovens_10min': sum(p['tempo_n'] >= 3 for p in young), 'velhos_10min': sum(p['tempo_n'] >= 3 for p in old)}

# ---- resumo geral
from collections import Counter
summary = {
    'n': N,
    'idade': {'media': round(st.mean(age), 1), 'mediana': st.median(age), 'min': min(age), 'max': max(age),
              'faixas': {'18–21': sum(a <= 21 for a in age), '22–30': sum(22 <= a <= 30 for a in age), '31–50': sum(31 <= a <= 50 for a in age), '51+': sum(a > 50 for a in age)}},
    'cursos': Counter(p['curso'] for p in P),
    'vale': Counter(p['vale'] for p in P), 'sistema': Counter(p['sistema'] for p in P), 'tempo': Counter(p['tempo'] for p in P),
    'uso': Counter(p['uso'] for p in P), 'tutorial': Counter(p['tutorial'] for p in P), 'conseguiu': Counter(p['conseguiu'] for p in P),
    'atencao': Counter(p['atencao'] for p in P),
    'mapas': grp(col('mapas')), 'crowd': grp(crowd), 'botanica': grp(col('botanica')),
    'crowd_dist': {b: crowd.count(b) for b in range(1, 6)}, 'mapas_dist': {b: col('mapas').count(b) for b in range(1, 6)},
    'bot_dist': {b: col('botanica').count(b) for b in range(1, 6)},
    'features': [{'k': k, 'label': lab, 'n': sum(p['features'][k] for p in P)} for k, _, lab in FEATURES],
    'n_feat': grp(nfeat),
    'sus': {'media': round(st.mean(sus), 1), 'dp': round(st.stdev(sus), 1), 'mediana': st.median(sus), 'min': min(sus), 'max': max(sus),
            'classe': sus_class(st.mean(sus)), 'acima68': sum(s >= 68 for s in sus),
            'itens': [round(st.mean(p['sus_raw'][j] for p in P), 2) for j in range(10)]},
    'ueq': {s: {'media': round(st.mean(p['ueq_scales'][s] for p in P), 2), 'dp': round(st.stdev(p['ueq_scales'][s] for p in P), 2),
                'classe': bench_class(s, st.mean(p['ueq_scales'][s] for p in P))} for s in UEQ_SCALES},
    'ueq_itens': [round(st.mean(p['ueq'][j] for p in P), 2) for j in range(26)],
    'ueq_incons_flag': [p['id'] for p in P if p['ueq_incons'] >= 3],
    'tutorial_visitante_leu': [p['id'] for p in P if 'visitante' in p['uso'] and p['tutorial'].startswith('Li')],
}
cons = [p for p in P if p['ueq_incons'] < 3]
summary['ueq_consistentes'] = {s: round(st.mean(p['ueq_scales'][s] for p in cons), 2) for s in UEQ_SCALES}
summary['ueq_consistentes_n'] = len(cons)
summary['ueq_pq'] = round(st.mean(st.mean([p['ueq_scales'][s] for s in ['Perspicuidade', 'Eficiência', 'Confiabilidade']]) for p in P), 2)
summary['ueq_hq'] = round(st.mean(st.mean([p['ueq_scales'][s] for s in ['Estimulação', 'Inovação']]) for p in P), 2)

json.dump({'summary': summary, 'H': H, 'P': P, 'features': FEATURES, 'UEQ_SCALES': UEQ_SCALES, 'UEQ_INV': sorted(UEQ_INV), 'BENCH': BENCH},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({'summary': summary, 'H': H}, ensure_ascii=False, indent=1, default=str))
print('per participant:')
for p in P:
    print(p['id'], p['idade'], 'crowd', p['crowd'], 't', p['tempo_n'], 'feat', p['n_feat'], 'SUS', p['sus'], 'UEQ', round(p['ueq_media'], 2), 'incons', p['ueq_incons'], p['uso'][:12], p['tutorial'][:18])
