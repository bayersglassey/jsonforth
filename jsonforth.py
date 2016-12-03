

# TAILCALLS LEAVING VARS??
# Try:  [ 1 2 3 ] [ 10 * ] @map
# ...you end up with live vars.
# Is it because of tailcalls?...
# or just because we never get rid of the frame in repl (as we perhaps should)?..


# data, uncooked words, cooked words.



# parser produces uncooked words.

# namespaces:
#  - namespaces' keys are unqualified and values are uncooked. In the global dict they put qualified keys & cooked values.
#  - in terms of name resolution, namespace names should always come after ...

# interfaces:
#  - there is a typestack (interfstack) which all builtins ensure is synced to the value-stack.
#  - interfaces are dictionaries from '.x' and '+' to words.


import json
from decimal import Decimal
from datetime import datetime
from parser import parse, isname
from stdlib import lib as stdlib


# Value
#  - data
#  - interf: cookedname

# State
#  - stack: list Value
#  - vars: dict cookedname -> Value
#  - frames: list Frame
#  - - words: list cookedword
#  - - vars: list uncookedname
#  - - this: dict uncookedname -> Value ???


class Value:
    """
    """
    def __init__(self, data, interf=None):
        self.data = data
        self.interf = interf
    def __str__(self):
        return "{}{}".format(
            '' if self.interf is None else "({})".format(self.interf),
            self.value,
        )
    def __repr__(self):
        return "Value({}, {})".format(self.value, self.interf)

class Frame:
    """
    A stack frame of the interpreter.
    """

    def __init__(self, words=None):
        self.words = words or []
        self.vars = []
        self.this = None
    def __repr__(self):
        return "Frame({}, {}, {})".format(self.words, self.vars, self.this)

class Var:
    """
    """
    def __init__(self):
        self.valstack = []
    def set(self, val):
        self.valstack[-1] = val
    def push(self, val):
        self.valstack.append(val)
    def pop(self):
        return self.valstack.pop()



class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, words=None, logging=True):
        self.stack = []
        self.vars = {}
        self.frames = [Frame(words)]
        self.logging = logging
        self.depth = 0

        # !!!
        self.namespace = {
            'std': stdlib,
        }
        for key in stdlib:
            self.namespace[key] = ":stdlib:"+key

    @property
    def curframe(self):
        return self.frames[-1]

    def __str__(self):
        return (
            "vars = {}\n".format(self.vars) +
            "stack = {}".format(self.stack)
        )

    def prettyprint(self):
        tabs = ""
        tabs2 = tabs + "  "
        frames_msg = ""
        for frame in self.frames:
            frames_msg += tabs2 + "words: {}\n".format(frame.words)
            frames_msg += tabs2 + "vars: {}\n".format(frame.vars)
        return (
            tabs + "stack: {}\n".format(self.stack) +
            tabs + "frames:\n" +
            frames_msg
        )

    def __repr__(self):
        return self.prettyprint()

    step = eval_state

    def call(self, f):
        f = f.copy()
        if len(self.curframe.words) == 0:
            self.log("TAILCALL: {}".format(f))
            self.curframe.words=f
        else:
            self.frames.append(Frame(f))
            self.depth += 1

    def framepop(self):
        for key in self.curframe.vars:
            self.vars[key].pop()
            if len(self.vars[key]) == 0:
                del self.vars[key]
        self.frames.pop()

    def ret(self):
        self.framepop()
        self.depth -= 1
        self.log("RET: {}".format(self.curframe.words))
        self.log("stack = {}".format(self.stack))

    def stack_push(self, val):
        self.stack.append(val)

    def stack_pop(self):
        return self.stack.pop()

    def getvar(self, key):
        if key in self.vars:
            return self.vars[key][-1]
        elif key in stdlib:
            return stdlib[key]
        else:
            raise NameError

    def setvar(self, key, value):
        if key in self.curframe.vars:
            self.vars[key].set(value)
        else:
            self.curframe.vars.append(key)
            self.vars.setdefault(key, [])
            self.vars[key].push(value)

    def log(self, x):
        if self.logging:
            print("  " * self.depth + str(x))


def test():
    words = parse("[ 1 2 3 ] [ 10 * ] @")
    state = State(words, logging=False)
    state.step()
    assert(state.stack == [])

def run(*x, **kwargs):
    x = list(x)
    return State(x, **kwargs).step()

def run_words(x, **kwargs):
    return State(x, **kwargs).step()

def repl():
    state = State()
    loop = True
    print("  Welcome to JSONFORTH! Enter \"bye\" to end session, or enter valid JSON.")
    while loop:
        raw = input("JSONFORTH> ")
        if raw == "bye":
            loop = False
        else:
            words = parse(raw)
            state.frames[0].words = words
            state.step()
            print(state)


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



