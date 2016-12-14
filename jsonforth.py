

# TAILCALLS LEAVING VARS??
# Try:  [ 1 2 3 ] [ 10 * ] @map
# ...you end up with live vars.
# Is it because of tailcalls?...
# or just because we never get rid of the frame in repl (as we perhaps should)?..


# data, uncooked words, cooked words.
# data, code, programs.
# parser produces code.


# Right now we have "expr"s, but that should be replaced with tuples. Can the same code be used?..
# frame.expr is a bool. It's only used by call() and ret().



# namespaces:
#  - namespaces' keys are unqualified and values are uncooked. In the global dict they put qualified keys & cooked values.
#  - in terms of name resolution, namespace names should always come after ...

# interfaces:
#  dicts are the only things with interfaces. Keys '.x' are methods. Keys '^x' are data.
#  '.__interf' can be used to store methods elsewhere. (Yes, like a prototype).
#  When a method is called, that stack frame gets "this" set to the object.
#  Words ^x and = ^x use frame.this. Word '^' pushes this onto stack.


import json
from copy import copy
from decimal import Decimal
from datetime import datetime
from parser import parse, isname
from stdlib import stdlib
from state_step import state_step
from ops import ops, arith_ops

# State
#  - vars: dict cookedname -> Var
#  - - valstack: list Value
#  - frames: list Frame
#  - - expr: bool
#  - - stack: Stack: list Value
#  - - words: list cookedword
#  - - localvars: list uncookedname

# Value
#  - type: string
#  - data: any


class Word:
    """
    """
    pass

class Value:
    """
    """
    def __init__(self, type, data=None):
        self.type = type
        self.data = data
    def __str__(self):
        return "({}){}".format(self.type, self.data)
    def __repr__(self):
        return "({}){}".format(repr(self.type), repr(self.data))
    def copy(self):
        return Value(copy(self.type), copy(self.data))
    def callable(self):
        return self.type == "program"

class Stack(list):
    """
    """
    def __init__(stack, *args, **kwargs):
        super().__init__(args)
    def __str__(stack):
        msg = ""
        first = True
        for x in stack:
            if first:
                first = False
            else:
                msg += " "
            msg += str(x)
        return msg
    def __repr__(stack):
        return "Stack({})".format(stack)
    def pop(stack, n=None):
        if n is None:
            return super().pop()
        else:
            vals = []
            for _ in range(n):
                vals.insert(0, super().pop())
            return vals
    def push(stack, *vals):
        for val in vals:
            super().append(val)

class Frame:
    """
    A stack frame of the interpreter.
    """

    def __init__(frame, words=None, stack=None, expr=False):
        frame.stack = Stack() if stack is None else stack
        frame.words = words or []
        frame.localvars = []
        frame.expr = expr
    def __repr__(frame):
        return "Frame({}, {})".format(frame.words, frame.localvars)

class Var:
    """
    """
    def __init__(var):
        var.valstack = []
    def __str__(var):
        return "{}".format(var.get())
    def __repr__(var):
        return "Var({})".format(str(var))
    def set(var, val):
        var.valstack[-1] = val
    def get(var):
        return var.valstack[-1]
    def push(var, val):
        var.valstack.append(val)
    def pop(var):
        return var.valstack.pop()
    def is_empty(var):
        return len(var.valstack) == 0



