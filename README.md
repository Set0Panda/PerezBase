# PerezBase

Learn the opening repertoire of chess teacher **José Miguel Pérez García** (FIDE 2227657) from his own games.
Made by one of his students, with his permission.

Live: https://set0panda.github.io/PerezBase/

## What it does

- **Drill:** play his moves as White or Black from memory. The trainer answers the way his opponents did,
  and a move counts as right if he played it in that position in one of his games. Positions you miss come
  back sooner; ones you know come back after 1, 3, 7, 16 and 35 days.
- **Explore:** every position from his games, with how often he played each move and how it scored,
  plus Stockfish's evaluation (worked out on your device).
- **His games:** replay his games and guess his moves, with his side at the bottom.
- **Play Stockfish:** play the engine from his main line or from any position in Explore.
- **My games:** bring in your own Lichess or Chess.com games and see where you left his repertoire,
  then practise those positions.

Works offline once opened, installs on phones and computers, in English and Spanish.

## Data

- `data/games.pgn`: his games, exported from his profile on
  [ChessBase Players](https://players.chessbase.com/en/player/perez-garcia_jose-miguel/199187) (the latest 100).
- `tools/build_perez.py` turns them into `data/tree.json` (one opening tree for his White games, one for his
  Black games, 15 moves deep) and `data/games.json`:

  ```
  py -3 -I tools/build_perez.py
  ```

- Opening names: the [Lichess chess-openings](https://github.com/lichess-org/chess-openings) list (CC0), in `tools/openings/`.

## Credits

Built on the Queen's Gambit Trainer. Stockfish 19 (GPL-3.0), sounds from Lichess's SFX set by Enigmahack
(AGPLv3+), fonts Archivo and Inter (OFL). The app itself is GPL-3.0 (see `LICENSE`).

Account sync is off (`config.js` is empty); fill in a separate Supabase project to turn it on.
Progress is saved on the device under its own name, so it never mixes with the other trainers on the same site.
