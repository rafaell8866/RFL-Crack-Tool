import json
from datetime import datetime
from pathlib import Path


def save_report(data, fmt="json", folder="reports"):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = out / f"rfl_report_{stamp}.{fmt}"
    if fmt == "json":
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    elif fmt == "txt":
        lines = ["RFL CRACK TOOL - SECURITY AUDIT REPORT", "=" * 42]
        for key, value in data.items():
            lines.append(f"{key}: {value}")
        path.write_text("\n".join(lines), encoding="utf-8")
    else:
        raise ValueError("Report format must be 'json' or 'txt'.")
    return path
