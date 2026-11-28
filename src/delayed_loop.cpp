#include <chrono>
#include <iostream>
#include <thread>

constexpr std::chrono::milliseconds kLoopDelay{100};

int main() {
  bool running{true};

  while (running) {
    std::cout << "Hello from delayed loop\n";
    std::this_thread::sleep_for(kLoopDelay);
  }
}
