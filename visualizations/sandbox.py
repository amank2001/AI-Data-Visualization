import re

SAFE_BUILTINS = {
    "range": range, "len": len, "min": min, "max": max, "sum": sum, "abs": abs, "round": round,
    "enumerate": enumerate, "zip": zip, "list": list, "dict": dict, "set": set, "tuple": tuple,
    "float": float, "int": int, "str": str, "print": print,
}

def run_user_code(code: str, exec_globals: dict):
    code = code.strip()
    if code.startswith("```"):
        code = re.sub(r"^```(?:python)?", "", code)
        code = code.rstrip("`").strip()
    cleaned_lines = []
    for line in code.splitlines():
        if line.strip().startswith("import") or line.strip().startswith("from"):
            continue
        cleaned_lines.append(line)
    code = "\n".join(cleaned_lines)
    exec(code, exec_globals)
