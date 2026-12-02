#ifndef AIRPORT_HPP
#define AIRPORT_HPP

#include <map>
#include <stdexcept>
using namespace std;

// Event IDs (do not change).
enum Event { BOOK_TICKET = 1, CHECK_IN, CHECK_LUGGAGE, BOARD_PASSENGER,
             CLOSE_BOARDING, DEPARTURE };
enum Phase { OPEN = 0, CLOSED = 1, DEPARTED = 2 };

// Custom exception interfaces. Implement their constructors in airport.cpp.
struct InvalidWeightException : runtime_error { InvalidWeightException(); };
struct OverweightException : runtime_error { OverweightException(); };
struct FlightFullException : runtime_error { FlightFullException(); };
struct InvalidTicketException : runtime_error { InvalidTicketException(); };
struct AlreadyCheckedInException : runtime_error { AlreadyCheckedInException(); };
struct CheckInRequiredException : runtime_error { CheckInRequiredException(); };
struct BoardingClosedException : runtime_error { BoardingClosedException(); };
struct FlightDepartedException : runtime_error { FlightDepartedException(); };
struct AlreadyBookedException : runtime_error { AlreadyBookedException(); };
struct AlreadyBoardedException : runtime_error { AlreadyBoardedException(); };
struct LuggageRequiredException : runtime_error { LuggageRequiredException(); };
struct BoardingNotClosedException : runtime_error { BoardingNotClosedException(); };

struct Passenger {
    bool checkedIn = false;
    bool luggageChecked = false;
    int luggageWeight = 0;
    bool boarded = false;
};

class Flight {
    int capacity;
    Phase phase = OPEN;
    map<int, Passenger> passengers;

    void requireOpen() const;
    Passenger& requirePassenger(int id);

public:
    explicit Flight(int seats) : capacity(seats) {}

    void bookTicket(int id);
    void checkIn(int id);
    void checkLuggage(int id, int weight);
    void boardPassenger(int id);
    void closeBoarding();
    void departure();
    void handleEvent(int event, int id, int weight);

    int bookedCount() const { return static_cast<int>(passengers.size()); }
    int checkedInCount() const {
        int count = 0;
        for (const auto& entry : passengers)
            if (entry.second.checkedIn) ++count;
        return count;
    }
    int boardedCount() const {
        int count = 0;
        for (const auto& entry : passengers)
            if (entry.second.boarded) ++count;
        return count;
    }
    int getPhase() const { return phase; }
};

// Called once after every event, including a rejected event.
using EventListener = void (*)(int event, int id, int status, int booked,
                               int checkedIn, int boarded, int phase);

extern "C" int run_events(int capacity, const int* events, const int* ids,
                          const int* weights, int count, EventListener listener);
#endif
