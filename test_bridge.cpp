#include "airport.hpp"
#include <cstring>

extern "C" int inspect_events(int capacity, const int* events, const int* ids,
                              const int* weights, int count, int* output) {
    Flight flight(capacity);
    for (int i = 0; i < count; ++i) {
        int status = 0;
        try {
            switch (events[i]) {
                case BOOK_TICKET: flight.bookTicket(ids[i]); break;
                case CHECK_IN: flight.checkIn(ids[i]); break;
                case CHECK_LUGGAGE: flight.checkLuggage(ids[i], weights[i]); break;
                case BOARD_PASSENGER: flight.boardPassenger(ids[i]); break;
                case CLOSE_BOARDING: flight.closeBoarding(); break;
                case DEPARTURE: flight.departure(); break;
                default: flight.handleEvent(events[i], ids[i], weights[i]);
            }
        }
        catch (const InvalidWeightException&) { status = 1; }
        catch (const OverweightException&) { status = 2; }
        catch (const FlightFullException&) { status = 3; }
        catch (const InvalidTicketException&) { status = 4; }
        catch (const AlreadyCheckedInException&) { status = 5; }
        catch (const CheckInRequiredException&) { status = 6; }
        catch (const BoardingClosedException&) { status = 7; }
        catch (const FlightDepartedException&) { status = 8; }
        catch (const AlreadyBookedException&) { status = 9; }
        catch (const AlreadyBoardedException&) { status = 10; }
        catch (const LuggageRequiredException&) { status = 11; }
        catch (const BoardingNotClosedException&) { status = 12; }
        catch (const invalid_argument&) { status = 13; }
        catch (...) { status = 99; }
        int* row = output + 7 * i;
        row[0] = events[i]; row[1] = ids[i]; row[2] = status;
        row[3] = flight.bookedCount(); row[4] = flight.checkedInCount();
        row[5] = flight.boardedCount(); row[6] = flight.getPhase();
    }
    return flight.getPhase();
}

// Check that every custom exception has the specified message.
extern "C" int check_message(int code) {
    switch (code) {
        case 1: return strcmp(InvalidWeightException().what(), "Invalid luggage weight") == 0;
        case 2: return strcmp(OverweightException().what(), "Luggage exceeds 23 kg") == 0;
        case 3: return strcmp(FlightFullException().what(), "Flight is full") == 0;
        case 4: return strcmp(InvalidTicketException().what(), "Invalid ticket") == 0;
        case 5: return strcmp(AlreadyCheckedInException().what(), "Already checked in") == 0;
        case 6: return strcmp(CheckInRequiredException().what(), "Check-in required") == 0;
        case 7: return strcmp(BoardingClosedException().what(), "Boarding is closed") == 0;
        case 8: return strcmp(FlightDepartedException().what(), "Flight has departed") == 0;
        case 9: return strcmp(AlreadyBookedException().what(), "Ticket already booked") == 0;
        case 10: return strcmp(AlreadyBoardedException().what(), "Already boarded") == 0;
        case 11: return strcmp(LuggageRequiredException().what(), "Luggage check required") == 0;
        case 12: return strcmp(BoardingNotClosedException().what(), "Close boarding first") == 0;
        default: return 0;
    }
}
