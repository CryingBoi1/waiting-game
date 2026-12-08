import json
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path

records_file = Path(__file__).parent / "records.json"
game_status = "waiting"
game_started_at = None

root = tk.Tk()
root.title("Waiting Game")
root.geometry("420x280")
root.resizable(False, False)

title_label = tk.Label(root, text="Waiting Game", font=("Arial", 22, "bold"))
title_label.pack(pady=(28, 12))

status_label = tk.Label(root, text="Waiting...", font=("Arial", 14))
status_label.pack(pady=8)

message_label = tk.Label(
    root,
    text="Press start and don't switch to other windows",
    font=("Arial", 11),
)
message_label.pack(pady=8)


def finish_game():
    global game_status

    if game_status != "playing":
        return

    duration = int(time.time() - game_started_at)
    if records_file.exists():
        with records_file.open("r", encoding="utf-8") as file:
            records = json.load(file)
    else:
        records = []

    records.append(
        {
            "played_at": datetime.now().isoformat(timespec="seconds"),
            "duration_seconds": duration,
        }
    )
    with records_file.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)

    game_status = "game_over"
    root.attributes("-topmost", False)
    status_label.config(text="You lost your spot in the line!")
    message_label.config(text="Game Over")
    start_button.pack_forget()
    play_again_button.pack(pady=16)


def start_game():
    global game_status, game_started_at

    game_status = "playing"
    game_started_at = time.time()
    status_label.config(text="Waiting...")
    message_label.config(text="Keep your spot in the line.")
    start_button.pack_forget()
    play_again_button.pack_forget()
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()


def check_focus(event=None):
    if game_status != "playing":
        return

    def check_window():
        if game_status == "playing" and (
            root.state() == "iconic" or root.focus_displayof() is None
        ):
            finish_game()

    root.after_idle(check_window)


start_button = tk.Button(root, text="Start", width=18, command=start_game)
start_button.pack(pady=16)

play_again_button = tk.Button(
    root, text="Play Again", width=18, command=start_game
)

root.bind_all("<FocusOut>", check_focus)
root.bind("<Unmap>", check_focus)
root.mainloop()
