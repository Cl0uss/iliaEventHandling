#include "airport.hpp"

// TODO 1: Give each custom exception its specified error message.
InvalidWeightException::InvalidWeightException() : runtime_error("TODO") {}
OverweightException::OverweightException() : runtime_error("TODO") {}
FlightFullException::FlightFullException() : runtime_error("TODO") {}
InvalidTicketException::InvalidTicketException() : runtime_error("TODO") {}
AlreadyCheckedInException::AlreadyCheckedInException() : runtime_error("TODO") {}
CheckInRequiredException::CheckInRequiredException() : runtime_error("TODO") {}
BoardingClosedException::BoardingClosedException() : runtime_error("TODO") {}
FlightDepartedException::FlightDepartedException() : runtime_error("TODO") {}
AlreadyBookedException::AlreadyBookedException() : runtime_error("TODO") {}
AlreadyBoardedException::AlreadyBoardedException() : runtime_error("TODO") {}
LuggageRequiredException::LuggageRequiredException() : runtime_error("TODO") {}
BoardingNotClosedException::BoardingNotClosedException() : runtime_error("TODO") {}

// TODO 2: Check flight phase, throwing the correct exception.
void Flight::requireOpen() const {
}

// Provided helper: look up a passenger without inserting a new one.
Passenger& Flight::requirePassenger(int id) {
    auto it = passengers.find(id);
    if (it == passengers.end()) throw InvalidTicketException();
    return it->second;
}

// TODO 3: Validate ID, duplicate booking and capacity, then add passenger.
void Flight::bookTicket(int id) {
}

// TODO 4: Validate the state and register the passenger.
void Flight::checkIn(int id) {
}

// TODO 5: Check state and luggage weight; update the passenger.
void Flight::checkLuggage(int id, int weight) {
}

// TODO 6: Validate all boarding requirements and board the passenger.
void Flight::boardPassenger(int id) {
}

// TODO 7: Change the flight phase, checking all preconditions.
void Flight::closeBoarding() {
}

void Flight::departure() {
}

// TODO 8: Dispatch each event to the matching method.
void Flight::handleEvent(int event, int id, int weight) {
}

// TODO 9: Process all events. Catch the exceptions, notify the listener,
// and return the final phase. A rejected event must not stop the loop.
extern "C" int run_events(int capacity, const int* events, const int* ids,
                          const int* weights, int count, EventListener listener) {
    Flight flight(capacity);
    return flight.getPhase();
}
