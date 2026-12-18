# PerezBase

Learn the opening repertoire of chess teacher **José Miguel Pérez García** (FIDE 2227657) from his own games.
Made by one of his students, with his permission.

Live: https://set0panda.github.io/PerezBase/

## What it does

- **Guess his moves** (the big button): play through one of his games, guessing each of his moves while his
  opponent's moves play themselves. While the game is in positions he has reached in several games, you see what
  he plays there ("In his 24 games from here: c5 ×16, c6 ×3…"); the app tells you when the game becomes new.
  You get a score at the end, and the list shows your score for each game.
- **Play Perez AI:** play against an AI that plays like him. While the game follows one of his games it plays his
  own moves, chosen as often as he chose them. After that it picks among Stockfish's best moves the way he tends to,
  using a style profile learned from his games (`data/style.json`: he captures and gives check more than the
  position offers, castles kingside in most games, prefers knight and pawn moves, keeps his queen back).
  Three settings: Relaxed, His level, On his best day.
- **Drill his moves:** play his moves as White or Black from memory; positions you miss come back sooner.
- **Explore:** every position from his games, with how often he played each move and how it scored.

Works offline once opened, installs on phones and computers, in English and Spanish.

## Data

- `data/games.pgn`: his games, exported from his profile on
  [ChessBase Players](https://players.chessbase.com/en/player/perez-garcia_jose-miguel/199187) (the latest 100).
- `tools/build_perez.py` turns them into `data/tree.json` (one opening tree for his White games, one for his
  Black games, 15 moves deep) and `data/games.json`:

  ```
  py -3 -I tools/build_perez.py
  py -3 -I tools/style_perez.py
  ```

  `tools/style_perez.py` learns the style profile for the Perez AI: for each of his moves from move 8 on, it compares
  what he chose with all his legal moves (captures, checks, castling, which piece, retreats) and writes `data/style.json`.

- Opening names: the [Lichess chess-openings](https://github.com/lichess-org/chess-openings) list (CC0), in `tools/openings/`.

## Credits

Built on the Queen's Gambit Trainer. Stockfish 19 (GPL-3.0), sounds from Lichess's SFX set by Enigmahack
(AGPLv3+), fonts Archivo and Inter (OFL). The app itself is GPL-3.0 (see `LICENSE`).

Account sync is off (`config.js` is empty); fill in a separate Supabase project to turn it on.
Progress is saved on the device under its own name, so it never mixes with the other trainers on the same site.
