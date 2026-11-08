import glob
import os
import subprocess
import sys
 
 
def get_counts(text):
    # The lines after "== TOKEN COUNTS ==" (total and each type)
    counts = []
    reading = False
    for line in text.splitlines():
        if line.startswith("== TOKEN COUNTS"):
            reading = True
        elif line.startswith("== AST"):
            reading = False
        elif reading and line.strip():
            counts.append(line.strip())
    return counts
 
 
def get_ast(text):
    # The lines after "== AST =="
    ast = []
    reading = False
    for line in text.splitlines():
        if line.startswith("== AST"):
            reading = True
        elif reading and line.strip():
            ast.append(line.rstrip())
    return ast
 
 
def get_errors(text):
    # Error type and line number only, for example ('LexicalError', '4')
    errors = []
    for line in text.splitlines():
        for error_type in ("LexicalError", "SyntaxError"):
            if line.startswith(error_type):
                if "at end of input" in line:
                    errors.append((error_type, "end"))
                else:
                    line_number = line.split("line ")[1].split(",")[0]
                    errors.append((error_type, line_number))
    return errors
 
 
def main():
    folder = "."
    if len(sys.argv) > 1:
        folder = sys.argv[1]
    kira_files = sorted(glob.glob(os.path.join(folder, "*.kira")))
    if not kira_files:
        print("No .kira files found in", folder)
        return
 
    passed = 0
    print("TEST                                RESULT")
    for kira_path in kira_files:
        name = os.path.basename(kira_path)
        base = kira_path[:-len(".kira")]
        expected_path = base + ".expected.txt"
        if not os.path.exists(expected_path):
            expected_path = base + "_expected.txt"
        if not os.path.exists(expected_path):
            print(f"{name:<36}SKIP    no expected file")
            continue
 
        with open(expected_path, encoding="utf-8") as f:
            expected = f.read()
        run = subprocess.run([sys.executable, "main.py", kira_path],
                             capture_output=True, text=True, timeout=30)
        actual = run.stdout + run.stderr
 
        problems = []
        if "Traceback" in actual:
            problems.append("program crashed")
        if get_counts(expected) != get_counts(actual):
            problems.append("token counts differ")
        if get_errors(expected) != get_errors(actual):
            problems.append("errors differ")
        elif get_ast(expected) != get_ast(actual):
            problems.append("AST differs")
 
        if problems:
            print(f"{name:<36}FAIL    {', '.join(problems)}")
        else:
            print(f"{name:<36}PASS")
            passed += 1
 
    print()
    print(f"{passed}/{len(kira_files)} passed")
 
 
main()