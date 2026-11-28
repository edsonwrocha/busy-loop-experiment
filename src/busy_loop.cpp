#include <iostream>

int main() {
  bool running{true};

  while (running) {
    std::cout << "Hello from busy loop\n";
  }
}
