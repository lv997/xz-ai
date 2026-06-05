from pathlib import Path
import sys

vendor_path = Path(__file__).resolve().parent / "vendor"
if vendor_path.is_dir():
    sys.path.insert(0, str(vendor_path))

import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
