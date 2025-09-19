import curses
from curses import wrapper
import time

def start_screen(stdscr):
    stdscr.clear()
    stdscr.addstr("Do the WPM test you slow dumbo......\n")
    stdscr.addstr("Press any key to begin")
    stdscr.refresh()
    stdscr.getkey()


def display_test(stdscr, target_text, current_text, wpm):
    """Displays the target text and the user's typed text with colors."""
    stdscr.clear()
    stdscr.addstr(0, 0, target_text)

    # Draw typed characters
    for i, char in enumerate(current_text):
        correct_char = target_text[i] if i < len(target_text) else ""
        color = curses.color_pair(1) if char == correct_char else curses.color_pair(2)
        stdscr.addch(0, i, char, color)

    # Draw cursor
    cursor_x = len(current_text)
    if cursor_x < len(target_text):
        stdscr.addch(0, cursor_x, target_text[cursor_x], curses.A_UNDERLINE)

    # Display WPM
    stdscr.addstr(2, 0, f"WPM: {wpm}")


def wpm_test(stdscr):
    target_text = "some randoooom test to use and test as well"
    current_text = []
    start_time = time.time()

    stdscr.clear()
    curses.curs_set(0)  # hide terminal cursor
    display_test(stdscr, target_text, current_text, wpm=0)
    stdscr.refresh()
    stdscr.getkey()  # wait for first key
    stdscr.nodelay(True)  # make getkey non-blocking

    while True:
        # Calculate WPM
        time_elapsed = max(time.time() - start_time, 1)
        wpm = round(len(current_text) / (time_elapsed / 60) / 5)

        # Update display
        display_test(stdscr, target_text, current_text, wpm)
        stdscr.refresh()

        if "".join(current_text)==target_text:
            stdscr.nodelay(False)
            break

        # Get user input
        try:
            key = stdscr.getkey()
        except:
            continue  # No input, continue the loop
        
        # ESC to exit
        if key == '\x1b':
            break

        # Handle backspace
        elif key in ("KEY_BACKSPACE", '\b', "\x7f"):
            if current_text:
                current_text.pop()

        # Add typed character
        elif len(current_text) < len(target_text):
            current_text.append(key)


def main(stdscr):
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # correct
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # wrong
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)

    start_screen(stdscr)
    while True:
        wpm_test(stdscr)
        stdscr.addstr( 3, 0, "test finish any key to contivue")
        key = stdscr.getkey()
        if ord(key) == 27:  # ESC key
            break


wrapper(main)

abcdefghijklmnopqrstuvwxyz