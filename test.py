import sys
import airport as a

passed = failed = 0


def check(name, actual, expected):
    global passed, failed
    if actual == expected:
        passed += 1
        print(f"PASS: {name}")
    else:
        failed += 1
        print(f"FAIL: {name}\n  Expected: {expected}\n  Received: {actual}")


ERRORS = [
    (a.InvalidWeightException, 'Invalid luggage weight'),
    (a.OverweightException, 'Luggage exceeds 23 kg'),
    (a.FlightFullException, 'Flight is full'),
    (a.InvalidTicketException, 'Invalid ticket'),
    (a.AlreadyCheckedInException, 'Already checked in'),
    (a.CheckInRequiredException, 'Check-in required'),
    (a.BoardingClosedException, 'Boarding is closed'),
    (a.FlightDepartedException, 'Flight has departed'),
    (a.AlreadyBookedException, 'Ticket already booked'),
    (a.AlreadyBoardedException, 'Already boarded'),
    (a.LuggageRequiredException, 'Luggage check required'),
    (a.BoardingNotClosedException, 'Close boarding first'),
]
STATUS = {cls: code for code, (cls, _) in enumerate(ERRORS, 1)}
STATUS[ValueError] = 13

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


def state(flight):
    return (flight.phase, flight.capacity, {i: vars(p).copy() for i, p in flight.passengers.items()})


def inspect_events(capacity, events):
    # Call the actual methods directly, independent of the student's dispatcher.
    flight = a.Flight(capacity)
    log = []
    for code, pid, weight in events:
        before = state(flight)
        status = 0
        try:
            if code == B:
                flight.book_ticket(pid)
            elif code == I:
                flight.check_in(pid)
            elif code == L:
                flight.check_luggage(pid, weight)
            elif code == P:
                flight.board_passenger(pid)
            elif code == CLOS:
                flight.close_boarding()
            elif code == D:
                flight.departure()
            else:
                flight.handle_event(code, pid, weight)
        except Exception as exc:
            status = STATUS.get(type(exc), 99)
        if status and before != state(flight):
            raise AssertionError("Failed event changed state")
        if code == L and status == 0:
            passenger = flight.passengers[pid]
            assert passenger.luggage_checked and passenger.luggage_weight == weight, "Luggage state not saved"
        log.append((code, pid, status, flight.booked_count(),
                    flight.checked_in_count(), flight.boarded_count(), flight.phase))
    return flight.phase, log


def run(case, callback):
    name, capacity, events, snapshots = case
    expected = [(*e[:2], *snapshot) for e, snapshot in zip(events, snapshots)]
    expected_phase = snapshots[-1][-1] if snapshots else 0
    try:
        if callback:
            log = []
            def listener(*args):
                log.append(args)
            phase = a.run_events(capacity, events, listener)
            # A listener is optional; processing must still work without one.
            no_listener_phase = a.run_events(capacity, events)
            actual = (phase, log, no_listener_phase)
            check(name, actual, (expected_phase, expected, expected_phase))
        else:
            check(name, inspect_events(capacity, events), (expected_phase, expected))
    except Exception as exc:
        check(name, f"{type(exc).__name__}: {exc}", "No unexpected exception")


if __name__ == "__main__":
    print("\nSTAGE 1 - Custom exception messages")
    for cls, message in ERRORS:
        try:
            exc = cls()
            check(cls.__name__, (isinstance(exc, Exception), str(exc)), (True, message))
        except Exception as exc:
            check(cls.__name__, str(exc), message)

    print("\nSTAGE 2 - Flight methods and actual exception types")
    for case in cases:
        run(case, False)

    print("\nSTAGE 3 - Event dispatch, recovery and callback")
    for case in callback_cases:
        run(case, True)

    print(f"\nPassed: {passed}/{passed + failed}\nFailed: {failed}/{passed + failed}")
    sys.exit(1 if failed else 0)
