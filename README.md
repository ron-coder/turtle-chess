# Turtle Chess: An Interactive Chess Simulator

**Demo video:** [Watch the demo](https://drive.google.com/file/d/1waV6cXavn-x8vzR1S9N0tyqGKx4sO3QO/view?usp=sharing)

CISC 121 Individual Project, Ron Shamir

## Description

Turtle Chess is a full two-player chess game built with Python's `turtle` graphics. You play by clicking pieces on the board. The program works out every legal move, highlights it, and enforces the complete rules of chess, including check, checkmate, stalemate, castling, en passant, promotion and every official draw rule.

The goal of the project was to take the kind of step-by-step algorithm visualization we did in class (like backtracking for N-Queens) and apply it to a much larger rule system. Every time you click a piece, the program runs a move-generation algorithm and shows you the result on the board.

## Features

**Gameplay**
- Click a piece to see all of its legal moves highlighted, then click a square to move
- Illegal moves are never shown, including moves that would leave your own king in check
- Check, checkmate and stalemate are detected automatically
- Castling on both sides, with all the conditions (king and rook unmoved, empty path, king not in check or passing through check)
- En passant
- Pawn promotion with a pop-up menu to choose a queen, rook, bishop or knight (or automatic queen promotion)

**Game endings**
- Victory by checkmate
- Victory by resignation
- Draw by mutual agreement
- Draw by stalemate
- Draw by insufficient material
- Draw by threefold repetition
- Draw by the 50-move rule (claimed with the draw button)
- Draw by the 75-move rule (automatic)

**Interface**
- Undo and redo moves with on-screen arrows or the arrow keys
- Material difference score for each side, plus a row of captured pieces
- Highlight for whose turn it is
- Pause menu with resume, quit and restart
- Info screen
- Sound effects for moves, captures, checks, castling, promotion and game end
- Restart or exit after a game ends

**Settings menu (18 toggles)**
Dark mode, board flip after each move, move highlighting, selected-piece highlighting, undo, material difference, info button, en passant, castling, sound effects, resignation, draw offers, auto-promote to queen, current-turn indicator, pause, coloring the kings when the game ends, and an option to lock the settings permanently.

## Installation

1. Install **Python 3.8 or newer** from [python.org](https://www.python.org/downloads/). The `turtle` and `tkinter` modules come with it.
   - If you use Homebrew Python on a Mac, also run `brew install python-tk`.
2. Download or clone this repository:
   ```
   git clone https://github.com/ron-coder/turtle-chess.git
   cd turtle-chess
   ```
3. Install the sound library (optional, the game runs silently without it):
   ```
   pip install -r requirements.txt
   ```

## How to Run

```
python chess_game.py
```

The game opens in fullscreen. It is laid out for a screen of at least **1430 × 890** pixels. On a smaller screen some buttons may be cut off.

All the `.gif` and `.mp3` files must stay in the same folder as `chess_game.py`.

## Controls

| Action | Mouse | Keyboard |
|---|---|---|
| Select a piece / move | Click the piece, then a highlighted square | |
| Undo / redo | Left and right arrows beside the board | Left / Right arrow keys |
| Pause menu | Pause button (top left) | Esc |
| Settings | Gear button (top right) | S |
| Info screen | "i" button under the board | I |
| Resign | × button (left), then the green square to confirm | |
| Offer draw | = button (right), then the green square to accept | |
| Refresh the screen if anything draws wrong | | R |

Team 2 (white pieces) moves first.

## How It Works

**Board.** The board is an 8×8 list of lists. Each square holds a two-character string: the piece type (`p`, `h`, `b`, `r`, `q`, `k`) and the team (`1` or `2`), or `"  "` for empty. All game state lives in one dictionary, which makes undo and redo simple: every move saves a deep copy of the state on a stack.

**Move generation.** `highlight()` builds a list of moves for the selected piece:
- Knights and kings use fixed lists of offsets.
- Rooks, bishops and queens walk outward in each direction until they hit the edge or a piece. A queen is treated as a rook plus a bishop.
- Pawns handle one-step moves, two-step first moves, diagonal captures and en passant.

**Legal moves.** Each candidate move is tried on the board, then the program checks whether the moving side's king is in check. If it is, the move is thrown out. Then the board is put back.

**Check detection.** Instead of checking every enemy piece, the program looks outward from the king. It pretends the king is each type of piece in turn. If the king, moving like a knight, could capture an enemy knight, then that knight is attacking the king. The same goes for rooks, bishops, queens, pawns and kings. This needs only six checks no matter how many pieces are on the board.

**Checkmate and stalemate.** After every move, the program looks for any legal move for the other side. No legal moves while in check means checkmate. No legal moves without check means stalemate.

**Threefold repetition.** Each position (board, side to move and castling rights) is turned into a string and counted in a dictionary. The count resets after any capture or pawn move, since the earlier positions can never come back.

## Python Concepts Used

- Functions with default arguments, and a list of buttons that stores functions to call
- Nested loops for move generation and board scanning
- Conditionals for every chess rule
- Lists, nested lists, dictionaries and sets
- `copy.deepcopy` for the undo/redo stacks
- Event-driven programming with `onscreenclick` and `onkey`
- Threads, so sound effects play without freezing the board

## Lessons Learned

This was my first non-linear (event driven) programme. Rather than continuously processing, the programme waits for user inputs (mouse clicks and/or keys pressed) and reacts to these. I also learnt that whilst turtle can be used to create a graphical interface for programmes, it does not provide great facilities for creating such aspects as menus, buttons and pictures – so many features required alternative methods to implement them. Regarding the chess functionality, I learnt several new chess rules (such as ‘en passant’) and realised that there are numerous ways for a game of chess to end in a draw – each of which required specific handling. Identifying and displaying (only) permissible moves (those which do not allow/leave your own King in ‘check’) posed the most difficult task. From this I then developed the ability to recognise when a player has achieved checkmate.

## Opportunities

There are various things which I would like to include in my project. Firstly, I would implement a computer player – using a minimax algorithm (with alpha-beta cut-off). To assist novices I would also display a ‘heat-map’ indicating which squares the opponent attacks on the board. Further, I would allow users to save and re-open games – recording moves in standard chess format. Rather than restricting users to playing within a specific sized window, I would allow the board to automatically adjust to accommodate any display. Finally, I would introduce timers to enable timed games to be played. Due to turtle’s restrictions, I would divide my code into different sections – for handling the chess rules, graphics and user interaction. This would also facilitate future transition to another (more suitable) graphics package.

## Wins

Most proudly I can say that my game correctly implements all the recognised chess rules – including en passant, castling and the various methods by which a game can be drawn. My check recognition method starts from the King’s position and scans outwards – resulting in both a compact and quick technique applicable across all pieces. Both ‘undo’ and ‘redo’ functions operate for all move types. Through the settings option, players can toggle 18 options (including a complete dark theme) on and off throughout gameplay. Successfully implementing all of these features (despite turtle’s constraints) is something I am pleased to have achieved.

## Files

| File | Purpose |
|---|---|
| `chess_game.py` | The full program |
| `requirements.txt` | Optional sound library |
| `info.gif`, `info flip.gif`, `dark info.gif`, `dark info flip.gif` | Info screen images |
| `on.gif`, `off.gif` | Settings toggle images |
| `game-start.mp3`, `game-end.mp3`, `move-self.mp3`, `capture.mp3`, `move-check.mp3`, `castle.mp3`, `promote.mp3` | Sound effects |
