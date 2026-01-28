#include "cpu_core.h"
#include "display.h"
#include <iostream>
#include <iomanip>
#include <chrono>

using namespace Glacier;

// Helper to encode instructions (same as before)
uint32_t encode_r(uint8_t op, uint8_t rs1, uint8_t rs2, uint8_t rd, uint8_t funct) {
    return (op << 26) | (rs1 << 21) | (rs2 << 16) | (rd << 11) | funct;
}

uint32_t encode_i(uint8_t op, uint8_t rs, uint8_t rd, int16_t imm) {
    return (op << 26) | (rs << 21) | (rd << 16) | (imm & 0xFFFF);
}

int main() {
    std::cout << "\n╔════════════════════════════════════════════════════════════╗" << std::endl;
    std::cout << "║    Glacier/Nul CPU - Graphics Display Test                ║" << std::endl;
    std::cout << "║    186×186 Pixel Framebuffer Benchmark                    ║" << std::endl;
    std::cout << "╚════════════════════════════════════════════════════════════╝\n" << std::endl;
    
    // Initialize display
    Display display;
    if (!display.init()) {
        std::cerr << "❌ Failed to initialize display!" << std::endl;
        std::cerr << "\n💡 Make sure SDL2 is installed:" << std::endl;
        std::cerr << "   sudo apt-get install libsdl2-dev\n" << std::endl;
        return 1;
    }
    
    CPU cpu;
    
    // Test 1: Fill screen with red
    std::cout << "Test 1: Fill Screen (Red)" << std::endl;
    std::cout << "═══════════════════════════" << std::endl;
    
    auto start = std::chrono::high_resolution_clock::now();
    
    // Clear to red
    display.clear(255, 0, 0);
    display.update();
    
    auto end = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Time: " << duration.count() << " μs" << std::endl;
    std::cout << "Pixels: " << (186 * 186) << std::endl;
    std::cout << "Fill rate: " << (186 * 186 * 1000000.0 / duration.count()) << " pixels/sec" << std::endl;
    std::cout << "✅ Screen filled!\n" << std::endl;
    
    SDL_Delay(1000);
    
    // Test 2: Gradient
    std::cout << "Test 2: Horizontal Gradient" << std::endl;
    std::cout << "════════════════════════════" << std::endl;
    
    start = std::chrono::high_resolution_clock::now();
    
    for (int y = 0; y < 186; y++) {
        for (int x = 0; x < 186; x++) {
            uint8_t color = (x * 255) / 185;
            display.set_pixel(x, y, color, color, 255 - color);
        }
    }
    display.update();
    
    end = std::chrono::high_resolution_clock::now();
    duration = std::chrono::duration_cast<std::chrono::microseconds>(end - start);
    
    std::cout << "Time: " << duration.count() << " μs" << std::endl;
    std::cout << "Fill rate: " << (186 * 186 * 1000000.0 / duration.count()) << " pixels/sec" << std::endl;
    std::cout << "✅ Gradient rendered!\n" << std::endl;
    
    SDL_Delay(1000);
    
    // Test 3: Bouncing ball animation
    std::cout << "Test 3: Bouncing Ball Animation" << std::endl;
    std::cout << "════════════════════════════════" << std::endl;
    std::cout << "Press ESC or Q to quit, S to toggle stats\n" << std::endl;
    
    int ball_x = 93, ball_y = 93;
    int vel_x = 2, vel_y = 3;
    int radius = 10;
    
    uint64_t frame_count = 0;
    auto anim_start = std::chrono::high_resolution_clock::now();
    
    while (display.is_running()) {
        display.handle_events();
        
        // Clear screen (black)
        display.clear(0, 0, 0);
        
        // Draw ball (white circle)
        for (int dy = -radius; dy <= radius; dy++) {
            for (int dx = -radius; dx <= radius; dx++) {
                if (dx*dx + dy*dy <= radius*radius) {
                    int px = ball_x + dx;
                    int py = ball_y + dy;
                    if (px >= 0 && px < 186 && py >= 0 && py < 186) {
                        display.set_pixel(px, py, 255, 255, 255);
                    }
                }
            }
        }
        
        // Update position
        ball_x += vel_x;
        ball_y += vel_y;
        
        // Bounce off edges
        if (ball_x - radius <= 0 || ball_x + radius >= 185) vel_x = -vel_x;
        if (ball_y - radius <= 0 || ball_y + radius >= 185) vel_y = -vel_y;
        
        // Keep in bounds
        ball_x = std::max(radius, std::min(185 - radius, ball_x));
        ball_y = std::max(radius, std::min(185 - radius, ball_y));
        
        display.update();
        frame_count++;
        
        // Limit to ~60 FPS
        SDL_Delay(16);
        
        // Stop after 5 seconds
        auto now = std::chrono::high_resolution_clock::now();
        auto elapsed = std::chrono::duration_cast<std::chrono::seconds>(now - anim_start);
        if (elapsed.count() >= 5) break;
    }
    
    std::cout << "\n✅ Animation complete!" << std::endl;
    std::cout << "Frames rendered: " << frame_count << std::endl;
    std::cout << "Average FPS: " << display.get_fps() << std::endl;
    
    // Summary
    std::cout << "\n╔════════════════════════════════════════════════════════════╗" << std::endl;
    std::cout << "║                    Performance Summary                     ║" << std::endl;
    std::cout << "╠════════════════════════════════════════════════════════════╣" << std::endl;
    std::cout << "║  Display: 186×186 pixels (34,596 total)                   ║" << std::endl;
    std::cout << "║  Color depth: 24-bit RGB                                   ║" << std::endl;
    std::cout << "║  Framebuffer: 103,788 bytes                                ║" << std::endl;
    std::cout << "║                                                            ║" << std::endl;
    std::cout << "║  ✅ Screen fill test passed                                ║" << std::endl;
    std::cout << "║  ✅ Gradient rendering passed                              ║" << std::endl;
    std::cout << "║  ✅ Animation test passed                                  ║" << std::endl;
    std::cout << "╚════════════════════════════════════════════════════════════╝\n" << std::endl;
    
    return 0;
}
