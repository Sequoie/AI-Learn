if __name__ == "__main__" and not __package__:
    import runpy
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    runpy.run_module("nabia.start_the_battle", run_name="__main__")
    raise SystemExit

from .longmen_vs_nabiya import main_battle_loop

if __name__ == "__main__":
    main_battle_loop(0.25)
