# CSE336s — Campus Parking Management (Software Design Patterns)

## README
# Campus Parking Management System (Scenario C)

**Course:** CSE336s Software Design Patterns — Fall 2026  
**Assigned Scenario:** Scenario C — Campus Parking Management  
**Java Version:** Java 17+ (zero external libraries; IntelliJ IDEA compatible)

---

## Project Structure
```text
Project/
├── src/
│   └── campusparking/
│       ├── Main.java
│       ├── command/      # ParkingCommand, NoCommand, CommandInvoker, 3 concrete commands
│       ├── controller/   # ParkingController (MVC Controller)
│       ├── facade/       # CampusParkingFacade, DriverRegistry, SpaceInventory, ConflictValidator
│       ├── model/        # Driver, Vehicle, ParkingSpace, Reservation, DriverCategory, SpaceCategory
│       ├── observer/     # ParkingSubject, ParkingObserver, DriverNotificationObserver, OccupancyAuditLogObserver
│       ├── state/        # ReservationState, ActiveState, CompletedState, CancelledState
│       ├── strategy/     # ParkingPolicyStrategy + 4 concrete permit policies
│       ├── support/      # ParkingConfiguration (Singleton), SpaceFactory (Simple Factory)
│       └── view/         # ParkingConsoleView (MVC View)
├── uml/
│   ├── class_diagram.puml
│   └── class_diagram.svg
├── DESIGN_REPORT.pdf
└── README.md
```

---

## Design Patterns Implemented
- **Compulsory Patterns (3):**
  1. **MVC** (`model` + `facade`, `view`, `controller`)
  2. **Strategy** (`StudentPermitPolicy`, `StaffPriorityPolicy`, `VisitorHourlyPolicy`, `AccessiblePermitPolicy`)
  3. **Observer** (`ParkingSubject`, `ParkingObserver`, `DriverNotificationObserver`, `OccupancyAuditLogObserver`)
