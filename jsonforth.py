
import json
import re
from decimal import Decimal
from datetime import datetime
from stdlib import lib as stdlib


class Frame:
    """
    A stack frame of the interpreter.
    """

    def __init__(self, code=None):
        self.code = code or []
        self.vars = {}

class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, code=None, logging=True):
        self.stack = []
        self.framestack = [Frame(code)]
        self.logging = logging
        self.depth = 0

    @property
    def code(self):
        return self.framestack[-1].code

    @property
    def vars(self):
        return self.framestack[-1].vars

    def __str__(self):
        return str(self.stack)

    def prettyprint(self):
        tabs = ""
        tabs2 = tabs + "  "
        framestack_msg = ""
        for frame in self.framestack:
            framestack_msg += tabs2 + "code: {}\n".format(frame.code)
            framestack_msg += tabs2 + "vars: {}\n".format(frame.vars)
        return (
            tabs + "stack: {}\n".format(self.stack) +
            tabs + "framestack:\n" +
            framestack_msg
        )

    def __repr__(self):
        return self.prettyprint()

    def call(self, f):
        self.framestack.append(Frame(f.copy()))
        self.depth += 1

    def getvar(self, key):
        for frame in reversed(self.framestack):
            try:
                value = frame.vars[key]
                break
            except KeyError:
                pass
        else:
            try:
                value = stdlib[key]
            except KeyError:
                raise
        return value

    def log(self, x):
        if self.logging:
            print("  " * self.depth + str(x))



def run(*x, **kwargs):
    x = list(x)
    return eval_state(State(x, **kwargs))

def run_code(x, **kwargs):
    return eval_state(State(x, **kwargs))

def repl():
    state = State()
    loop = True
    print("  Welcome to JSONFORTH! Enter \"bye\" to end session, or enter valid JSON.")
    while loop:
        cmd = input("JSONFORTH> ")
        if cmd == "bye":
            loop = False
        else:
            cmd_json = parse(cmd)
            state.framestack[0].code = cmd_json
            state = eval_state(state)
            print(state)

def is_string_literal(tok):
    # DETECTING STRING LITERALS WITH REGEXES? GOOD IDEA
    return len(tok) >=2 and tok[0] in ["'", "\""] and tok[-1] == tok[0]

def get_tok(s, depth=0):
    tok = s.pop(0)[0]
    return tok

def parse(s):
    # TOKENIZER IMPLEMENTED WITH SINGLE REGEX! HIGH FIVES ALL ROUND
    s = re.findall(r"(([\'\"]).*?\2|\S+|\s+)", s)
    token_stack = [(list, [])]
    while len(s) > 0:
        tok = get_tok(s)
        if not tok.isspace():
            new_toks = token_stack[-1][1]
            print(": {}".format(tok))
            if tok == "[":
                token_stack.append((list, []))
            elif tok == "]":
                T, new_tok = token_stack.pop()
                new_toks = token_stack[-1][1]
                assert(T == list)
                new_toks.append(new_tok)
            elif tok == "{":
                token_stack.append((dict, []))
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
            elif is_string_literal(tok):
                new_toks.append("$"+tok[1:-1])
            elif tok.isdigit() or tok[0] == "-" and tok[1:].isdigit():
                new_toks.append(int(tok))
            elif tok == ":":
                pass
            elif tok == "#":
                while "\n" not in tok and len(s) > 0:
                    tok = get_tok(s)
            else:
                new_toks.append(tok)
    return token_stack[-1][1]


class Op:
    """
    """

    def __init__(self, name, body):
        self.name = name
        self.body = body

    def __str__(self):
        return "{}".format(self.name)

    def __repr__(self):
        return "Op({})".format(self.name)

# dictionary from op names to Ops
ops = {}



def test():
    state0 = State([1, 2, '+', [3, 4, '+']])
    return eval_state(state0)


def isname(x):
    return (
        (x[0] == "_" or x[0].isalpha()) and
        all([c == "_" or c.isalnum() for c in x[1:]])
    )


