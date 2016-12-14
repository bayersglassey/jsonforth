
from jsonforth import run, Stack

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
            0 1 -1 null true false [] {} [ ] { }
        """, Stack(
            0, 1, -1, None, True, False, [], {}, [], {}
        )),
        Test("Arithmetic & Expressions", True,
        """
            4 --
            1 2 +     1 2 -     -1 -2 +
            2 3 *     6 3 /      1 -1 *
            true !
            true false &     true false |
            2 1 <     2 1 >=
            1 1 ==    1 2 ==     1 2 ==     1 2 !=
        """, Stack(
            -4,
            3, -1, -3,
            6,  2, -1,
            False,
            False, True,
            False, True,
            True, False, False, True,
        )),
        Test("Basic functions", False,
        """
            [ .. [f] -> [f] f ]; [call] ->
            [ _ pop; h t -> h ]; [head] ->
            [ _ pop; h t -> t ]; [tail] ->

            [ xs [f] [map] ->

                xs nil?
                [ [] ]
                [ xs head f   xs tail [f] [map] call   push ]
                if

                xs ?:
                    [ (x ..xs) -> ( x f   ..xs [f] [map] call ) ]
                    [ () -> () ]
                ;

            ]; [map] ->

            [1 2 3] [10 *] [map] call

        """, Stack(
            [10, 20, 30]
        )),
        Test("Y combinator", False,
        """
            [ %sq -> f  : f f @ ] -> sq
            [ %Y -> f  :
                [ %sqrt_F -> sqrt_F  :
                    [ %F ..   sqrt_F sq @   f @ ]
                ]
                sq @
            ] -> Y
            [ %fact -> [ n fact ]

                [ 1 ]
                [ n   n 1 - fact @   * ]
                n 1 <= ??

            ] Y @ -> fact
            5 fact @
        """, Stack(
            120
        )),
        Test("Objects", False,
        """
            { ._new [ 0 ] } -> int
            { ._new [ [ ] ] } -> list
            { ._new [ "" ] } -> str
            [ %namedtuple -> [] ] -> namedtuple
        """, Stack(
            
        )),
    ]
    for test in tests:
        skipped_msg = '' if test.enabled else " (SKIPPED)"
        print("*** TEST: {}{}\n".format(test.name, skipped_msg))
        if test.enabled:
            run_test(test, **kwargs)

