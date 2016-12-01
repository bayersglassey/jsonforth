

# TAILCALLS LEAVING VARS??
# Try:  [ 1 2 3 ] [ 10 * ] @map
# ...you end up with live vars.
# Is it because of tailcalls?...
# or just because we never get rid of the frame in repl (as we perhaps should)?..





import json
import re
from decimal import Decimal
from datetime import datetime
from parser import parse, isname
from stdlib import lib as stdlib

class Frame:
    """
    A stack frame of the interpreter.
    """

    def __init__(self, code=None):
        self.code = code or []
        self.vars = []

class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, code=None, logging=True):
        self.stack = []
        self.vars = {}
        self.framestack = [Frame(code)]
        self.logging = logging
        self.depth = 0

    @property
    def code(self):
        return self.framestack[-1].code

    def __str__(self):
        return (
            "vars = {}\n"
            "stack = {}".format(self.vars, self.stack)
        )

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
        f = f.copy()
        if len(self.framestack[-1].code) == 0:
            self.log("TAILCALL: {}".format(f))
            self.framestack[-1].code=f
        else:
            self.framestack.append(Frame(f))
            self.depth += 1

    def ret(self):
        for key in self.framestack[-1].vars:
            self.vars[key].pop()
            if len(self.vars[key]) == 0:
                del self.vars[key]
        self.framestack.pop()
        self.depth -= 1
        self.log("RET: {}".format(self.code))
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
        if key in self.framestack[-1].vars:
            self.vars[key][-1] = value
        else:
            self.framestack[-1].vars.append(key)
            self.vars.setdefault(key, [])
            self.vars[key].append(value)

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
    while len(state.code) > 0:
        item = state.code.pop(0)
        state.log("EVAL: {} ".format(item))
        if item is None:
            # null
            state.stack_push(item)
        elif item is True:
            # true
            state.stack_push(item)
        elif item is False:
            # false
            state.stack_push(item)
        elif isinstance(item, list):
            # []
            state.stack_push(item)
        elif isinstance(item, dict):
            # {}
            state.stack_push(item)
        elif isinstance(item, int):
            # 0
            state.stack_push(item)
        elif isinstance(item, str):
            if item[0] == "#":
                # "#"
                pass
            elif item == ".s":
                # ".s"
                state.log("stack = {}".format(state.stack))
                state.log("vars = {}".format(state.vars))
            elif item == "=":
                # "="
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
                    value = state.stack_pop()
                    items = [(key, value)]
                else:
                    raise ValueError
                for key, value in items:
                    if key[0] == ".":
                        # "= .x"
                        obj = state.stack_pop()
                        obj[key] = value
                        state.stack_push(obj)
                    else:
                        state.setvar(key, value)
                    state.log("{} = {}".format(key, value))
            elif item == "?":
                # "?"
                f = state.stack_pop()
                y = state.stack_pop()
                x = state.stack_pop()
                assert(isinstance(f, bool))
                if f:
                    state.stack_push(x)
                else:
                    state.stack_push(y)
            elif item == "??":
                # "??"
                f = state.stack_pop()
                b = state.stack_pop()
                a = state.stack_pop()
                assert(isinstance(f, bool))
                if f:
                    state.call(a)
                else:
                    state.call(b)
            elif item[0] == "$":
                # "$x"
                state.stack_push(item[1:])
            elif item == "@nil":
                # "@nil"
                xs = state.stack_pop()
                assert(isinstance(xs, list))
                state.stack_push(len(xs)==0)
            elif item == "@pop":
                # "@pop"
                xs = state.stack_pop()
                assert(isinstance(xs, list))
                assert(len(xs)>0)
                head = xs[0]
                tail = xs[1:]
                state.stack_push(head)
                state.stack_push(tail)
            elif item == "@push":
                # "@push"
                tail = state.stack_pop()
                head = state.stack_pop()
                assert(isinstance(tail, list))
                state.stack_push([head] + tail)
            elif item == "@get":
                # "@get"
                x = state.stack_pop()
                f = state.stack_pop()
                state.stack_push(f[x])
            elif item == "@set":
                # "@set"
                y = state.stack_pop()
                x = state.stack_pop()
                f = state.stack_pop().copy()
                f[x] = y
                state.stack_push(f)
            elif item == "@":
                # "@"
                f = state.stack_pop()
                state.call(f)
            elif item == "@@":
                # "@@"
                f = state.stack_pop()
                state.stack_push(f)
                state.call(f)
            elif item[:2] == "@@":
                # "@@x"
                f = state.getvar(item)
                state.stack_push(f)
                state.call(f)
            elif item[:1] == "@":
                # "@x"
                f = state.getvar(item)
                state.call(f)
            elif isname(item):
                # "x"
                x = state.getvar(item)
                state.stack_push(x)
            elif item[0] == ".":
                # ".x"
                obj = state.stack_pop()
                x = obj[item]
                state.stack_push(x)
            elif item[0] == "..":
                # "..x"
                obj = state.stack_pop()
                state.stack_push(obj)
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
        else:
            raise ValueError("Type {} of value {} not supported".format(type(item), item))

        state.log("stack = {} ".format(state.stack))

        #if len(state.stack) > 0:
        #    state.log("tos = {} ".format(state.stack[-1]))
        #else:
        #    state.log("<empty stack>")

        while len(state.code) == 0 and len(state.framestack) > 1:
            state.ret()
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



