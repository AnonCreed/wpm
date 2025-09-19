
import curses
from curses import wrapper
import time
import random
import json
import os

TEXT_FILE = "text.txt"
SCORE_FILE = "scores.json"

# ----------------- Utility functions -----------------

def load_lines(filename=TEXT_FILE):
    """Load non-empty lines from text file"""
    with open(filename, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def load_scores():
    """Load scores from JSON or initialize"""
    if not os.path.exists(SCORE_FILE):
        return {"highscores": {"15":0,"30":0,"60":0,"infinite":0}, "history":[]}
    try:
        with open(SCORE_FILE,"r") as f:
            data = json.load(f)
            if "highscores" not in data:
                data["highscores"] = {"15":0,"30":0,"60":0,"infinite":0}
            if "history" not in data:
                data["history"] = []
            return data
    except json.JSONDecodeError:
        return {"highscores": {"15":0,"30":0,"60":0,"infinite":0}, "history":[]}

def save_score(mode, wpm):
    """Save score to JSON and update highscore"""
    scores = load_scores()
    scores["history"].append({"mode":mode,"wpm":wpm})
    if wpm > scores["highscores"].get(mode, 0):
        scores["highscores"][mode] = wpm
    with open(SCORE_FILE,"w") as f:
        json.dump(scores, f, indent=4)

# ----------------- Display functions -----------------

def display_lines(stdscr, lines, current_idx, current_text, wpm, time_left=None):
    """Display rolling lines, typed chars, cursor, WPM, timer"""
    stdscr.clear()
    height, width = stdscr.getmaxyx()
    max_len = width-1

    for i in range(3):  # show 3 lines
        idx = current_idx + i
        if idx < len(lines):
            line = lines[idx][:max_len]
            if i == 0:
                # typed characters
                for j, char in enumerate(current_text):
                    correct_char = line[j] if j < len(line) else ""
                    color = curses.color_pair(1) if char==correct_char else curses.color_pair(2)
                    stdscr.addch(i, j, char, color)
                # cursor underline
                cursor_x = len(current_text)
                if cursor_x < len(line):
                    stdscr.addch(i, cursor_x, line[cursor_x], curses.A_UNDERLINE)
                # rest of line
                if cursor_x+1 < len(line):
                    stdscr.addstr(i, cursor_x+1, line[cursor_x+1:])
            else:
                stdscr.addstr(i,0,line)
    stdscr.addstr(5,0,f"WPM: {wpm}")
    if time_left is not None:
        stdscr.addstr(6,0,f"Time left: {int(time_left)}s")
    stdscr.refresh()

# ----------------- Typing logic -----------------

def run_typing_test(stdscr, lines, mode_time=None):
    """Main typing test logic (timed or infinite)"""
    current_idx = 0
    current_text = []
    total_typed = 0
    start_time = time.time()
    curses.curs_set(0)
    stdscr.nodelay(True)

    while True:
        elapsed = time.time() - start_time
        time_left = mode_time - elapsed if mode_time else None
        wpm = round((total_typed + len(current_text)) / (max(elapsed,1)/60)/5)
        display_lines(stdscr, lines, current_idx, current_text, wpm, time_left)

        # Stop conditions
        if mode_time and time_left <= 0:
            stdscr.nodelay(False)
            return wpm
        if current_idx >= len(lines):
            stdscr.nodelay(False)
            return wpm

        try:
            key = stdscr.getkey()
        except:
            continue

        if key == '\x1b':  # ESC
            stdscr.nodelay(False)
            return None
        elif key in ("KEY_BACKSPACE", '\b', "\x7f"):
            if current_text: current_text.pop()
        elif key in ("\n","\r"):
            # only advance if line finished
            if "".join(current_text) == lines[current_idx]:
                total_typed += len(current_text)
                current_idx += 1
                current_text = []
        elif len(current_text) < len(lines[current_idx]):
            current_text.append(key)
            # auto advance if line finished
            if "".join(current_text) == lines[current_idx]:
                total_typed += len(current_text)
                current_idx += 1
                current_text = []

# ----------------- Main menu -----------------

def main(stdscr):
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # correct
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # wrong

    lines = load_lines()
    mode_map = {"1":15,"3":30,"6":60,"9":"infinite"}

    while True:
        stdscr.clear()
        stdscr.addstr("Typing Test Terminal (ESC to exit)\n")
        stdscr.addstr("1: 15 sec  3: 30 sec  6: 60 sec  9: Infinite mode\n")
        stdscr.addstr("Select mode: ")
        stdscr.refresh()

        try:
            mode = stdscr.getkey()
        except:
            continue

        if mode == '\x1b':
            break
        elif mode in mode_map:
            # pick 50 random lines for timed mode or 1 line for infinite
            if mode_map[mode] == "infinite":
                selected_lines = [random.choice(lines)]
            else:
                selected_lines = random.sample(lines, min(50,len(lines)))

            if mode_map[mode] == "infinite":
                wpm = run_typing_test(stdscr, selected_lines, mode_time=None)
                mode_str = "infinite"
            else:
                wpm = run_typing_test(stdscr, selected_lines, mode_time=mode_map[mode])
                mode_str = str(mode_map[mode])

            if wpm is not None:
                save_score(mode_str, wpm)

            stdscr.addstr(7,0,f"Your WPM: {wpm if wpm else 0}")
            stdscr.addstr(8,0,"Press any key to continue...")
            stdscr.nodelay(False)
            stdscr.getkey()

if __name__ == "__main__":
    wrapper(main)
