import json
import random
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path

records_file = Path(__file__).parent / "records.json"
game_status = "waiting"
game_started_at = None
timer_after_id = None
tip_after_id = None
current_tip_index = 0
duration = 0
records = []
record_file = None
elapsed = 0
minutes = 0

root = tk.Tk()
root.title("Waiting Game")
root.geometry("840x560")
root.resizable(False, False)

content_frame = tk.Frame(root)
content_frame.pack(expand=True)

title_label = tk.Label(content_frame, text="Waiting Game", font=("Arial", 22, "bold"))
title_label.pack(pady=(28, 12))

status_label = tk.Label(content_frame, text="Waiting...", font=("Arial", 14))
status_label.pack(pady=8)

timer_label = tk.Label(content_frame, text="Time: 00:00", font=("Arial", 12))
timer_label.pack(pady=4)

message_label = tk.Label(
    content_frame,
    text="Press start and don't switch to other windows",
    font=("Arial", 11),
)
message_label.pack(pady=8)

tips = [
    "Did you know that you are wasting your time",
    "Jee you sure got nothin to do",
    "Make sure you don't missclick",
    "Aga",
    "You should do something else instead of staring",
    "There's is no game! (Seriously)",
    "[placeholder]",
    "I don't feel like making them all useful",
    "ninenineninenineninenineninenineninenineninenineninenineninenineninenineninenineninenine",
    "You should make something while you're at this",
    "You could've been doing something far greater than this",
    "Do something else",
    "10/10 people that played this game wasted their time",
    "67",
    "",
    "Are you bored yet",
    "Did you know that after 50k seconds you'll get absolutely nothing?",
    "Go to bed",
    "John Lenin",
    "This game isn't worth your time",
]
shuffled_tips = tips.copy()

start_button = tk.Button(content_frame, text="Start", width=18)
start_button.pack(pady=16)

play_again_button = tk.Button(
    content_frame, text="Play Again", width=18
)


def finish_game():
    global game_status, timer_after_id, tip_after_id
    global duration, records, record_file

    if game_status != "playing":
        return

    duration = int(time.monotonic() - game_started_at)
    timer_label.config(text=format_elapsed(duration))
    if timer_after_id is not None:
        root.after_cancel(timer_after_id)
        timer_after_id = None
    if tip_after_id is not None:
        root.after_cancel(tip_after_id)
        tip_after_id = None

    if records_file.exists():
        with records_file.open("r", encoding="utf-8") as record_file:
            records = json.load(record_file)
    else:
        records = []

    records.append(
        {
            "played_at": datetime.now().isoformat(timespec="seconds"),
            "duration_seconds": duration,
        }
    )
    with records_file.open("w", encoding="utf-8") as record_file:
        json.dump(records, record_file, ensure_ascii=False, indent=2)

    game_status = "game_over"
    root.attributes("-topmost", False)
    status_label.config(text="You changed your windoow, game over kiddo xoxo")
    message_label.config(text="Game Over")
    start_button.pack_forget()
    play_again_button.pack(pady=16)


def update_tip():
    global current_tip_index, tip_after_id

    tip_after_id = None
    if game_status != "playing":
        return

    current_tip_index = (current_tip_index + 1) % len(shuffled_tips)
    message_label.config(text=shuffled_tips[current_tip_index])
    tip_after_id = root.after(10000, update_tip)


def start_game():
    global game_status, game_started_at, timer_after_id
    global current_tip_index, tip_after_id, shuffled_tips

    if timer_after_id is not None:
        root.after_cancel(timer_after_id)
        timer_after_id = None
    if tip_after_id is not None:
        root.after_cancel(tip_after_id)
        tip_after_id = None
    game_status = "playing"
    game_started_at = time.monotonic()
    shuffled_tips = random.sample(tips, k=len(tips))
    current_tip_index = 0
    status_label.config(text="Waiting...")
    timer_label.config(text="Time: 00:00")
    message_label.config(text=shuffled_tips[current_tip_index])
    start_button.pack_forget()
    play_again_button.pack_forget()
    root.attributes("-topmost", True)
    root.lift()
    root.focus_force()
    update_timer()
    tip_after_id = root.after(10000, update_tip)


def format_elapsed(seconds):
    global minutes

    minutes, seconds = divmod(seconds, 60)
    return f"Time: {minutes:02d}:{seconds:02d}"


def update_timer():
    global timer_after_id, elapsed

    timer_after_id = None
    if game_status != "playing" or game_started_at is None:
        return

    elapsed = int(time.monotonic() - game_started_at)
    timer_label.config(text=format_elapsed(elapsed))
    timer_after_id = root.after(1000, update_timer)


def check_window():
    if game_status == "playing" and (
        root.state() == "iconic" or root.focus_displayof() is None
    ):
        finish_game()


def check_focus(event=None):
    if game_status != "playing":
        return

    root.after_idle(check_window)


start_button.config(command=start_game)
play_again_button.config(command=start_game)
root.bind_all("<FocusOut>", check_focus)
root.bind("<Unmap>", check_focus)
root.mainloop()
