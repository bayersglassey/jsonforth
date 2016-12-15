
from jsonforth import run, Stack, Value

class Test:
    def __init__(self, name, enabled, raw, assert_stack):
        self.name = name
        self.enabled = enabled
        self.raw = raw
        self.assert_stack = assert_stack

def run_test(test, **kwargs):
    stack = run(test.raw, **kwargs)
    assert stack == test.assert_stack, "Failed test: {}\nExpected stack: {}\nReturned stack: {}".format(test.name, test.assert_stack, stack)

def run_tests(logging=False, **kwargs):
    kwargs['logging'] = logging
    tests = [
        Test("Basic types", True,
        """
            null true false 0 1 -1 [ ] [] ( ) ()
        """, Stack(
            Value('null', None),
            Value('bool', True), Value('bool', False),
            Value('int', 0), Value('int', 1), Value('int', -1),
            Value('prog', []), Value('prog', []),
            Value('tuple', []), Value('tuple', []),
        )),
        Test("Basic arithmetic", True,
        """
            4 --
            1 2 +     1 2 -     -1 -2 +
            2 3 *     6 3 /      1 -1 *
            true !
            true false &     true false |
            2 1 <     2 1 >=
            1 1 ==    1 2 ==     1 2 ==     1 2 !=
        """, Stack(
            Value('int', -4),
            Value('int',  3), Value('int', -1), Value('int', -3),
            Value('int',  6), Value('int',  2), Value('int', -1),
            Value('bool', False),
            Value('bool', False), Value('bool',  True),
            Value('bool', False), Value('bool',  True),
            Value('bool',  True), Value('bool', False), Value('bool', False), Value('bool',  True),
        )),
        Test("Basic functions", False,
        """
            2 [ 1 + ] apply 10 dup 20 swap 30 drop
        """, Stack(
            Value('int', 3), Value('int', 10), Value('int', 20), Value('int', 10),
        )),
        Test("Basic tuples", False,
        """
            ( 1 ( 2 ) 3 ) ( )
        """, Stack(
            Value('tuple', [1, Value('tuple', 2), 3]), Value('tuple', []),
        )),
        Test("Basic patterns", False,
        """
            10 [ 1 + ] ( 20 ( 30 ) [ dup ] ) ; a [ f ] ( b ( c ) [ g ] ) -> a f f c f b a g
        """, Stack(
            Value('int', 12), Value('int', 31), Value('int', 20), Value('int', 10), Value('int', 10),
        )),
        Test("Tuple patterns", False,
        """
            ( 1 2 3 ) ( 4 5 6 ) ;
            ( x1 x2 ..xs ) ( ys.. y ) -> x1 y x2 ..xs ys..

            ( 7 8 9 ) ;
            ( ..zs.. ) -> ..zs..

        """, Stack(
            Value('int', 1), Value('int', 6), Value('int', 2), Value('int', 3), Value('int', 4), Value('int', 5),
            Value('int', 7), Value('int', 8), Value('int', 9),
        )),
        Test("Basic upvalues", False,
        """
            1; x -> [ x + ] 2 ; [ f ] x -> x f
        """, Stack(
            Value('int', 3),
        )),
        Test("Basic definitions", False,
        """
            x dup = x x;
            x drop = ;
            x y swap = y x;
            x y over = x y x;

            1 2 3 drop over swap dup;

            drop = 4;

            drop

        """, Stack(
            Value('int', 1), Value('int', 1), Value('int', 2), Value('int', 2),
            Value('int', 4),
        )),
        Test("Definitions and matching", False,
        """

            (x ..xs) pop  =  x (..xs);
            (x ..xs) head = x;
            (x ..xs) tail = (..xs);

            (1 2) (); a b ->

            (..xs) nil? =
                (..xs) ?
                    [ () -> true ]
                    [ false ]
                ;
            ;

            a nil? b nil?
            a pop
            a head a tail

        """, Stack(
            Value('bool', False), Value('bool', True),
            Value('tuple', [Value('int', 1), Value('tuple', [Value('int', 2)] )] ),
            Value('tuple', [Value('int', 1), Value('tuple', [Value('int', 2)] )] ),
        )),
        Test("Basic functions 2", False,
        """

            [f] call = [f] f;

            [ (..xs) [f] [map] ->

                (..xs) ?
                    [ (x ..xs) -> ( x f   (..xs) [f] [map] call ) ]
                    [ () -> () ]
                ;

            ]; [map] ->

            (1 2 3) [10 *] [map] call

        """, Stack(
            Value('tuple', [Value('int', 10), Value('int', 20), Value('int', 30)]),
        )),
        Test("Y combinator", False,
        """

            [f] sq = [f] f;

            [f] Y =
                [
                    [sqrt_F] -> [ [sqrt_F] sq f ]
                ]
                sq
            ;

            n fact fact_core =
                n 1 <=
                [ 1 ]
                [ n   n 1 - fact   * ]
                if
            ;

            [fact_core] Y ; [fact] ->

            5 fact @

        """, Stack(
            Value('int', 120),
        )),
        Test("Basic namespaces", False,
        """

        math =
            f = 1;
            g = 2;
        ;

        math => f;

        f math.g

        """, Stack(
            Value('int', 1), Value('int', 2),
        )),
    ]
    for test in tests:
        skipped_msg = '' if test.enabled else " (SKIPPED)"
        print("*** TEST: {}{}\n".format(test.name, skipped_msg))
        if test.enabled:
            run_test(test, **kwargs)

