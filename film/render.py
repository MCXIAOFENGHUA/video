"""Run from the repository root: /usr/bin/python3 film/render.py"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'studio'))
from master import main

if __name__ == '__main__':
    main(1920, 30)
