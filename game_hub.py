#!/usr/bin/env python3
"""Terminal game hub with persistent per-game stats."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Dict, List, Optional

STATS_FILE = Path("user_stats.json")
DEFAULT_STATS: Dict[str, Dict[str, int]] = {
    "tic_tac_toe": {"wins": 0, "losses": 0, "draws": 0},
    "rock_paper_scissors": {"wins": 0, "losses": 0, "draws": 0},
    "hangman": {"wins": 0, "losses": 0, "draws": 0},
    "number_duel": {"wins": 0, "losses": 0, "draws": 0},
}

HANGMAN_WORDS = [
    "python",
    "algorithm",
    "terminal",
    "puzzle",
    "variable",
    "function",
    "hangman",
    "notebook",
    "network",
    "integer",
]


def load_stats() -> Dict[str, Dict[str, int]]:
    if not STATS_FILE.exists():
        return {game: results.copy() for game, results in DEFAULT_STATS.items()}

    with STATS_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)

    stats = {game: results.copy() for game, results in DEFAULT_STATS.items()}
    for game, game_results in data.items():
        if game in stats and isinstance(game_results, dict):
            for result_type in ("wins", "losses", "draws"):
                stats[game][result_type] = int(game_results.get(result_type, 0))
    return stats


def save_stats(stats: Dict[str, Dict[str, int]]) -> None:
    with STATS_FILE.open("w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)


def update_stats(stats: Dict[str, Dict[str, int]], game: str, outcome: str) -> None:
    if game in stats and outcome in stats[game]:
        stats[game][outcome] += 1


def display_stats(stats: Dict[str, Dict[str, int]]) -> None:
    print("\n=== Player Stats ===")
    for game, results in stats.items():
        title = game.replace("_", " ").title()
        print(
            f"{title}: "
            f"W {results['wins']} | L {results['losses']} | D {results['draws']}"
        )


def prompt_choice(prompt: str, valid_choices: List[str]) -> str:
    valid = {choice.lower() for choice in valid_choices}
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid:
            return choice
        print(f"Invalid choice. Choose one of: {', '.join(valid_choices)}")


def play_rock_paper_scissors(stats: Dict[str, Dict[str, int]]) -> None:
    print("\n=== Rock, Paper, Scissors ===")
    options = ["rock", "paper", "scissors"]
    user = prompt_choice("Pick rock, paper, or scissors: ", options)
    ai = random.choice(options)
    print(f"AI picked: {ai}")

    if user == ai:
        print("It's a draw!")
        update_stats(stats, "rock_paper_scissors", "draws")
    elif (
        (user == "rock" and ai == "scissors")
        or (user == "paper" and ai == "rock")
        or (user == "scissors" and ai == "paper")
    ):
        print("You win!")
        update_stats(stats, "rock_paper_scissors", "wins")
    else:
        print("AI wins!")
        update_stats(stats, "rock_paper_scissors", "losses")


def print_ttt_board(board: List[str]) -> None:
    print()
    for row in range(3):
        i = row * 3
        print(f" {board[i]} | {board[i + 1]} | {board[i + 2]} ")
        if row < 2:
            print("-----------")


def check_winner(board: List[str], marker: str) -> bool:
    wins = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6),
    ]
    return any(board[a] == board[b] == board[c] == marker for a, b, c in wins)


def available_moves(board: List[str]) -> List[int]:
    return [i for i, value in enumerate(board) if value not in {"X", "O"}]


def minimax(board: List[str], is_ai_turn: bool) -> int:
    if check_winner(board, "O"):
        return 1
    if check_winner(board, "X"):
        return -1

    moves = available_moves(board)
    if not moves:
        return 0

    if is_ai_turn:
        best_score = -999
        for move in moves:
            old = board[move]
            board[move] = "O"
            score = minimax(board, False)
            board[move] = old
            best_score = max(best_score, score)
        return best_score

    best_score = 999
    for move in moves:
        old = board[move]
        board[move] = "X"
        score = minimax(board, True)
        board[move] = old
        best_score = min(best_score, score)
    return best_score


def best_ai_move(board: List[str]) -> int:
    best_score = -999
    best_move = available_moves(board)[0]

    for move in available_moves(board):
        old = board[move]
        board[move] = "O"
        score = minimax(board, False)
        board[move] = old
        if score > best_score:
            best_score = score
            best_move = move
    return best_move


def play_tic_tac_toe(stats: Dict[str, Dict[str, int]]) -> None:
    print("\n=== Tic Tac Toe ===")
    board = [str(i + 1) for i in range(9)]

    while True:
        print_ttt_board(board)
        moves = available_moves(board)
        user_move = None
        while user_move is None:
            raw = input("Choose a spot (1-9): ").strip()
            if raw.isdigit() and int(raw) in {m + 1 for m in moves}:
                user_move = int(raw) - 1
            else:
                print("Please enter an open spot number from 1 to 9.")

        board[user_move] = "X"
        if check_winner(board, "X"):
            print_ttt_board(board)
            print("You win!")
            update_stats(stats, "tic_tac_toe", "wins")
            return

        if not available_moves(board):
            print_ttt_board(board)
            print("It's a draw!")
            update_stats(stats, "tic_tac_toe", "draws")
            return

        ai_move = best_ai_move(board)
        board[ai_move] = "O"
        print(f"AI picks spot {ai_move + 1}.")

        if check_winner(board, "O"):
            print_ttt_board(board)
            print("AI wins!")
            update_stats(stats, "tic_tac_toe", "losses")
            return

        if not available_moves(board):
            print_ttt_board(board)
            print("It's a draw!")
            update_stats(stats, "tic_tac_toe", "draws")
            return


def play_hangman(stats: Dict[str, Dict[str, int]]) -> None:
    print("\n=== Hangman ===")
    word = random.choice(HANGMAN_WORDS)
    guessed_letters = set()
    attempts_left = 6

    while attempts_left > 0:
        revealed = " ".join(letter if letter in guessed_letters else "_" for letter in word)
        print(f"\nWord: {revealed}")
        print(f"Attempts left: {attempts_left}")
        print(f"Guessed: {' '.join(sorted(guessed_letters)) or '(none)'}")

        if all(letter in guessed_letters for letter in word):
            print("You guessed the word!")
            update_stats(stats, "hangman", "wins")
            return

        guess = input("Guess a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isalpha():
            print("Enter a single letter.")
            continue
        if guess in guessed_letters:
            print("Already guessed that one.")
            continue

        guessed_letters.add(guess)
        if guess not in word:
            attempts_left -= 1
            print("Wrong guess.")

    print(f"Out of attempts. The word was '{word}'.")
    update_stats(stats, "hangman", "losses")


def play_number_duel(stats: Dict[str, Dict[str, int]]) -> None:
    print("\n=== Number Duel ===")
    print("Both you and AI pick a secret number between 1 and 20.")
    print("Take turns guessing; first to guess the opponent's number wins.")

    user_secret = random.randint(1, 20)
    ai_secret = random.randint(1, 20)
    ai_candidates = list(range(1, 21))

    while True:
        raw = input("Your guess for AI's number (1-20): ").strip()
        if not raw.isdigit() or not 1 <= int(raw) <= 20:
            print("Enter a number from 1 to 20.")
            continue
        user_guess = int(raw)

        if user_guess == ai_secret:
            print("You guessed the AI's number first. You win!")
            update_stats(stats, "number_duel", "wins")
            return

        ai_guess = random.choice(ai_candidates)
        ai_candidates.remove(ai_guess)
        print(f"AI guesses {ai_guess}.")

        if ai_guess == user_secret:
            print(f"AI guessed your number ({user_secret}) and wins.")
            update_stats(stats, "number_duel", "losses")
            return

        hint = "high" if user_guess > ai_secret else "low"
        print(f"Your guess was too {hint}. Keep going!")


def main() -> None:
    stats = load_stats()

    menu = {
        "1": ("Tic Tac Toe", play_tic_tac_toe),
        "2": ("Rock Paper Scissors", play_rock_paper_scissors),
        "3": ("Hangman", play_hangman),
        "4": ("Number Duel", play_number_duel),
        "5": ("View Stats", None),
        "6": ("Quit", None),
    }

    print("Welcome to the AI Game Hub!")
    while True:
        print("\nChoose a game:")
        for key, (name, _) in menu.items():
            print(f"{key}. {name}")

        choice = input("Select an option: ").strip()

        if choice == "6":
            save_stats(stats)
            print("Stats saved. Goodbye!")
            break
        if choice == "5":
            display_stats(stats)
            continue

        game_entry = menu.get(choice)
        if game_entry is None:
            print("Invalid menu option.")
            continue

        _, game_func = game_entry
        if game_func is not None:
            game_func(stats)
            save_stats(stats)


if __name__ == "__main__":
    main()
