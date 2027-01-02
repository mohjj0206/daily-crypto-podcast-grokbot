#!/usr/bin/env python3
"""Shared experimental entry point for sample and formal v2.15 builds (§34).

Both modes delegate to the same v2.15 renderer and layout validation.
This does not change the default v2.12 baseline.
"""
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from video_engine_v2.evolution_templates_v15 import build, main

if __name__ == "__main__":
    main()
