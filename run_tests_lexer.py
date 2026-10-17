import glob, re
from lexer import Lexer

for kira in sorted(glob.glob("tests/*.kira")):
    expected = open(kira.replace(".kira", ".expected.txt")).read()
    want = int(re.search(r"Total tokens: (\d+)", expected).group(1))
    tokens, errors = Lexer(open(kira).read()).make_tokens()
    status = "OK" if len(tokens) == want else "MISMATCH"
    print(kira, "| tokens:", len(tokens), "expected:", want, status, "| errors:", len(errors))
    for e in errors:
        print("   ", e.as_string())