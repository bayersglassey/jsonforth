
import json
from decimal import Decimal
from datetime import datetime

class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(self, code=None, stack=None, vars=None):
        self.code = code or []
        self.stack = stack or []
        self.vars = vars or {}
        self.retstack = []
        self.depth = 0

    def tabs(self):
        return "  " * self.depth

    def __str__(self):
        return str(self.stack)

    def __repr__(self):
        return (
            "code: {}\n"
            "stack: {}\n"
            "vars: {}\n"
            "retstack: {}".format(
                self.code,
                self.stack,
                self.vars,
                self.retstack,
            )
        )


class Str(str): pass
class List(list): pass
class Dict(dict): pass


def run(x):
    return eval_state(State(x))


class Op:
    """
    """

    def __init__(self, name, body):
        self.name = name
        self.body = body

    def __str__(self):
        return "`{}".format(self.name)

    def __repr__(self):
        return "Op({})".format(self.name)

# dictionary from op names to Ops
ops = {}



test_code = [
    [4, '<<'], 'f=',
    [1, 2, 3],
    'f', '@',
]

def test():
    state0 = State(test_code)
    return eval_state(state0)




# INTERPRETER:

def expand_vars(obj, state, bound_vars=None):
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
            item = expand_vars(item, state)
            state.stack.append(item)
        elif isinstance(item, dict):
            # {}
            state.stack.append(item)
        elif isinstance(item, int):
            # 0
            state.stack.append(item)
        elif isinstance(item, str):
            if item[0] == ":":
                # ":"
                state.stack.append(item[1:])
            elif item[0].isdigit():
                # "0"
                state.stack.append(Decimal(item))
            elif item[0] == "#":
                # "#"
            elif item == ">>":
                # ">>"
                f = state.stack.pop()
                state.stack.append(f.pop())
            elif item == "<<":
                # "<<"
                x = state.stack.pop()
                f = state.stack.pop()
                f.append(x)
                state.stack.append(f)
            elif item == "=":
                # "="
                f = state.stack.pop()
                if isinstance(f, dict):
                    state.vars.update(f)
                elif isinstance(f, list):
                    state.stack += f
                else:
                    raise ValueError()
            elif item == "@":
                # "@"
                f = state.stack.pop()
                state.retstack.append((state.code, state.vars))
                state.code = f
                state.depth += 1
            elif item[0] == "_" or item[0].isalpha():
                if item[-1] == "=":
                    # "x="
                    state.vars[item[:-1]] = state.stack.pop()
                else:
                    # "x"
                    state.stack.append(state.vars[item])
            elif item[0] == "[":
                assign = item[-1] == "="
                if assign:
                    item = item[1:-2]
                else:
                    item = item[1:-1]
                if item == "":
                    item = state.stack.pop()
                elif item[0] == "-" or item[0].isdigit():
                    item = int(item)
                if assign:
                    # "[]="
                    # "[0]="
                    # "[x]="
                    val = state.stack.pop()
                    state.stack[-1][item] = val
                else:
                    # "[]"
                    # "[0]"
                    # "[x]"
                    obj = state.stack.pop()
                    state.stack.append(obj[item])
            elif item[0] == ".":
                item = item[1:]
                # ".x"
                obj = state.stack.pop()
                state.stack.append(getattr(obj, item))
            else:
                # "+"
                op = ops[item]
                state = op.body(state)
        else:
            raise ValueError("Type {} of value {} not supported".format(type(item), item))
        if len(state.code) == 0 and len(state.retstack) > 0:
            state.code, state.vars = state.retstack.pop()
            state.depth -= 1
            print(state.tabs() + " RET: {}".format(state.code))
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