def eval_state(state):
    while len(state.curframe.words) > 0:
        word = state.curframe.words.pop(0)
        state.log("EVAL: {} ".format(word))
        if word is None:
            # null
            state.stack_push(word)
        elif word is True:
            # true
            state.stack_push(word)
        elif word is False:
            # false
            state.stack_push(word)
        elif isinstance(word, list):
            # []
            state.stack_push(word)
        elif isinstance(word, dict):
            # {}
            state.stack_push(word)
        elif isinstance(word, int):
            # 0
            state.stack_push(word)
        elif isinstance(word, str):
            if word[0] == "#":
                # "#"
                pass
            elif word == ".s":
                # ".s"
                state.log("stack = {}".format(state.stack))
                state.log("vars = {}".format(state.vars))
            elif word == "=":
                # "="
                keys = state.curframe.words.pop(0)
                if isinstance(keys, list):
                    nkeys = len(keys)
                    assert(len(state.stack) >= nkeys)
                    values = state.stack[-nkeys:]
                    state.stack = state.stack[:-nkeys]
                    words = zip(keys, values)
                elif isinstance(keys, dict):
                    words = keys.words()
                elif isinstance(keys, str):
                    key = keys
                    value = state.stack_pop()
                    words = [(key, value)]
                else:
                    raise ValueError
                for key, value in words:
                    if key[0] == ".":
                        # "= .x"
                        obj = state.stack_pop()
                        obj[key] = value
                        state.stack_push(obj)
                    else:
                        state.setvar(key, value)
                    state.log("{} = {}".format(key, value))
            elif word == "?":
                # "?"
                f = state.stack_pop()
                y = state.stack_pop()
                x = state.stack_pop()
                assert(isinstance(f, bool))
                if f:
                    state.stack_push(x)
                else:
                    state.stack_push(y)
            elif word == "??":
                # "??"
                f = state.stack_pop()
                b = state.stack_pop()
                a = state.stack_pop()
                assert(isinstance(f, bool))
                if f:
                    state.call(a)
                else:
                    state.call(b)
            elif word[0] == "$":
                # "$x"
                state.stack_push(word[1:])
            elif word == "@":
                # "@"
                f = state.stack_pop()
                state.call(f)
            elif word == "@@":
                # "@@"
                f = state.stack_pop()
                state.stack_push(f)
                state.call(f)
            elif word[:2] == "@@":
                # "@@x"
                f = state.getvar(word)
                state.stack_push(f)
                state.call(f)
            elif word[:1] == "@":
                try:
                    f = state.getvar(word)
                except NameError:
                    # builtins
                    op = ops[word]
                    op.body(state)
                else:
                    # "@x"
                    state.call(f)
            elif isname(word):
                # "x"
                x = state.getvar(word)
                state.stack_push(x)
            elif word[0] == ".":
                # ".x"
                obj = state.stack_pop()
                x = obj[word]
                state.stack_push(x)
            elif word[0] == "..":
                # "..x"
                obj = state.stack_pop()
                state.stack_push(obj)
                f = obj[word]
                state.call(f)
            else:
                # "+"
                assert(len(state.stack) > 0)
                obj = state.stack[-1]
                if isinstance(obj, dict):
                    state.call(obj[word])
                else:
                    op = ops[word]
                    op.body(state)
        else:
            raise ValueError("Type {} of value {} not supported".format(type(word), word))

        state.log("stack = {} ".format(state.stack))

        #if len(state.stack) > 0:
        #    state.log("tos = {} ".format(state.stack[-1]))
        #else:
        #    state.log("<empty stack>")

        while len(state.curframe.words) == 0 and len(state.frames) > 1:
            state.ret()
    return state



# OPS:

def mk_op(op_name):
    def decorator(op_body):
        ops[op_name] = Op(op_name, op_body)
        return op_body
    return decorator

@mk_op("@nil")
def op_nil(state):
    # "@nil"
    xs = state.stack_pop()
    assert(isinstance(xs, list))
    state.stack_push(len(xs)==0)

@mk_op("@pop")
def op_pop(state):
    # "@pop"
    xs = state.stack_pop()
    assert(isinstance(xs, list))
    assert(len(xs)>0)
    head = xs[0]
    tail = xs[1:]
    state.stack_push(head)
    state.stack_push(tail)

@mk_op("@push")
def op_push(state):
    # "@push"
    tail = state.stack_pop()
    head = state.stack_pop()
    assert(isinstance(tail, list))
    state.stack_push([head] + tail)

@mk_op("@get")
def op_get(state):
    # "@get"
    x = state.stack_pop()
    f = state.stack_pop()
    state.stack_push(f[x])

@mk_op("@set")
def op_set(state):
    # "@set"
    y = state.stack_pop()
    x = state.stack_pop()
    f = state.stack_pop().copy()
    f[x] = y
    state.stack_push(f)


# ARITH / LOGIC OPS:

def mk_n_op(n_op_name, n):
    def decorator(n_op_body):
        @mk_op(n_op_name)
        def op_body(state):
            #args = state.stack[-n:]
            #state.stack = state.stack[:-n]
            args = []
            for _ in range(n):
                args.append(state.stack_pop())
            args.reverse()
            state.stack_push(n_op_body(*args))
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