- **Additional Patterns (3, including 2 Breadth Patterns):**
  4. **State** *(Breadth #1)* (`ReservationState`, `ActiveState`, `CompletedState`, `CancelledState`)
  5. **Command** *(Breadth #2)* (`ParkingCommand`, `NoCommand`, `CommandInvoker`, `ReserveSpaceCommand`, `CancelReservationCommand`, `CompleteReservationCommand`)
  6. **Facade** (`CampusParkingFacade` over `DriverRegistry`, `SpaceInventory`, `ConflictValidator`)
- **Supporting Concepts (2, separate from the 6 core patterns):**
  7. **Singleton** (`ParkingConfiguration` — lazy `synchronized getInstance()`)
  8. **Simple Factory** (`SpaceFactory` — category validation and default zone `A/B/C/A`)

---

## How to Compile and Run

### Option 1: Command Line (`javac` / `java`)
Windows PowerShell:
```powershell
mkdir out
javac -d out (Get-ChildItem -Recurse -Filter *.java src | ForEach-Object { $_.FullName })
java -cp out campusparking.Main
```

Linux / macOS:
```bash
mkdir -p out
javac -d out $(find src -name "*.java")
java -cp out campusparking.Main
```

### Option 2: IntelliJ IDEA
1. Select **File -> Open...** and open the repository folder.
2. Right-click `src` -> **Mark Directory as -> Sources Root** (if not already marked).
3. Open `src/campusparking/Main.java` and click **Run** (`Shift+F10`).

---

## Demo Sequence
Running `campusparking.Main` executes four sections automatically

## Design & Discussion Summary
1 / 4
El Zatoona — Campus Parking Management (Scenario C)
CSE336s Software Design Patterns (Fall 2026) • TA Discussion Cheat Sheet • Pure Java 17+
1. The 30-Second Pitch ("Explain your project")
"We built a console-based campus parking system in pure Java using 6 design patterns (MVC, Strategy, Observer, State,
Command, and Facade) plus 2 supporting helpers (Singleton and Simple Factory). Drivers book spaces for hour slots, and
the system checks who is allowed to park where, blocks double-bookings, calculates fees, and alerts listeners
automatically. Every booking moves cleanly from ACTIVE to COMPLETED or CANCELLED, and actions support one-level undo
without crashing."
2. Big Picture Flow ("How everything connects")
Main / Menu
user clicks option
Controller
wraps in Command
CommandInvoker
runs, logs, undo()
CampusParkingFacade
checks + PolicyStrategy
+ Reservation (State)
Observers & View
alerts, audit log,
prints result or error
1. Request comes in: Main (or menu option 0–6) calls a method on ParkingController.
2. Action becomes an object: The controller builds a command (like ReserveSpaceCommand) and hands it to CommandInvoker.
3. Facade does the messy work: It looks up driver & space, checks visitor toggle, runs the active policy, and blocks time overlaps.
4. Reservation tracks its own life: New bookings start in ActiveState and mark the spot occupied. Cancelling or completing frees
it.
5. Listeners react automatically: Observers print driver alerts and log occupancy. The controller shows the ﬁnal result (or error)
through ParkingConsoleView.
3. Pattern Cheat Sheet ("What each piece does & why")
Pattern Everyday Analogy Key Classes What breaks without it?
MVC
(Compulsory)
Kitchen, waiter, and menu
screen
model/* + facade/*,
ParkingConsoleView,
ParkingController
System.out.println leaks into data
classes; changing the UI breaks parking
rules.
Strategy
(Compulsory)
Swappable pricing
rulebook
ParkingPolicyStrategy + 4
concrete policies (Student, Staﬀ, Visitor,
Accessible)
One giant if/else chain inside booking
code every time you add a permit type.
Observer
(Compulsory)
YouTube bell notiﬁcations ParkingSubject,
ParkingObserver,
DriverNotificationObserver,
OccupancyAuditLogObserver
Booking code has to manually call every
alert and log class directly.
State
(Breadth #1)
Traﬃc light (strict next
steps)
Reservation, ReservationState,
ActiveState, CompletedState,
CancelledState
Status-string ifs everywhere; someone
could complete an already cancelled
booking.
Command
(Breadth #2)
Diner order slip you can ﬂip
to undo
ParkingCommand, NoCommand, 3
commands, CommandInvoker
Controller calls backend directly; no clean
action log or one-level undo.
Facade
(Extra #3)
Hotel front desk CampusParkingFacade over
DriverRegistry, SpaceInventory,
ConflictValidator
Controller and commands must coordinate
6+ helper classes in the exact right order.
Singleton
(Helper)
One shared campus
ruleboard
ParkingConfiguration
(synchronized getInstance())
Diﬀerent parts of the app could disagree
on visitorParkingEnabled.
Simple Factory
(Helper)
Space vending machine SpaceFactory (arrow switch on
SpaceCategory)
Space-creation checks and default zone
rules get copy-pasted everywhere.
Remember: Singleton and Simple Factory are helpers only — never count them as part of the 6 required patterns.

2 / 4
4. Key Numbers & Rules Decoder ("Where did this number come from?")
Value / Rule Plain-English Meaning
0..24 hours Simple integer hours instead of dates/timestamps (e.g., 9 to 12 means 09:00–12:00).
start < oldEnd && end >
oldStart
Overlap check in ConflictValidator. Example: 9–12 and 10–13 overlap (blocked), while back-to-
back 9–12 and 12–15 do not overlap (allowed).
$2.0 ﬂat StudentPermitPolicy — ﬁxed fee per booking on STANDARD spaces only.
$4.5 / hr VisitorHourlyPolicy — 3 hours (11–14) costs $13.5. Allowed only if
visitorParkingEnabled is true.
$0.0 StaffPriorityPolicy (STANDARD/PRIORITY) and AccessiblePermitPolicy
(ACCESSIBLE/STANDARD) are free.
reservationCounter = 1000 Incremented before building the ID, so the ﬁrst reservation is RES-1001, next is RES-1002, etc.
Default zones A / B / C / A Inside SpaceFactory: if no zone is passed, STANDARD -> A, PRIORITY -> B, VISITOR -> C,
ACCESSIBLE -> A.
5 spaces, 4 drivers Sample data in Main: 2 standard (SP-STD-1, SP-STD-2), 1 priority, 1 visitor, 1 accessible, and one
driver per category.
Menu options 0–6 1 Available, 2 Reserve, 3 Cancel, 4 Complete, 5 Audit Log, 6 Undo Last Command, 0 Exit.
5. Quick Map of
