"""Regenerate assets/preview.png from real simulation runs."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from desalination.charts import make_preview_figure

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "assets",
                       "preview.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print("wrote", make_preview_figure(out))
