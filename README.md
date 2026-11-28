# Busy Loop Experiment

A practical experiment demonstrating the impact of different loop
implementations on CPU usage.

The project compares two C++ programs:

- **Busy Loop:** Continuously executes instructions without yielding CPU time,
  potentially consuming an entire CPU core.
- **Delayed Loop:** Introduces a delay between iterations, allowing the CPU to
  perform other tasks and reducing unnecessary resource consumption.

The goal is to demonstrate how a small implementation difference can
significantly affect CPU utilization.

## Project Structure

```text
busy-loop-experiment/
├── benchmark/
│   ├── benchmark.py
│   ├── stats.py
│   └── terminal.py
├── build/
├── docs/
├── src/
│   ├── busy_loop.cpp
│   └── delayed_loop.cpp
├── CMakeLists.txt
├── requirements.txt
└── README.md
```

## Requirements

- Linux
- C++ compiler with C++20 support
- CMake 3.16 or newer
- Python 3.9 or newer
- pip

## Building the C++ Programs

Create the build directory and configure the project using CMake:

```bash
cmake -S . -B build
```

Compile both executables:

```bash
cmake --build build
```

After a successful build, the executables will be available in:

```text
build/
├── busy_loop
└── delayed_loop
```

## Setting Up the Python Environment

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

## Running the Benchmark

With the C++ programs compiled and the Python environment activated, run:

```bash
python benchmark/benchmark.py
```

The benchmark executes both programs sequentially, allocating 10 seconds to each
implementation.

During execution, terminal visualizations display the current benchmark progress.

### Busy Loop Execution

![Busy Loop execution](docs/images/busy-loop.png)

### Delayed Loop Execution

![Delayed Loop execution](docs/images/delayed-loop.png)

## Benchmark Results

After both executions finish, the benchmark compares CPU utilization using two metrics:

- **Peak CPU Usage:** Maximum CPU utilization observed during execution.
- **Average CPU Usage:** Average CPU utilization throughout the benchmark.

The results are presented using two chart types:

- **Line Chart:** Illustrates CPU utilization over time.
- **Bar Chart:** Compares the CPU usage metrics between both implementations.

### Final Results

![Benchmark results](docs/images/benchmark-results.png)

## Project Goals

This experiment aims to:

- Understand how busy loops affect CPU utilization.
- Demonstrate the benefits of introducing appropriate delays in repetitive tasks.
- Compare CPU consumption using measurable metrics.
- Explore terminal-based visualization and performance benchmarking.
- Encourage more efficient approaches to loop implementation.

## License

This project is open source and available for educational and experimental purposes.
