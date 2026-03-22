"""Demo client for the Reconciliation Agent API (streaming only).

Usage:
    python3 scripts/demo_client.py stream "¿Por qué hay discrepancia en envío #4402?"
    python3 scripts/demo_client.py interactive
"""

import sys
import httpx

BASE_URL = "http://localhost:8000/api/v1"


def stream(prompt: str) -> None:
    current_event = ""

    with httpx.stream(
        "POST",
        f"{BASE_URL}/query/stream",
        json={"prompt": prompt},
        timeout=60.0,
    ) as response:
        for line in response.iter_lines():
            if line.startswith("event:"):
                current_event = line[6:].strip()
            elif line.startswith("data:"):
                # Don't strip token data — spaces are significant
                data = line[5:]
                if len(data) > 0 and data[0] == " ":
                    data = data[1:]  # Remove only the single SSE spec space after "data:"

                if current_event == "status":
                    print(f"\n  [status] {data}")
                elif current_event == "token":
                    print(data, end="", flush=True)
                elif current_event == "done":
                    print("\n\n[Stream completed]")
                elif current_event == "error":
                    print(f"\n  [ERROR] {data}")


def interactive() -> None:
    print("Interactive streaming mode (type 'quit' to exit)\n")

    while True:
        try:
            prompt = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if prompt.lower() in ("quit", "exit", "q"):
            break
        if not prompt:
            continue

        stream(prompt)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "stream" and len(sys.argv) > 2:
        stream(sys.argv[2])
    elif command == "interactive":
        interactive()
    else:
        print(__doc__)
        sys.exit(1)
