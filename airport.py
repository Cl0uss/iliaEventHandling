# Event IDs and flight phases (do not change).
BOOK_TICKET, CHECK_IN, CHECK_LUGGAGE, BOARD_PASSENGER, CLOSE_BOARDING, DEPARTURE = range(1, 7)
OPEN, CLOSED, DEPARTED = range(3)


# TODO 1: Give each custom exception its required default message.
class InvalidWeightException(Exception):
    def __init__(self):
        super().__init__("Invalid luggage weight")


class OverweightException(Exception):
    def __init__(self):
        super().__init__("Luggage exceeds 23 kg")


class FlightFullException(Exception):
    def __init__(self):
        super().__init__("Flight is full")


class InvalidTicketException(Exception):
    def __init__(self):
        super().__init__("Invalid ticket")


class AlreadyCheckedInException(Exception):
    def __init__(self):
        super().__init__("Already checked in")


class CheckInRequiredException(Exception):
    def __init__(self):
        super().__init__("Check-in required")


class BoardingClosedException(Exception):
    def __init__(self):
        super().__init__("Boarding is closed")


class FlightDepartedException(Exception):
    def __init__(self):
        super().__init__("Flight has departed")


class AlreadyBookedException(Exception):
    def __init__(self):
        super().__init__("Ticket already booked")


class AlreadyBoardedException(Exception):
    def __init__(self):
        super().__init__("Already boarded")


class LuggageRequiredException(Exception):
    def __init__(self):
        super().__init__("Luggage check required")


class BoardingNotClosedException(Exception):
    def __init__(self):
        super().__init__("Close boarding first")


class Passenger:
    def __init__(self):
        self.checked_in = False
        self.luggage_checked = False
        self.luggage_weight = 0
        self.boarded = False



class Flight:
    def __init__(self, capacity):
        self.capacity = capacity
        self.phase = OPEN
        self.passengers = {}

    # Provided helpers (do not change).
    def require_passenger(self, passenger_id):
        if passenger_id not in self.passengers:
            raise InvalidTicketException()
        return self.passengers[passenger_id]

    def booked_count(self):
        return len(self.passengers)

    def checked_in_count(self):
        return sum(p.checked_in for p in self.passengers.values())

    def boarded_count(self):
        return sum(p.boarded for p in self.passengers.values())

    # TODO 2: Reject closed or departed flights.
    def require_open(self):
        if self.phase == CLOSED:
            raise BoardingClosedException()
        elif self.phase == DEPARTED:
            raise FlightDepartedException()
    # TODO 3: Validate and reserve a seat. 
    def book_ticket(self, passenger_id):
        self.require_open()
        if passenger_id <= 0:
            raise InvalidTicketException()
        if passenger_id in self.passengers:
            raise AlreadyBookedException()
        if len(self.passengers) >= self.capacity:
            raise FlightFullException()
        
        self.passengers[passenger_id] = Passenger()
        

    # TODO 4: Validate and check in the passenger.
    def check_in(self, passenger_id):
        self.require_open()
        if self.require_passenger(passenger_id).checked_in == True:
            raise AlreadyCheckedInException()
        self.require_passenger(passenger_id).checked_in = True
        
        

# BOOK_TICKET, CHECK_IN, CHECK_LUGGAGE, BOARD_PASSENGER, CLOSE_BOARDING, DEPARTURE = range(1, 7)
#OPEN, CLOSED, DEPARTED = range(3)
#    def __init__(self, capacity):
 #       self.capacity = capacity
#        self.phase = OPEN
  #      self.passengers = {}

    # TODO 5: Validate and record luggage weight.
    def check_luggage(self, passenger_id, weight):
        self.require_open()
        self.require_passenger(passenger_id)
        if self.passengers[passenger_id].boarded == True:
            raise AlreadyBoardedException()
        if self.passengers[passenger_id].checked_in == False:
            raise CheckInRequiredException()
        if weight < 0:
            raise InvalidWeightException()
        if weight > 23:
            raise OverweightException()
        self.passengers[passenger_id].luggage_weight = weight
        self.passengers[passenger_id].luggage_checked = True
        

    # TODO 6: Validate and board the passenger.
    def board_passenger(self, passenger_id):
        self.require_open()

        passenger = self.require_passenger(passenger_id)

        if passenger.boarded:
            raise AlreadyBoardedException()

        if not passenger.checked_in:
            raise CheckInRequiredException()

        if not passenger.luggage_checked:
            raise LuggageRequiredException()

        passenger.boarded = True

    # TODO 7: Implement both flight phase transitions.
    def close_boarding(self):
        self.require_open()
        self.phase = CLOSED


    def departure(self):
        if self.phase == OPEN:
            raise BoardingNotClosedException()
        if self.phase == DEPARTED:
            raise FlightDepartedException()
        
        self.phase = DEPARTED

    # TODO 8: Dispatch each event to its matching method.
    def handle_event(self, event, passenger_id, weight):
        if event == BOOK_TICKET:
            self.book_ticket(passenger_id)
        elif event == CHECK_IN:
            self.check_in(passenger_id)
        elif event == CHECK_LUGGAGE:
            self.check_luggage(passenger_id, weight)
        elif event == BOARD_PASSENGER:
            self.board_passenger(passenger_id)
        elif event == CLOSE_BOARDING:
            self.close_boarding()
        elif event == DEPARTURE:
            self.departure()
        else:
            raise ValueError("Unknown event")


# TODO 9: Process a list of (event, passenger_id, weight) tuples.
# Catch exceptions, call the listener, and return the final phase.
def run_events(capacity, events, listener=None):
    flight = Flight(capacity)
    
    for event, passenger_id, weight in events:
        status = 0
        try:
            flight.handle_event(event, passenger_id, weight)
        except InvalidWeightException:
            status = 1
        except OverweightException:
            status = 2
        except FlightFullException:
            status = 3
        except InvalidTicketException:
            status = 4
        except AlreadyCheckedInException:
            status = 5
        except CheckInRequiredException:
            status = 6
        except BoardingClosedException:
            status = 7
        except FlightDepartedException:
            status = 8
        except AlreadyBookedException:
            status = 9
        except AlreadyBoardedException:
            status = 10
        except LuggageRequiredException:
            status = 11
        except BoardingNotClosedException:
            status = 12
        except ValueError:
            status = 13
        except Exception:
            status = 99
        finally:
            if listener is not None:
                listener(event, passenger_id, status, flight.booked_count(), flight.checked_in_count(), flight.boarded_count(), flight.phase)
        return flight.phase    
    
