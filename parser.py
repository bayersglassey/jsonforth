
import json
import re
from decimal import Decimal
from datetime import datetime

DEBUG_LOGGING = 0

def get_tok(s, depth=0):
    tok = s.pop(0)[0]
    return tok

def is_string_literal(tok):
    # DETECTING STRING LITERALS WITH REGEXES? GOOD IDEA
    return len(tok) >=2 and tok[0] in ["'", "\""] and tok[-1] == tok[0]

def isname(x):
    return (
        (x[0] == "_" or x[0].isalpha()) and
        all([c == "_" or c.isalnum() for c in x[1:]])
    )

def parse(s):
    # TOKENIZER IMPLEMENTED WITH SINGLE REGEX! HIGH FIVES ALL ROUND
    s = re.findall(r"(([\'\"]).*?\2|\S+|\s+)", s)
    token_stack = [(list, [])]
    depth = 0
    while len(s) > 0:
        tok = get_tok(s)
        if not tok.isspace():
            new_toks = token_stack[-1][1]
            if DEBUG_LOGGING > 0:
                print("  " * depth + ": {}".format(tok))
            if tok == "[]":
                new_toks.append([])
            elif tok == "{}":
                new_toks.append({})
            elif tok == "()":
                new_toks.append("")
            elif tok == "[":
                token_stack.append((list, []))
                depth += 1
            elif tok == "]":
                T, new_tok = token_stack.pop()
                new_toks = token_stack[-1][1]
                assert(T == list)
                new_toks.append(new_tok)
                depth -= 1
            elif tok == "{":
                token_stack.append((dict, []))
                depth += 1
            elif tok == "}":
                T, pairs = token_stack.pop()
                new_toks = token_stack[-1][1]
                assert(T == dict)
                new_tok = {}
                while len(pairs) > 0:
                    key = pairs.pop(0)
                    value = pairs.pop(0)
                    new_tok[key] = value
                new_toks.append(new_tok)
                depth -= 1
            elif tok == "(":
                token_stack.append((tuple, []))
                depth += 1
            elif tok == ")":
                T, new_tok = token_stack.pop()
                new_toks = token_stack[-1][1]
                assert(T == tuple)
                new_toks.append("#expr")
                new_toks.append(new_tok)
                depth -= 1
            elif is_string_literal(tok):
                new_toks.append("$"+tok[1:-1])
            elif tok.isdigit() or tok[0] == "-" and tok[1:].isdigit():
                new_toks.append(int(tok))
            elif tok == "true":
                new_toks.append(True)
            elif tok == "false":
                new_toks.append(False)
            elif tok == "null":
                new_toks.append(None)
            elif tok == ":":
                pass
            elif tok == "(":
                pass
            elif tok == ")":
                pass
            elif tok == "..":
                pass
            elif tok == "%":
                tok = get_tok(s)
                if tok.isspace():
                    while not (tok.isspace() and "\n" in tok) and len(s) > 0:
                        tok = get_tok(s)
                else:
                    # This will do weird things e.g. %"abc" will parse to the word "%\"abc\""
                    new_toks.append("%{}".format(tok))
            elif tok == "/%":
                depth = 1
                while depth > 0 and len(s) > 0:
                    tok = get_tok(s)
                    if tok == "/%":
                        depth += 1
                    elif tok == "%/":
                        depth -= 1
            else:
                new_toks.append(tok)
    return token_stack[-1][1]

