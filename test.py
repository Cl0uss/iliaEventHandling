import ctypes as C
from pathlib import Path
import sys

lib = C.CDLL(str(Path(__file__).resolve().with_name('airport.so')))
IntPtr = C.POINTER(C.c_int)
Listener = C.CFUNCTYPE(None, *([C.c_int] * 7))
lib.inspect_events.argtypes = [C.c_int, IntPtr, IntPtr, IntPtr, C.c_int, IntPtr]
lib.inspect_events.restype = C.c_int
lib.run_events.argtypes = [C.c_int, IntPtr, IntPtr, IntPtr, C.c_int, Listener]
lib.run_events.restype = C.c_int
lib.check_message.argtypes = [C.c_int]
lib.check_message.restype = C.c_int

passed = failed = 0


def check(name, actual, expected):
    global passed, failed
    if actual == expected:
        passed += 1
        print(f'PASS: {name}')
    else:
        failed += 1
        print(f'FAIL: {name}\n  Expected: {expected}\n  Received: {actual}')


B, I, L, P, CLOS, D = range(1, 7)


def event(code, id=1, weight=0):
    return code, id, weight


def row(status=0, booked=0, checked=0, boarded=0, phase=0):
    return status, booked, checked, boarded, phase


book = event(B)
checkin = event(I)
luggage = event(L, weight=23)
board = event(P)
close = event(CLOS, 0)
depart = event(D, 0)
r0 = row()
r1 = row(booked=1)
r2 = row(booked=1, checked=1)
r3 = row(booked=1, checked=1, boarded=1)
r4 = row(booked=1, checked=1, boarded=1, phase=1)
r5 = row(booked=1, checked=1, boarded=1, phase=2)

# Each case gives input events and the exact snapshot after every event.
cases = [
    ('book ticket', 2, [book], [r1]),
    ('book second passenger', 2, [book, event(B, 2)], [r1, row(booked=2)]),
    ('invalid passenger ID', 2, [event(B, 0), event(B, -1)], [row(4), row(4)]),
    ('duplicate booking', 2, [book, book], [r1, row(9, 1)]),
    ('full flight', 1, [book, event(B, 2)], [r1, row(3, 1)]),
    ('duplicate before capacity', 1, [book, book], [r1, row(9, 1)]),
    ('check in', 2, [book, checkin], [r1, r2]),
    ('check in without ticket', 2, [checkin], [row(4)]),
    ('duplicate check-in', 2, [book, checkin, checkin], [r1, r2, row(5, 1, 1)]),
    ('luggage without ticket', 2, [luggage], [row(4)]),
    ('luggage before check-in', 2, [book, luggage], [r1, row(6, 1)]),
    ('negative luggage', 2, [book, checkin, event(L, weight=-1)], [r1, r2, row(1, 1, 1)]),
    ('overweight luggage', 2, [book, checkin, event(L, weight=24)], [r1, r2, row(2, 1, 1)]),
    ('23 kg boundary', 2, [book, checkin, luggage, board], [r1, r2, r2, r3]),
    ('zero luggage boundary', 2, [book, checkin, event(L), board], [r1, r2, r2, r3]),
    ('board without ticket', 2, [board], [row(4)]),
    ('board without check-in', 2, [book, board], [r1, row(6, 1)]),
    ('board without luggage check', 2, [book, checkin, board], [r1, r2, row(11, 1, 1)]),
    ('duplicate boarding', 2, [book, checkin, luggage, board, board], [r1, r2, r2, r3, row(10, 1, 1, 1)]),
    ('luggage after boarding', 2, [book, checkin, luggage, board, luggage], [r1, r2, r2, r3, row(10, 1, 1, 1)]),
    ('close boarding twice', 2, [close, close], [row(phase=1), row(7, phase=1)]),
    ('departure before closing', 2, [depart], [row(12)]),
    ('departure after closing', 2, [close, depart, depart], [row(phase=1), row(phase=2), row(8, phase=2)]),
    ('closed and departed precedence', 2, [close, book, checkin, luggage, board, depart, book, checkin, luggage, board, close],
     [row(phase=1)] + [row(7, phase=1)] * 4 + [row(phase=2)] + [row(8, phase=2)] * 5),
]

callback_cases = [
    ('empty queue', 2, [], []),
    ('full passenger journey', 2, [book, checkin, luggage, board, close, depart], [r1, r2, r2, r3, r4, r5]),
    ('recover after overweight', 2, [book, checkin, event(L, weight=25), board, luggage, board],
     [r1, r2, row(2, 1, 1), row(11, 1, 1), r2, r3]),
    ('recover after invalid weight', 2, [book, checkin, event(L, weight=-5), event(L), board], [r1, r2, row(1, 1, 1), r2, r3]),
    ('invalid event recovery', 2, [event(99, 3), book, event(-1, 7), checkin], [row(13), r1, row(13, 1), r2]),
    ('recover after missing ticket', 2, [checkin, book, checkin, luggage, board], [row(4), r1, r2, r2, r3]),
    ('capacity recovery', 1, [book, event(B, 2), checkin, luggage, board], [r1, row(3, 1), r2, r2, r3]),
    ('duplicate events', 2, [book, book, checkin, checkin, luggage, board, board], [r1, row(9, 1), r2, row(5, 1, 1), r2, r3, row(10, 1, 1, 1)]),
    ('departure and late arrival', 2, [depart, close, board, depart, book, depart, event(99)],
     [row(12), row(phase=1), row(7, phase=1), row(phase=2), row(8, phase=2), row(8, phase=2), row(13, phase=2)]),
    ('two passengers independent state', 2, [book, event(B, 2), checkin, event(P, 2), luggage, board, event(I, 2), event(L, 2), event(P, 2)],
     [r1, row(booked=2), row(0, 2, 1), row(6, 2, 1), row(0, 2, 1), row(0, 2, 1, 1), row(0, 2, 2, 1), row(0, 2, 2, 1), row(0, 2, 2, 2)]),
    ('luggage retry preserves valid check', 2, [book, checkin, luggage, event(L, weight=24), board], [r1, r2, r2, row(2, 1, 1), r3]),
    ('new flight independent', 1, [event(B, 7), close, depart], [r1, row(0, 1, phase=1), row(0, 1, phase=2)]),
]


def run(case, callback):
    name, capacity, events, snapshots = case
    n = len(events)
    arrays = [(C.c_int * n)(*(e[k] for e in events)) for k in range(3)]
    expected = [(*e[:2], *snapshot) for e, snapshot in zip(events, snapshots)]
    expected_phase = snapshots[-1][-1] if snapshots else 0
    if callback:
        log = []

        @Listener
        def listener(*args):
            log.append(args)

        phase = lib.run_events(capacity, *arrays, n, listener)
    else:
        out = (C.c_int * (7 * n))()
        phase = lib.inspect_events(capacity, *arrays, n, out)
        log = [tuple(out[7*i:7*i+7]) for i in range(n)]
    check(name, (phase, log), (expected_phase, expected))


print('\nSTAGE 1 - Custom exception messages')
for code in range(1, 13):
    check(f'Exception message {code}', lib.check_message(code), 1)

print('\nSTAGE 2 - Flight methods and actual exception types')
for case in cases:
    run(case, False)

print('\nSTAGE 3 - Event dispatch, recovery and callback')
for case in callback_cases:
    run(case, True)

print(f'\nPassed: {passed}/{passed + failed}\nFailed: {failed}/{passed + failed}')
sys.exit(1 if failed else 0)
