from pathlib import Path
import os
import sys

vendor_path = Path(__file__).resolve().parent / "vendor"
if vendor_path.is_dir():
    sys.path.insert(0, str(vendor_path))

import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8765"))
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=True)
