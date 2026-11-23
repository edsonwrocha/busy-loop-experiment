#include <chrono>
#include <thread>

constexpr std::chrono::milliseconds kLoopDelay{100};

int main() {
  bool running{true};

  while (running) {
    // Simulate checking a condition

    std::this_thread::sleep_for(kLoopDelay);
  }
}
