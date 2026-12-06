"""Compatibility entry point. The current walkthrough includes installation."""

from simulation_video import main
from pathlib import Path
import shutil

if __name__ == "__main__":
    main()
    d = Path(__file__).resolve().parents[1] / "deliverables"
    shutil.copy2(
        d / "SkyReach_walkthrough.mp4", d / "SkyReach_tightening_explained.mp4"
    )
