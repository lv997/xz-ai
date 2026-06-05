from pathlib import Path
import sys

vendor_path = Path(__file__).resolve().parents[1] / "vendor"
if vendor_path.is_dir():
    sys.path.insert(0, str(vendor_path))
