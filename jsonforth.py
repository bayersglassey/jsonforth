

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
#  dicts are the only things with interfaces. Keys '.x' are methods. Keys '^x' are data.
#  '.__interf' can be used to store methods elsewhere. (Yes, like a prototype).
#  When a method is called, that stack frame gets "this" set to the object.
#  Words ^x and = ^x use frame.this. Word '^' pushes this onto stack.


import json
from decimal import Decimal
from datetime import datetime
from parser import parse, isname
from stdlib import stdlib
from state_step import state_step
from ops import ops, arith_ops

# State
#  - stack: list val
#  - vars: dict cookedname -> Var
#  - - valstack: list val
#  - frames: list Frame
#  - - words: list cookedword
#  - - localvars: list uncookedname


class Stack(list):
    """
    """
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
        print("Stack({})".format(repr(super())))

class Frame:
    """
    A stack frame of the interpreter.
    """

    def __init__(frame, words=None):
        frame.words = words or []
        frame.localvars = []
    def __repr__(frame):
        return "Frame({}, {})".format(frame.words, frame.localvars)

class Var:
    """
    """
    def __init__(var):
        var.valstack = []
    def __str__(var):
        return "{}".format(var.get())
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
        state.stack = Stack()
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

    def __str__(state):
        return (
            "vars = {}\n".format(state.vars) +
            "stack = {}".format(state.stack)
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

    def call(state, f):
        f = f.copy()
        if len(state.curframe.words) == 0:
            state.log("TAILCALL: {}".format(f))
            state.curframe.words=f
        else:
            state.frames.append(Frame(f))
            state.depth += 1

    def framepop(state):
        for key in state.curframe.localvars:
            state.vars[key].pop()
            if state.vars[key].is_empty():
                del state.vars[key]
        state.frames.pop()

    def ret(state):
        state.framepop()
        state.depth -= 1
        state.log("RET: {}".format(state.curframe.words))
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
            state.vars[key].get()
        elif key in stdlib:
            return stdlib[key]
        else:
            raise NameError

    def setvar(state, key, value):
        if key in state.curframe.localvars:
            state.vars[key].set(value)
        else:
            state.curframe.localvars.append(key)
            state.vars.setdefault(key, Var())
            state.vars[key].push(value)

    def log(state, x):
        if state.logging:
            print("  " * state.depth + str(x))


def test():
    words = parse("[ 1 2 3 ] [ 10 * ] @")
    state = State(words, logging=False)
    state.step()
    assert(state.stack == "")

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

