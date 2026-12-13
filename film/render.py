"""Run from the repository root: /usr/bin/python3 film/render.py"""
from pathlib import Path
import sys
import multiprocessing as mp
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studio'))
from master import main

if __name__ == '__main__':
    # Never fork workers holding an inherited copy of the FFmpeg input pipe.
    mp.set_start_method('spawn')
    main(1920, 30)
