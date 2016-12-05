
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





# dictionaries from op names to Ops
ops = {}
arith_ops = {}

def mk_op(ops, op_name):
    def decorator(op_body):
        ops[op_name] = Op(op_name, op_body)
        return op_body
    return decorator

def mk_n_op(ops, n_op_name, n):
    def decorator(n_op_body):
        @mk_op(ops, n_op_name)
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

def mk_unop(ops, op_name):
    return mk_n_op(ops, op_name, 1)

def mk_binop(ops, op_name):
    return mk_n_op(ops, op_name, 2)

def mk_trinop(ops, op_name):
    return mk_n_op(ops, op_name, 3)




# OPS:

@mk_op(ops, "@nil")
def op_nil(state):
    # "@nil"
    xs = state.stack_pop()
    assert(isinstance(xs, list))
    state.stack_push(len(xs)==0)

@mk_op(ops, "@pop")
def op_pop(state):
    # "@pop"
    xs = state.stack_pop()
    assert(isinstance(xs, list))
    assert(len(xs)>0)
    head = xs[0]
    tail = xs[1:]
    state.stack_push(head)
    state.stack_push(tail)

@mk_op(ops, "@push")
def op_push(state):
    # "@push"
    tail = state.stack_pop().copy()
    head = state.stack_pop()
    assert(isinstance(tail, list))
    state.stack_push(tail.insert(0, head))

@mk_op(ops, "@get")
def op_get(state):
    # "@get"
    x = state.stack_pop()
    f = state.stack_pop()
    state.stack_push(f[x])

@mk_op(ops, "@set")
def op_set(state):
    # "@set"
    y = state.stack_pop()
    x = state.stack_pop()
    f = state.stack_pop().copy()
    f[x] = y
    state.stack_push(f)




# ARITH / LOGIC OPS:

@mk_unop(arith_ops, '--')
def op_not(x): return -x
@mk_unop(arith_ops, '!')
def op_not(x): return not x
@mk_binop(arith_ops, '==')
def op_eq(x, y): return x==y
@mk_binop(arith_ops, '!=')
def op_neq(x, y): return x!=y
@mk_binop(arith_ops, '<')
def op_lt(x, y): return x<y
@mk_binop(arith_ops, '<=')
def op_le(x, y): return x<=y
@mk_binop(arith_ops, '>')
def op_gt(x, y): return x>y
@mk_binop(arith_ops, '>=')
def op_ge(x, y): return x>=y
@mk_binop(arith_ops, '&')
def op_ge(x, y): return x&y
@mk_binop(arith_ops, '|')
def op_ge(x, y): return x|y
@mk_binop(arith_ops, '&&')
def op_ge(x, y): return x and y
@mk_binop(arith_ops, '||')
def op_ge(x, y): return x or y
@mk_binop(arith_ops, '+')
def op_add(x, y): return x+y
@mk_binop(arith_ops, '-')
def op_sub(x, y): return x-y
@mk_binop(arith_ops, '*')
def op_mul(x, y): return x*y
@mk_binop(arith_ops, '/')
def op_div(x, y): return int(x/y)
@mk_binop(arith_ops, '++')
def op_add(x, y): return x+y

