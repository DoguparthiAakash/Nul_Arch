#include "display.h"
#include <iostream>

using namespace Glacier;

int main() {
    std::cout << "Testing display framebuffer directly..." << std::endl;
    
    Display display;
    if (!display.init()) {
        std::cerr << "Failed to init display" << std::endl;
        return 1;
    }
    
    std::cout << "Filling screen with red..." << std::endl;
    
    // Fill screen with red directly
    for (int y = 0; y < 186; y++) {
        for (int x = 0; x < 186; x++) {
            display.set_pixel(x, y, 255, 0, 0);  // Red
        }
    }
    
    std::cout << "Updating display..." << std::endl;
    display.update();
    
    std::cout << "Red screen should be visible. Press ESC to quit." << std::endl;
    
    // Keep window open
    while (display.is_running()) {
        display.handle_events();
        SDL_Delay(16);
    }
    
    return 0;
}
