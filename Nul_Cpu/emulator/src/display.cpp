#include "display.h"
#include <iostream>
#include <cstring>

namespace Glacier {

Display::Display() 
    : window(nullptr)
    , renderer(nullptr)
    , texture(nullptr)
    , running(false)
    , show_stats(true)
    , frame_count(0)
    , last_fps_time(0)
    , current_fps(0.0)
{
    memset(framebuffer, 0, sizeof(framebuffer));
}

Display::~Display() {
    if (texture) SDL_DestroyTexture(texture);
    if (renderer) SDL_DestroyRenderer(renderer);
    if (window) SDL_DestroyWindow(window);
    SDL_Quit();
}

bool Display::init() {
    if (SDL_Init(SDL_INIT_VIDEO) < 0) {
        std::cerr << "SDL initialization failed: " << SDL_GetError() << std::endl;
        return false;
    }
    
    window = SDL_CreateWindow(
        "Glacier/Nul CPU - 186x186 Display",
        SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED,
        WIDTH * SCALE,
        HEIGHT * SCALE,
        SDL_WINDOW_SHOWN
    );
    
    if (!window) {
        std::cerr << "Window creation failed: " << SDL_GetError() << std::endl;
        return false;
    }
    
    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
    if (!renderer) {
        std::cerr << "Renderer creation failed: " << SDL_GetError() << std::endl;
        return false;
    }
    
    texture = SDL_CreateTexture(
        renderer,
        SDL_PIXELFORMAT_RGB24,
        SDL_TEXTUREACCESS_STREAMING,
        WIDTH,
        HEIGHT
    );
    
    if (!texture) {
        std::cerr << "Texture creation failed: " << SDL_GetError() << std::endl;
        return false;
    }
    
    running = true;
    last_fps_time = SDL_GetTicks64();
    
    std::cout << "✅ Display initialized: " << WIDTH << "x" << HEIGHT 
              << " (scaled to " << (WIDTH * SCALE) << "x" << (HEIGHT * SCALE) << ")" << std::endl;
    
    return true;
}

void Display::update() {
    if (!running) return;
    
    // Update texture with framebuffer
    SDL_UpdateTexture(texture, nullptr, framebuffer, WIDTH * 3);
    
    // Render
    SDL_RenderClear(renderer);
    SDL_RenderCopy(renderer, texture, nullptr, nullptr);
    
    // Draw stats overlay if enabled
    if (show_stats) {
        // Draw semi-transparent background for stats
        SDL_SetRenderDrawBlendMode(renderer, SDL_BLENDMODE_BLEND);
        SDL_SetRenderDrawColor(renderer, 0, 0, 0, 180);
        SDL_Rect stats_bg = {5, 5, 200, 60};
        SDL_RenderFillRect(renderer, &stats_bg);
    }
    
    SDL_RenderPresent(renderer);
    
    // Update FPS counter
    frame_count++;
    uint64_t current_time = SDL_GetTicks64();
    if (current_time - last_fps_time >= 1000) {
        current_fps = frame_count * 1000.0 / (current_time - last_fps_time);
        frame_count = 0;
        last_fps_time = current_time;
        
        if (show_stats) {
            std::cout << "FPS: " << current_fps << std::endl;
        }
    }
}

void Display::handle_events() {
    SDL_Event event;
    while (SDL_PollEvent(&event)) {
        switch (event.type) {
            case SDL_QUIT:
                running = false;
                break;
                
            case SDL_KEYDOWN:
                switch (event.key.keysym.sym) {
                    case SDLK_ESCAPE:
                    case SDLK_q:
                        running = false;
                        break;
                    case SDLK_s:
                        show_stats = !show_stats;
                        break;
                }
                break;
        }
    }
}

void Display::set_pixel(int x, int y, uint8_t r, uint8_t g, uint8_t b) {
    if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT) return;
    
    int offset = (y * WIDTH + x) * 3;
    framebuffer[offset + 0] = r;
    framebuffer[offset + 1] = g;
    framebuffer[offset + 2] = b;
}

void Display::get_pixel(int x, int y, uint8_t& r, uint8_t& g, uint8_t& b) {
    if (x < 0 || x >= WIDTH || y < 0 || y >= HEIGHT) {
        r = g = b = 0;
        return;
    }
    
    int offset = (y * WIDTH + x) * 3;
    r = framebuffer[offset + 0];
    g = framebuffer[offset + 1];
    b = framebuffer[offset + 2];
}

void Display::clear(uint8_t r, uint8_t g, uint8_t b) {
    for (int i = 0; i < WIDTH * HEIGHT * 3; i += 3) {
        framebuffer[i + 0] = r;
        framebuffer[i + 1] = g;
        framebuffer[i + 2] = b;
    }
}

void Display::write_framebuffer(uint32_t offset, uint8_t value) {
    if (offset < WIDTH * HEIGHT * 3) {
        framebuffer[offset] = value;
    }
}

uint8_t Display::read_framebuffer(uint32_t offset) {
    if (offset < WIDTH * HEIGHT * 3) {
        return framebuffer[offset];
    }
    return 0;
}

} // namespace Glacier
