
import json
from decimal import Decimal
from datetime import datetime


# TODO: Figure out good syntax for '->' which makes scoping non-dynamic.
# TODO: Make sure everything's pure. (No mutating stuff other than the state.)

class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, code=None):
        self.code = code or []
        self.stack = []
        self.vars = {}
        self.retstack = []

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


def run(x):
    return eval_state(State(x))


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

def expand_vars(obj, state, bound_vars=None):

    # DOESN'T WORK WITH CURRENT DESIGN OF '->' !!!!

    if bound_vars is None:
        bound_vars = set()
    if isinstance(obj, list):
        new_obj = []
        for item in obj:
            new_obj.append(expand_vars(item, state, bound_vars))
        return new_obj
    elif isinstance(obj, dict):
        new_obj = {}
        for key, item in obj:
            new_obj[key] = expand_vars(item, state, bound_vars)
        return new_obj
    elif isinstance(obj, str) and (obj[0] == "_" or obj[0].isalpha()):
        if obj[-1] == "=":
            # NOT A THING ANYMORE.
            # "x="
            bound_vars.add(obj[:-1])
            return obj
        else:
            # "x"
            if obj not in bound_vars:
                return state.vars[obj]
            else:
                return obj
    else:
        return obj

def is_name(x):
    return x == "_" or x.isalpha()

def call(f, state):
    state.retstack.append((state.code, state.vars))
    state.code = f

def eval_state(state):
    while len(state.code) > 0:
        item = state.code.pop(0)
        print(state.tabs() + ": {} ".format(item))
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
            elif item == ">>":
                # ">>"
                f = state.stack.pop()
                state.stack.append(f.pop())
            elif item == "<<":
                # "<<"
                x = state.stack.pop()
                f = state.stack.pop().copy()
                f.append(x)
                state.stack.append(f)
            elif item == "=":
                # "="
                f = state.stack.pop()
                if isinstance(f, list):
                    state.stack += f
                else:
                    raise ValueError()
            elif item[:1] == "@":
                if is_name(item[1:]):
                    # "@x"
                    f = state.vars[item]
                else:
                    # "@"
                    f = state.stack.pop()
                state = call(f, state)
            elif item[:2] == "@@":
                if is_name(item[2:]):
                    # "@@x"
                    f = state.vars[item]
                else:
                    # "@@"
                    f = state.stack.pop()
                state.stack.append(f)
                state = call(f, state)
            elif item == "%":
                # "%"
                obj = state.stack.pop()
                obj = expand_vars(obj, state)
                state.stack.append(obj)
            elif item == "->":
                # "->"
                keys = state.stack.pop()
                nkeys = len(keys)
                values = state.stack[:nkeys]
                state.stack = state.stack[nkeys:]
                for key, value in zip(keys, values):
                    state.vars[key] = value
            elif item[0] == "_" or item[0].isalpha():
                # "x"
                state.stack.append(state.vars[item])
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
        else:
            raise ValueError("Type {} of value {} not supported".format(type(item), item))
        if len(state.code) == 0 and len(state.retstack) > 0:
            state.code, state.vars = state.retstack.pop()
            print("  RET: {}".format(state.code))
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
@mk_trinop('?')
def op_div(x, y, z): return x if z else y




