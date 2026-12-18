"""Build PerezBase's data from José Miguel Pérez García's own games.

Input:  data/games.pgn  (his games, as exported from his ChessBase Players profile)
        tools/openings/*.tsv  (Lichess's CC0 list of opening names, github.com/lichess-org/chess-openings)
Output: data/tree.json  = {"w": tree of his games as White, "b": tree of his games as Black}
        data/games.json = his games, for replaying and guessing his moves

Each tree holds every position of his games up to MAX_PLY, with how often each move was played
from there and the results. In the "w" tree his own moves are the White moves; in "b" the Black ones.
Usage: py -3 -I tools/build_perez.py
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chess import Pos, uci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ME = 'Perez Garcia, Jose Miguel'
MAX_PLY = 30   # 15 moves each


def key(p):
    return ' '.join(p.fen().split()[:4])


def read_pgn(path):
    text = open(path, encoding='utf-8', errors='replace').read().replace('\r', '')
    games, tags, body = [], {}, []
    for line in text.split('\n') + ['[Event "end"]']:
        if line.startswith('['):
            if body:
                games.append((tags, ' '.join(body))); tags, body = {}, []
            m = re.match(r'\[(\w+) "(.*)"\]', line)
            if m: tags[m.group(1)] = m.group(2)
        elif line.strip():
            body.append(line.strip())
    return games


def san_list(body):
    body = re.sub(r'\{[^}]*\}', ' ', body)
    while '(' in body:                      # drop variations, innermost first
        body = re.sub(r'\([^()]*\)', ' ', body)
    body = re.sub(r'\$\d+', ' ', body)
    out = []
    for t in body.split():
        t = re.sub(r'^\d+\.(\.\.)?', '', t)
        if not t or t in ('1-0', '0-1', '1/2-1/2', '*') or re.fullmatch(r'\d+\.+', t):
            continue
        t = t.rstrip('!?').replace('0-0-0', 'O-O-O').replace('0-0', 'O-O')
        t = re.sub(r'([a-h][18])([QRBN])', r'\1=\2', t)   # c8Q -> c8=Q
        out.append(t)
    return out


def parse(p, s):
    """SAN to a move; tolerates extra disambiguation (e.g. Nfd2 when only one knight can go there)."""
    try:
        return p.parse_san(s)
    except Exception:
        clean = s.rstrip('+#')
        for m in p.legal():
            ms = p.san(m).rstrip('+#')
            if ms == clean: return m
        if clean[:1] in 'NBRQK' and len(clean) >= 4:
            want = clean[-2:].replace('x', ''); hint = clean[1:-2].replace('x', '')
            hits = [m for m in p.legal() if p.san(m)[0] == clean[0] and uci(m)[2:4] == clean[-2:]
                    and all(h in uci(m)[:2] for h in hint)]
            if len(hits) == 1: return hits[0]
        raise

def opening_names():
    names = {}
    d = os.path.join(ROOT, 'tools', 'openings')
    for f in sorted(os.listdir(d)):
        for row in open(os.path.join(d, f), encoding='utf-8').read().split('\n')[1:]:
            parts = row.split('\t')
            if len(parts) < 3: continue
            eco, name, pgn = parts[:3]
            p = Pos()
            try:
                for s in san_list(pgn): p = p.push(parse(p, s))
            except Exception:
                continue
            k = key(p)
            if k not in names or len(pgn) > len(names[k][2]):   # the most specific name for a position
                names[k] = (eco, name, pgn)
    return names


def short(name):  # "Perez Garcia, Jose Miguel" -> "Perez Garcia, J."
    if not name: return '?'
    if ',' in name:
        last, first = name.split(',', 1); first = first.strip()
        return f'{last.strip()}, {first[0]}.' if first else last.strip()
    return name


def main():
    names = opening_names()
    raw = read_pgn(os.path.join(ROOT, 'data', 'games.pgn'))
    trees = {'w': {}, 'b': {}}
    games, skipped = [], 0
    for i, (tags, body) in enumerate(raw):
        me = 'w' if tags.get('White') == ME else 'b' if tags.get('Black') == ME else None
        if not me: skipped += 1; continue
        res = tags.get('Result', '*')
        win = 'w' if res == '1-0' else 'b' if res == '0-1' else 'd' if res == '1/2-1/2' else None
        p, moves, path_keys, name = Pos(), [], [], None
        try:
            for s in san_list(body):
                m = parse(p, s); moves.append((p, m)); p = p.push(m)
        except Exception as e:
            print('skip game', i, tags.get('White'), '-', tags.get('Black'), e); skipped += 1; continue
        gid = f'pb{i}'
        ucis = [uci(m) for _, m in moves]
        # name: the deepest named position the game reaches
        q = Pos()
        for u in ucis[:40]:
            q = q.push(q.parse_uci(u))
            if key(q) in names: name = names[key(q)][1]
        T = trees[me]
        ref = {'id': gid, 'w': short(tags.get('White')), 'b': short(tags.get('Black')), 'we': tags.get('WhiteElo') or None,
               'be': tags.get('BlackElo') or None, 'y': (tags.get('Date') or '')[:4], 'r': {'w': 'white', 'b': 'black', 'd': 'draw'}.get(win, '')}
        for ply, (pre, m) in enumerate(moves[:MAX_PLY]):
            k = key(pre)
            node = T.get(k)
            if not node:
                nm = names.get(k)
                node = T[k] = {'fen': pre.fen(), 'ply': ply, 'n': 0, 'w': 0, 'd': 0, 'b': 0,
                               'eco': nm[0] if nm else None, 'name': nm[1] if nm else None, 'moves': [], 'games': []}
            node['n'] += 1
            if win: node[win] += 1
            if len(node['games']) < 12: node['games'].append(ref)
            u = uci(m); post = pre.push(m)
            mv = next((x for x in node['moves'] if x['u'] == u), None)
            if not mv:
                mv = {'u': u, 's': pre.san(m), 'n': 0, 'w': 0, 'd': 0, 'b': 0, 'to': key(post)}; node['moves'].append(mv)
            mv['n'] += 1
            if win: mv[win] += 1
        # the position after his last stored move, so the line's end is a real node
        if len(moves) >= MAX_PLY:
            last = moves[MAX_PLY - 1][0].push(moves[MAX_PLY - 1][1])
        else:
            last = p
        k = key(last)
        if k not in T:
            nm = names.get(k)
            T[k] = {'fen': last.fen(), 'ply': min(len(moves), MAX_PLY), 'n': 0, 'w': 0, 'd': 0, 'b': 0,
                    'eco': nm[0] if nm else None, 'name': nm[1] if nm else None, 'moves': [], 'games': []}
        games.append({'id': gid, 'me': me, 'w': short(tags.get('White')), 'b': short(tags.get('Black')),
                      'we': tags.get('WhiteElo') or None, 'be': tags.get('BlackElo') or None,
                      'date': tags.get('Date'), 'event': tags.get('Event'), 'r': res, 'eco': tags.get('ECO'),
                      'name': name or 'Other', 'm': ' '.join(ucis), 'ev': None})
    # fill unnamed positions with the nearest named position before them
    for T in trees.values():
        for _ in range(MAX_PLY + 1):
            changed = False
            for n in T.values():
                if not n['name']: continue
                for mv in n['moves']:
                    c = T.get(mv['to'])
                    if c is not None and not c['name']:
                        c['name'], c['eco'] = n['name'], n['eco']; changed = True
            if not changed: break
        for n in T.values():
            n['moves'].sort(key=lambda m: -m['n'])
            if n['ply'] == 0: n['name'] = 'Start'
    games.sort(key=lambda g: g['date'] or '', reverse=True)
    json.dump(trees, open(os.path.join(ROOT, 'data', 'tree.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(games, open(os.path.join(ROOT, 'data', 'games.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('games', len(games), 'skipped', skipped, '| positions as White', len(trees['w']), 'as Black', len(trees['b']))
    for side in 'wb':
        T = trees[side]; root = T[key(Pos())]
        print(side, 'first moves:', [(m['s'], m['n']) for m in root['moves']])


if __name__ == '__main__':
    main()
