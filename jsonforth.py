
import json
from decimal import Decimal
from datetime import datetime


# TODO: Figure out good syntax for '->' which makes scoping non-dynamic.
# POSSIBLY: '=', [ ... ]

# TODO: Make sure everything's pure. (No mutating stuff other than the state.)


# state.code is mutable.
# Therefore call() should be the interface to it, and should only set it to copies.

# state.stack is mutable.


class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, code=None, logging=True):
        self.code = code or []
        self.stack = []
        self.vars = {}
        self.retstack = []
        self.depth = 0
        self.logging = logging

    def __str__(self):
        return str(self.stack)

    def prettyprint(self):
        tabs = ""
        tabs2 = tabs + "  "
        retstack_msg = ""
        for retstate in self.retstack:
            retstack_msg += tabs2 + "code: {}\n".format(retstate[0])
            retstack_msg += tabs2 + "vars: {}\n".format(retstate[1])
        return (
            tabs + "code: {}\n".format(self.code) +
            tabs + "stack: {}\n".format(self.stack) +
            tabs + "vars: {}\n".format(self.vars) +
            tabs + "retstack:\n" +
            retstack_msg
        )

    def __repr__(self):
        return self.prettyprint()

    def log(self, x):
        if self.logging:
            print("  " * self.depth + str(x))




def run(*x, **kwargs):
    x = list(x)
    return eval_state(State(x, **kwargs))

def run_code(x, **kwargs):
    return eval_state(State(x, **kwargs))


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



# INTERPRETER:

def isname(x):
    return (
        (x[0] == "_" or x[0].isalpha()) and
        all([c == "_" or c.isalnum() for c in x[1:]])
    )

def call(f, state):
    state.retstack.append((state.code, state.vars))
    state.code = f.copy()
    state.depth += 1
    return state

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
                state.log("STACK: {}".format(state.stack))
            elif item == "=":
                # "="
                keys = state.code.pop(0)
                nkeys = len(keys)
                values = state.stack[-nkeys:]
                state.stack = state.stack[:-nkeys]
                for key, value in zip(keys, values):
                    state.vars[key] = value
                    state.log("{} = {}".format(key, value))
            elif item == "?":
                # "?"
                f = state.stack.pop()
                b = state.stack.pop()
                a = state.stack.pop()
                assert(isinstance(f, bool))
                if f:
                    state = call(a, state)
                else:
                    state = call(b, state)
            elif item == "@":
                # "@"
                f = state.stack.pop()
                state = call(f, state)
            elif item == "@@":
                # "@@"
                f = state.stack.pop()
                state.stack.append(f)
                state = call(f, state)
            elif item[:1] == "@":
                # "@x"
                # WE WANT TO UPDATE THIS TO USE MODULES ETC
                f = state.vars[item]
                state = call(f, state)
            elif isname(item):
                # "x"
                x = state.vars[item]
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
                f = obj[item]
                state = call(f, state)
            elif item[0] == "..":
                # "..x"
                obj = state.stack.pop()
                state.stack.append(obj)
                f = obj[item]
                state = call(f, state)
            else:
                # "+"
                op = ops[item]
                state = op.body(state)
                state.log("{}".format(state.stack[-1]))
        else:
            raise ValueError("Type {} of value {} not supported".format(type(item), item))
        while len(state.code) == 0 and len(state.retstack) > 0:
            state.code, state.vars = state.retstack.pop()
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



