# Airport Management System

C++ practice: Exception Handling and Event Handling.

## Your task

Read [Instructions.pdf](Instructions.pdf). Complete TODO 1–9 in `airport.cpp`.
Do not change `airport.hpp`, `test_bridge.cpp`, `test.py`, or the workflow.
The header provides Passenger, Flight, and the custom exception interfaces.

## First-time setup

Accept the lecturer's repository invitation. Use the repository's own clone URL.

```bash
git clone <repository-url>
cd <repository-folder>
git switch -c name-surname
git push -u origin name-surname
```

Replace the placeholders with your actual repository URL, folder, and name.
If you already have a personal branch, switch to it instead.

## Test locally (Linux / WSL)

You need g++ (C++17) and Python 3. No Python packages are required.

```bash
g++ -std=c++17 -shared -fPIC airport.cpp test_bridge.cpp -o airport.so
python3 test.py
```

The starter compiles but intentionally fails most tests.
The target is 48/48 tests. Read the expected and received values on failure.

## Submit

```bash
git branch --show-current
git add airport.cpp
git commit -m "Complete airport system"
git push
```

Work only in your personal branch. Open Actions on GitHub and select
**Airport - Automatic Tests** to view your branch's result. Fix and push again
if necessary. The workflow runs automatically on pushes to branches other than
`main`, and supports manual runs. Do not submit a pull request unless instructed.

The tests are public learning checks, not a secure grading system. The lecturer
will review the source code as well as the result.
