"""Learn José Miguel Pérez García's playing style from his games, for the Perez AI.

For every move he made after the opening (from his 8th move on), compare what he chose with
everything he could legally have played there: how often he captures, gives check, castles,
moves each kind of piece, retreats. A feature he picks more often than the legal moves offer it
gets a positive weight, less often a negative one (log of the ratio, clipped to +-1.5).
The Perez AI adds these weights to Stockfish's scores when it chooses among good moves.

Also collects plain facts for the app: when he castles, which side, his first moves.

Run:  py -3 -I tools/style_perez.py      (reads data/games.json, writes data/style.json)
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chess import Pos, uci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATS = ['capture', 'check', 'castle', 'P', 'N', 'B', 'R', 'Q', 'K', 'retreat', 'advance']


def feats(p, m):
    f, t, pr = m
    c = p.b[f].upper(); w = p.turn == 'w'
    out = set()
    if c == 'K' and abs(t - f) == 2:
        out.add('castle')
    else:
        out.add(c)
    if p.b[t] is not None or (c == 'P' and t == p.ep):
        out.add('capture')
    if p.push(m).in_check():
        out.add('check')
    dr = (t // 8 - f // 8) * (1 if w else -1)
    if c != 'P' and c != 'K':
        if dr < 0: out.add('retreat')
        if dr > 0: out.add('advance')
    return out


def main():
    games = json.load(open(os.path.join(ROOT, 'data', 'games.json'), encoding='utf-8'))
    his = {f: 0 for f in FEATS}; base = {f: 0.0 for f in FEATS}; n = 0
    castle_moves = []; sides = {'O-O': 0, 'O-O-O': 0, 'none': 0}
    for g in games:
        p = Pos(); me = g['me']; castled = None
        for i, u in enumerate(g['m'].split()):
            mv = next(m for m in p.legal() if uci(m) == u)
            if p.turn == me:
                move_no = i // 2 + 1
                if p.b[mv[0]].upper() == 'K' and abs(mv[1] - mv[0]) == 2 and castled is None:
                    castled = 'O-O' if mv[1] > mv[0] else 'O-O-O'; castle_moves.append(move_no)
                if move_no >= 8:
                    L = p.legal()
                    if len(L) > 1:
                        n += 1
                        for f in feats(p, mv): his[f] += 1
                        for m in L:
                            for f in feats(p, m): base[f] += 1 / len(L)
            p = p.push(mv)
        sides[castled or 'none'] += 1
    w = {}
    for f in FEATS:
        a = (his[f] + 1) / (n + 2); b = (base[f] + 1) / (n + 2)
        w[f] = round(max(-1.5, min(1.5, math.log(a / b))), 3)
    out = {'positions': n, 'weights': w,
           'rate': {f: round(his[f] / n, 3) for f in FEATS},
           'castle': {'avgMove': round(sum(castle_moves) / len(castle_moves), 1) if castle_moves else None, **sides},
           'games': len(games)}
    json.dump(out, open(os.path.join(ROOT, 'data', 'style.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
