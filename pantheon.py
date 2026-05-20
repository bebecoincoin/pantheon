#!/usr/bin/env python3
"""Pantheon — Lanceur (GUI par defaut, CLI avec --cli)."""

import sys


def main() -> None:
    if "--cli" in sys.argv or "-c" in sys.argv:
        from pantheon_cli import main as cli_main
        cli_main()
    else:
        try:
            from pantheon_gui import main as gui_main
            gui_main()
        except Exception as e:
            print(f"GUI indisponible ({e}), mode terminal...")
            from pantheon_cli import main as cli_main
            cli_main()


if __name__ == "__main__":
    main()