def eval_state(state):
    while len(state.code) > 0:
        item = state.code.pop(0)
        state.log("EVAL: {} ".format(item))
        if item is None:
            # null
            state.stack.append(item)
        elif item is True:
            # true
            state.stack.append(item)
        elif item is False:
            # false
            state.stack.append(item)
        elif isinstance(item, list):
            # []
            state.stack.append(item)
        elif isinstance(item, dict):
            # {}
            state.stack.append(item)
        elif isinstance(item, int):
            # 0
            state.stack.append(item)
        elif isinstance(item, str):
            if item[0] == "#":
                # "#"
                pass
            elif item == ".s":
                # ".s"
                state.log("-STACK: {}".format(state.stack))
                state.log("-VARS: {}".format(state.vars))
            elif item == "=" or item == ":=":
                # "="
                # ":="
                keys = state.code.pop(0)
                if isinstance(keys, list):
                    nkeys = len(keys)
                    assert(len(state.stack) >= nkeys)
                    values = state.stack[-nkeys:]
                    state.stack = state.stack[:-nkeys]
                    items = zip(keys, values)
                elif isinstance(keys, dict):
                    items = keys.items()
                elif isinstance(keys, str):
                    key = keys
                    value = state.stack.pop()
                    items = [(key, value)]
                else:
                    raise ValueError
                vars = state.vars
                if item == ":=":
                    vars = state.framestack[0].vars
                for key, value in items:
                    if key[0] == ".":
                        # "= .x"
                        obj = state.stack.pop()
                        obj[key] = value
                        state.stack.append(obj)
                    else:
                        state.vars[key] = value
                        state.log("{} = {}".format(key, value))
            elif item == "?":
                # "?"
                f = state.stack.pop()
                y = state.stack.pop()
                x = state.stack.pop()
                assert(isinstance(f, bool))
                if f:
                    state.stack.append(x)
                else:
                    state.stack.append(y)
            elif item == "??":
                # "??"
                f = state.stack.pop()
                b = state.stack.pop()
                a = state.stack.pop()
                assert(isinstance(f, bool))
                if f:
                    state.call(a)
                else:
                    state.call(b)
            elif item[0] == "$":
                # "$x"
                state.stack.append(item[1:])
            elif item == "@isnil":
                # "@isnil"
                xs = state.stack.pop()
                assert(isinstance(xs, list))
                state.stack.append(len(xs)==0)
            elif item == "@notnil":
                # "@notnil"
                xs = state.stack.pop()
                assert(isinstance(xs, list))
                state.stack.append(len(xs)>0)
            elif item == "@head":
                # "@head"
                xs = state.stack.pop()
                assert(isinstance(xs, list))
                assert(len(xs)>0)
                head = xs[0]
                state.stack.append(head)
            elif item == "@tail":
                # "@tail"
                xs = state.stack.pop()
                assert(isinstance(xs, list))
                assert(len(xs)>0)
                tail = xs[1:]
                state.stack.append(tail)
            elif item == "@cons":
                # "@cons"
                tail = state.stack.pop()
                head = state.stack.pop()
                assert(isinstance(tail, list))
                state.stack.append([head] + tail)
            elif item == "@":
                # "@"
                f = state.stack.pop()
                state.call(f)
            elif item == "@@":
                # "@@"
                f = state.stack.pop()
                state.stack.append(f)
                state.call(f)
            elif item[:2] == "@@":
                # "@@x"
                f = state.getvar(item)
                state.stack.append(f)
                state.call(f)
            elif item[:1] == "@":
                # "@x"
                f = state.getvar(item)
                state.call(f)
            elif isname(item):
                # "x"
                x = state.getvar(item)
                state.stack.append(x)
                state.log("{}".format(x))
            elif item == "[]":
                # "[]"
                x = state.stack.pop()
                f = state.stack.pop()
                state.stack.append(f[x])
            elif item == "[]=":
                # "[]="
                y = state.stack.pop()
                x = state.stack.pop()
                f = state.stack.pop().copy()
                f[x] = y
                state.stack.append(f)
            elif item[0] == ".":
                # ".x"
                obj = state.stack.pop()
                x = obj[item]
                state.stack.append(x)
            elif item[0] == "..":
                # "..x"
                obj = state.stack.pop()
                state.stack.append(obj)
                f = obj[item]
                state.call(f)
            else:
                # "+"
                assert(len(state.stack) > 0)
                obj = state.stack[-1]
                if isinstance(obj, dict):
                    state.call(obj[item])
                else:
                    op = ops[item]
                    state = op.body(state)
                state.log("{}".format(state.stack[-1]))
        else:
            raise ValueError("Type {} of value {} not supported".format(type(item), item))
        while len(state.code) == 0 and len(state.framestack) > 1:
            state.framestack.pop()
            state.depth -= 1
            state.log("RET: {}".format(state.code))
    return state



# OPS:

def mk_op(op_name):
    def decorator(op_body):
        ops[op_name] = Op(op_name, op_body)
        return op_body
    return decorator

def mk_n_op(n_op_name, n):
    def decorator(n_op_body):
        @mk_op(n_op_name)
        def op_body(state):
            #args = state.stack[-n:]
            #state.stack = state.stack[:-n]
            args = []
            for _ in range(n):
                args.append(state.stack.pop())
            args.reverse()
            state.stack.append(n_op_body(*args))
            return state
        return op_body
    return decorator

def mk_unop(op_name):
    return mk_n_op(op_name, 1)

def mk_binop(op_name):
    return mk_n_op(op_name, 2)

def mk_trinop(op_name):
    return mk_n_op(op_name, 3)

@mk_unop('--')
def op_not(x): return -x
@mk_unop('!')
def op_not(x): return not x
@mk_binop('==')
def op_eq(x, y): return x==y
@mk_binop('!=')
def op_neq(x, y): return x!=y
@mk_binop('<')
def op_lt(x, y): return x<y
@mk_binop('<=')
def op_le(x, y): return x<=y
@mk_binop('>')
def op_gt(x, y): return x>y
@mk_binop('>=')
def op_ge(x, y): return x>=y
@mk_binop('&')
def op_ge(x, y): return x&y
@mk_binop('|')
def op_ge(x, y): return x|y
@mk_binop('&&')
def op_ge(x, y): return x and y
@mk_binop('||')
def op_ge(x, y): return x or y
@mk_binop('+')
def op_add(x, y): return x+y
@mk_binop('-')
def op_sub(x, y): return x-y
@mk_binop('*')
def op_mul(x, y): return x*y
@mk_binop('/')
def op_div(x, y): return x/y
@mk_binop('++')
def op_add(x, y): return x+y