class State:
    """
    A state of the interpreter.

    The stack can store non-JSON values, but they should be quickly
    convertable back to JSON. For instance, "12.3" becomes a Decimal,
    which can be easily converted back to a string as needed.
    """

    def __init__(state, words=None, logging=True):
        state.vars = {}
        state.frames = [Frame(words)]
        state.logging = logging
        state.depth = 0

        # !!!
        state.namespace = {
            'std': stdlib,
        }
        for key in stdlib:
            state.namespace[key] = ":stdlib:"+key

    @property
    def curframe(state):
        return state.frames[-1]

    @property
    def stack(state):
        return state.curframe.stack

    def __str__(state):
        return (
            "vars: {}\n".format(str(state.vars)) +
            "stack: {}".format(str(state.stack))
        )

    def prettyprint(state):
        tabs = ""
        tabs2 = tabs + "  "
        frames_msg = ""
        for frame in state.frames:
            frames_msg += tabs2 + "words: {}\n".format(frame.words)
            frames_msg += tabs2 + "localvars: {}\n".format(frame.localvars)
        return (
            tabs + "stack: {}\n".format(state.stack) +
            tabs + "frames:\n" +
            frames_msg
        )

    def __repr__(state):
        return state.prettyprint()

    step = state_step

    def call(state, f, expr=False):
        assert(f.callable())
        program = copy(f.data)
        if expr:
            new_frame = Frame(program, expr=True)
            state.frames.append(new_frame)
            state.depth += 1
        else:
            if len(state.curframe.words) == 0:
                state.log("TAILCALL: {}".format(program))
                state.curframe.words=program
            else:
                new_frame = Frame(program, state.stack)
                state.frames.append(new_frame)
                state.depth += 1

    def framepop(state):
        for key in state.curframe.localvars:
            state.vars[key].pop()
            if state.vars[key].is_empty():
                del state.vars[key]
        state.frames.pop()

    def ret(state):
        # !!!
        expr = state.curframe.expr
        expr_msg = " EXPR" if expr else ''
        old_stack = state.stack
        state.framepop()
        if expr:
            # state.stack.extend(old_stack)
            state.stack.push(Value("tuple", list(old_stack)))
        state.depth -= 1
        state.log("RET{}: {}".format(expr_msg, state.curframe.words))
        state.log("stack = {}".format(state.stack))

    def stack_push(state, val):
        state.stack.append(val)

    def stack_pop(state):
        return state.stack.pop()

    def stack_get(state):
        return state.stack[-1]

    def stack_set(state, val):
        state.stack[-1] = val

    def getvar(state, key):
        if key in state.vars:
            return state.vars[key].get()
        elif key in stdlib:
            return stdlib[key]
        else:
            raise NameError("Referenced unbound variable '{}'".format(key))

    def setvar(state, key, value):
        if key in state.curframe.localvars:
            state.vars[key].set(value)
        else:
            state.curframe.localvars.append(key)
            state.vars.setdefault(key, Var())
            state.vars[key].push(value)

    def compile(state, raw, bound_vars=None):
        if bound_vars is None:
            bound_vars = set()

        if isinstance(raw, list):
            # []
            cooked = []
            raw = raw.copy()
            while len(raw) > 0:
                raw_item = raw.pop(0)
                if raw_item == "->":
                    # "->"
                    cooked.append(raw_item)
                    keys = raw.pop(0)
                    cooked.append(keys)
                    if isinstance(keys, list):
                        for key in keys:
                            bound_vars.add(key)
                    elif isinstance(keys, dict):
                        for key in keys:
                            bound_vars.add(key)
                    elif isinstance(keys, str):
                        key = keys
                        bound_vars.add(key)
                else:
                    cooked_item = state.compile(raw_item, bound_vars.copy())
                    cooked.append(cooked_item)
        elif isinstance(raw, dict):
            # {}
            cooked = {}
            for raw_key, raw_value in raw.items():
                cooked_key = raw_key
                cooked_value = state.compile(raw_value, bound_vars.copy())
                cooked[cooked_key] = cooked_value
        elif isinstance(raw, str):
            if isname(raw):
                # "x"
                if not raw in bound_vars:
                    cooked = state.getvar(raw)
                else:
                    cooked = raw
            else:
                cooked = raw
        else:
            cooked = raw
        return cooked

    def log(state, x, force_logging=False):
        if force_logging or state.logging:
            print("  " * state.depth + str(x))


def run_words(*x, **kwargs):
    x = list(x)
    state = State(x, **kwargs)
    state.step()
    return state.stack

def run(raw, **kwargs):
    x = parse(raw)
    return run_words(*x, **kwargs)

def repl(**kwargs):
    state = State(**kwargs)
    loop = True
    print("  Welcome to JSONFORTH! Enter \"exit\" to end session, or enter valid JSON.")
    while loop:
        raw = input("JSONFORTH> ")
        if raw == "exit":
            loop = False
        else:
            words = parse(raw)
            state.frames[0].words = words
            state.step()
            print(state)

