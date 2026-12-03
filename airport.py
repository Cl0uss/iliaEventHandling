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
        if self.phase == DEPARTED:
            raise FlightDepartedException()
        if self.phase == CLOSED:
            raise BoardingClosedException()

    # TODO 3: Validate and reserve a seat.
    def book_ticket(self, passenger_id):
        require_open(self)

        if passenger_id <= 0:
	        raise InvalidTicketException()
        if passanger_id in self.passengers:
            raise AlreadyBookedException()
        if booked_count(self) >= self.capacity:
            raise FlightFullException()
				
        self.passengers[passenger_id] = Passenger()

    # TODO 4: Validate and check in the passenger.
    def check_in(self, passenger_id):
        self.require_open()

        passenger = require_passenger(passenger_id)

        if passenger.checked_in:
            raise AlreadyCheckedInException()

        passenger.checked_in = True					

    # TODO 5: Validate and record luggage weight.
    def check_luggage(self, passenger_id, weight):
	    require_open()

	    passenger = require_passenger(passenger_id)
	    if passenger.boarded == True:
	        raise AlreadyBoardedException() 
	    if passenger.checked_in == False:
	        raise CheckInRequiredException() 
	    if passenger.luggage_weight < 0:
	        raise InvalidWeightException() 
	    if passenger.luggage_weight > 23:
	        raise OverWeightException()

	    passenger.luggage_checked = True 
	    passenger.luggage_weight = weight

    # TODO 6: Validate and board the passenger.
    def board_passenger(self, passenger_id):
	    require_open()
        
	    passenger = require_passenger(passenger_id)
	    if passenger.boarded == True:
	        raise AlreadyBoardedException()
	    if passenger.checked_in == False:
	        raise CheckInRequiredException() 
	    if passenger.luggage_checked == False:
	        raise LuggageRequiredException() 
        
	    passenger.boarded = True

    # TODO 7: Implement both flight phase transitions.
    def close_boarding(self):
	    require_open(self)
	    self.phase = CLOSED 

    def departure(self): 
	    if self.phase == DEPARTED:
	        raise FlightDepartedException() 
	    if self.phase == OPEN:
	        raise BoardingNotClosedException() 
	    self.phase = DEPARTED

    # TODO 8: Dispatch each event to its matching method.
    def handle_event(self, event, passenger_id, weight):
	    book_ticket(passenger_id)
	    check_in(passenger_id)
	    check_luggage(passenger_id, weight)
	    board_passenger(passenger_id) 
	    close_boarding() 
	    departure()		


# TODO 9: Process a list of (event, passenger_id, weight) tuples.
# Catch exceptions, call the listener, and return the final phase.
def run_events(capacity, events, listener=None):
    flight = Flight(capacity)
    return flight.phase
