from parser import isname
from ops import ops, arith_ops

def state_step(state):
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
            state.log(" RAW: {}".format(word))
            compiled_word = state.compile(word)
            state.log(" COOKED: {}".format(compiled_word))
            state.stack_push(compiled_word)
        elif isinstance(word, dict):
            # {}
            compiled_word = state.compile(word)
            state.stack_push(compiled_word)
        elif isinstance(word, int):
            # 0
            state.stack_push(word)
        elif isinstance(word, str):
            if word[0] == "%":
                # "%comment"
                pass
            elif word == ".s":
                # ".s"
                state.log(state, force_logging=True)
            elif word == "->":
                # "->"
                keys = state.curframe.words.pop(0)
                if isinstance(keys, list):
                    nkeys = len(keys)
                    assert len(state.stack) >= nkeys, "{}, {}".format(len(state.stack), nkeys)
                    values = state.stack.pop(nkeys)
                    words = zip(keys, values)
                elif isinstance(keys, dict):
                    words = keys.items()
                elif isinstance(keys, str):
                    key = keys
                    value = state.stack_pop()
                    words = [(key, value)]
                else:
                    raise ValueError("'->' expected a list, dict, or str. Got {}: {}".format(type(keys), keys))
                for key, value in words:
                    state.setvar(key, value)
                    state.log("{} = {}".format(key, value))
            elif word == "?":
                # "?"
                cond = state.stack_pop()
                y = state.stack_pop()
                x = state.stack_pop()
                assert isinstance(cond, bool), "{}, {}".format(type(cond), cond)
                if cond:
                    state.stack_push(x)
                else:
                    state.stack_push(y)
            elif word == "??":
                # "??"
                cond = state.stack_pop()
                b = state.stack_pop()
                a = state.stack_pop()
                assert isinstance(cond, bool), "{}, {}".format(type(cond), cond)
                if cond:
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
            elif word == "#expr":
                # "#expr"
                f = state.curframe.words.pop(0)
                state.call(f, expr=True)
            elif word[0] == "@":
                assert isname(word[1:]), "{}".format(word[1:])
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
                assert isname(word[1:]), "{}".format(word[1:])
                obj = state.stack_pop()
                state.stack_push(obj)
                f = obj[word]
                state.call(f)
            else:
                # "+"
                obj = state.stack_get()
                if isinstance(obj, dict):
                    state.call(obj[word])
                else:
                    op = arith_ops[word]
                    op.body(state)
        else:
            raise ValueError("Type {} of value {} not supported".format(type(word), word))

        state.log("stack: {}".format(state.stack))

        #if len(state.stack) > 0:
        #    state.log("tos = {} ".format(state.stack[-1]))
        #else:
        #    state.log("<empty stack>")

        while len(state.curframe.words) == 0 and len(state.frames) > 1:
            state.ret()

