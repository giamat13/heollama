#!/usr/bin/env python3
"""
heollama - Like ollama, but Hebrew messages are automatically translated to English before sending to the model,
and responses are translated back to Hebrew.

Usage:
    python3 main.py <model_name>
    python3 main.py llama3
    python3 main.py phi3.5
"""

import sys
import subprocess
import re

# Fix Windows encoding issues
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ANSI colors
CYAN   = "\033[96m"
YELLOW = "\033[93m"
GREEN  = "\033[92m"
GRAY   = "\033[90m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
RED    = "\033[91m"

BANNER = f"""
{CYAN}{BOLD}██╗  ██╗███████╗ ██████╗ ██╗     ██╗      █████╗ ███╗   ███╗ █████╗ {RESET}
{CYAN}{BOLD}██║  ██║██╔════╝██╔═══██╗██║     ██║     ██╔══██╗████╗ ████║██╔══██╗{RESET}
{CYAN}{BOLD}███████║█████╗  ██║   ██║██║     ██║     ███████║██╔████╔██║███████║{RESET}
{CYAN}{BOLD}██╔══██║██╔══╝  ██║   ██║██║     ██║     ██╔══██║██║╚██╔╝██║██╔══██║{RESET}
{CYAN}{BOLD}██║  ██║███████╗╚██████╔╝███████╗███████╗██║  ██║██║ ╚═╝ ██║██║  ██║{RESET}
{CYAN}{BOLD}╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝{RESET}
{GRAY}  {'ollama עם תרגום עברית<->אנגלית אוטומטי'[::-1]}{RESET}
"""


def run_ollama(model: str, prompt: str) -> str:
    """Run ollama with a prompt and return the output."""
    try:
        result = subprocess.run(
            ["ollama", "run", model, prompt],
            capture_output=True,
            timeout=120,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return f"[Error] {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return "[Error] Request timed out."
    except FileNotFoundError:
        print(f"{RED}Error: 'ollama' not found. Make sure ollama is installed and in your PATH.{RESET}")
        sys.exit(1)


def is_hebrew(text: str) -> bool:
    return bool(re.search(r'[\u0590-\u05FF]', text))


def fix_rtl(text: str) -> str:
    """
    Fix RTL display for Windows Terminal.
    - Reverses the order of tokens (Hebrew chunks vs non-Hebrew chunks)
    - Reverses characters WITHIN Hebrew tokens (so שלום stays שלום, not םולש)
    - Leaves English/numbers/punctuation tokens untouched
    """
    token_re = re.compile(r'[\u0590-\u05FF]+|[^\u0590-\u05FF]+')
    fixed_lines = []
    for line in text.splitlines():
        if is_hebrew(line):
            tokens = token_re.findall(line)
            # Reverse Hebrew token chars so they read correctly after line reversal
            flipped = []
            for tok in tokens:
                if is_hebrew(tok):
                    flipped.append(tok[::-1])  # reverse Hebrew chars
                else:
                    flipped.append(tok)        # keep English/numbers as-is
            fixed_lines.append("".join(reversed(flipped)))
        else:
            fixed_lines.append(line)
    return "\n".join(fixed_lines)


def translate_to_english(text: str, model: str) -> str:
    prompt = (
        "Translate the following Hebrew text to English. "
        "Output ONLY the English translation, no explanations, no notes:\n\n" + text
    )
    return run_ollama(model, prompt)


def translate_to_hebrew(text: str, model: str) -> str:
    prompt = (
        "Translate the following English text to Hebrew. "
        "Output ONLY the Hebrew translation, no explanations, no notes:\n\n" + text
    )
    return run_ollama(model, prompt)


def main():
    if len(sys.argv) < 2:
        print(f"{RED}Usage: python3 main.py <model_name>{RESET}")
        print(f"Example: {YELLOW}python3 main.py phi3.5{RESET}")
        sys.exit(1)

    model = sys.argv[1]

    print(BANNER)
    print(f"{BOLD}{fix_rtl('מודל:')} {RESET} {GREEN}{model}{RESET}")
    print(f"{GRAY}{fix_rtl('כתוב בעברית או באנגלית. /exit או Ctrl+C ליציאה.')}{RESET}")
    print(f"{GRAY}{'─' * 60}{RESET}\n")

    while True:
        try:
            user_input = input(f"{CYAN}{BOLD}>>> {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{GRAY}{fix_rtl('להתראות! 👋')}{RESET}")
            break

        if not user_input:
            continue

        if user_input.lower() in ["/exit", "/quit", "exit", "quit"]:
            print(f"{GRAY}{fix_rtl('להתראות! 👋')}{RESET}")
            break

        hebrew_mode = is_hebrew(user_input)

        # Step 1: translate input to English if Hebrew
        if hebrew_mode:
            print(f"{YELLOW}{fix_rtl('🔄 מתרגם לאנגלית...')}{RESET}")
            english_input = translate_to_english(user_input, model)
            print(f"{GRAY}{fix_rtl('📤 נשלח:')} {english_input}{RESET}")
        else:
            english_input = user_input

        # Step 2: send to model
        print(f"{GRAY}{fix_rtl(f'⏳ מחכה ל-{model}...')}{RESET}")
        response = run_ollama(model, english_input)

        # Step 3: translate response back to Hebrew if input was Hebrew
        if hebrew_mode:
            print(f"{YELLOW}{fix_rtl('🔄 מתרגם תשובה לעברית...')}{RESET}")
            hebrew_response = translate_to_hebrew(response, model)
            print(f"\n{GREEN}{BOLD}{model}:{RESET}")
            print(fix_rtl(hebrew_response))
        else:
            print(f"\n{GREEN}{BOLD}{model}:{RESET}")
            print(response)

        print(f"\n{GRAY}{'─' * 60}{RESET}\n")


if __name__ == "__main__":
    main()