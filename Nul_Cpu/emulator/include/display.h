#pragma once

#include <SDL2/SDL.h>
#include <cstdint>
#include <string>

namespace Glacier {

class Display {
private:
    SDL_Window* window;
    SDL_Renderer* renderer;
    SDL_Texture* texture;
    
    static const int WIDTH = 186;
    static const int HEIGHT = 186;
    static const int SCALE = 4;  // Display at 4x size (744x744)
    
    uint8_t framebuffer[WIDTH * HEIGHT * 3];  // RGB pixels
    bool running;
    bool show_stats;
    
    // Performance tracking
    uint64_t frame_count;
    uint64_t last_fps_time;
    double current_fps;
    
public:
    Display();
    ~Display();
    
    bool init();
    void update();
    void handle_events();
    
    // Pixel operations
    void set_pixel(int x, int y, uint8_t r, uint8_t g, uint8_t b);
    void get_pixel(int x, int y, uint8_t& r, uint8_t& g, uint8_t& b);
    void clear(uint8_t r, uint8_t g, uint8_t b);
    
    // Framebuffer access (for memory-mapped I/O)
    void write_framebuffer(uint32_t offset, uint8_t value);
    uint8_t read_framebuffer(uint32_t offset);
    
    // State
    bool is_running() const { return running; }
    void set_show_stats(bool show) { show_stats = show; }
    
    // Performance
    double get_fps() const { return current_fps; }
    uint64_t get_frame_count() const { return frame_count; }
    
    // Constants
    static int get_width() { return WIDTH; }
    static int get_height() { return HEIGHT; }
    static int get_framebuffer_size() { return WIDTH * HEIGHT * 3; }
};

} // namespace Glacier
