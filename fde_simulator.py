import pygame
import sys

WIDTH, HEIGHT = 900, 600
BG_COLOR = (255, 255, 255)
COMP_COLOR_ORANGE = (255, 204, 102)
COMP_COLOR_GREEN = (204, 255, 204)
TEXT_COLOR = (0, 0, 0)
DATA_COLOR = (255, 50, 50)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CPU Fetch-Decode-Execute Cycle")
font = pygame.font.SysFont("Arial", 16, bold=True)
small_font = pygame.font.SysFont("Arial", 14)

components = {
    "PC": {"rect": pygame.Rect(300, 150, 150, 40), "tt": "Program Counter: Holds the memory address of the next instruction."},
    "MAR": {"rect": pygame.Rect(300, 80, 150, 40), "tt": "Memory Address Register: Holds the address to be read/written."},
    "MDR": {"rect": pygame.Rect(650, 150, 150, 40), "tt": "Memory Data Register: Holds the data fetched from memory."},
    "CIR": {"rect": pygame.Rect(500, 300, 150, 40), "tt": "Current Instruction Register: Holds the instruction to be decoded."},
    "ACC": {"rect": pygame.Rect(500, 420, 150, 40), "tt": "Accumulator: Holds intermediate arithmetic/logic results."},
    "CU": {"rect": pygame.Rect(150, 310, 200, 50), "tt": "Control Unit: Coordinates the CPU and decodes instructions."},
    "ALU": {"rect": pygame.Rect(150, 410, 200, 50), "tt": "Arithmetic Logic Unit: Performs math and logic operations."},
    "Clock": {"rect": pygame.Rect(80, 180, 100, 50), "tt": "System Clock: Synchronizes all CPU operations."}
}

steps = [
    {"stage": "FETCH", "start": "PC", "end": "MAR", "desc": "FETCH: The PC is incrementing and sending the address to the MAR.", "active": ["PC", "MAR"]},
    {"stage": "FETCH", "start": "MDR", "end": "CIR", "desc": "FETCH: The instruction moves from the MDR into the CIR.", "active": ["MDR", "CIR"]},
    {"stage": "DECODE", "start": "CIR", "end": "CU", "desc": "DECODE: The Control Unit evaluates and decodes the instruction in CIR.", "active": ["CIR", "CU"]},
    {"stage": "EXECUTE", "start": "CU", "end": "ALU", "desc": "EXECUTE: The CU signals the ALU to perform logical operations.", "active": ["CU", "ALU"]},
    {"stage": "EXECUTE", "start": "MDR", "end": "ACC", "desc": "EXECUTE: Data is loaded from memory into the Accumulator.", "active": ["MDR", "ACC"]}
]

def main():
    clock = pygame.time.Clock()
    
    current_step = 0
    animating = False
    anim_progress = 0.0
    clock_flash_timer = 0
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not animating:
                    if current_step < len(steps):
                        animating = True
                        anim_progress = 0.0
                        clock_flash_timer = 15
                    else:
                        current_step = 0
                elif event.key == pygame.K_r:
                    current_step = 0
                    animating = False
                    anim_progress = 0.0
                    clock_flash_timer = 0

        if animating:
            anim_progress += 0.02
            if anim_progress >= 1.0:
                animating = False
                current_step += 1
                
        if clock_flash_timer > 0:
            clock_flash_timer -= 1

        screen.fill(BG_COLOR)
        pygame.draw.rect(screen, (220, 220, 220), (50, 30, 800, 480), 0, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 100), (50, 30, 800, 480), 2, border_radius=10)
        
        cpu_lbl = font.render("CPU", True, (150, 150, 150))
        screen.blit(cpu_lbl, (60, 40))

        mouse_pos = pygame.mouse.get_pos()
        hovered_tt = None

        for name, info in components.items():
            rect = info["rect"]
            color = COMP_COLOR_GREEN if name in ["CU", "ALU", "Clock"] else COMP_COLOR_ORANGE
            
            is_active = False
            if current_step < len(steps):
                if name in steps[current_step]["active"]:
                    is_active = True
            
            if name == "Clock" and clock_flash_timer > 0:
                pygame.draw.rect(screen, (0, 255, 0), rect)
            else:
                pygame.draw.rect(screen, color, rect)
                
            border_color = (255, 0, 0) if is_active else (0, 0, 0)
            border_width = 4 if is_active else 2
            pygame.draw.rect(screen, border_color, rect, border_width)
            
            label = font.render(name, True, TEXT_COLOR)
            lbl_rect = label.get_rect(center=rect.center)
            screen.blit(label, lbl_rect)
            
            if rect.collidepoint(mouse_pos):
                hovered_tt = info["tt"]

        if animating and current_step < len(steps):
            start = components[steps[current_step]["start"]]["rect"]
            end = components[steps[current_step]["end"]]["rect"]
            s_x, s_y = start.center
            e_x, e_y = end.center
            curr_x = s_x + (e_x - s_x) * anim_progress
            curr_y = s_y + (e_y - s_y) * anim_progress
            pygame.draw.circle(screen, DATA_COLOR, (int(curr_x), int(curr_y)), 10)

        dash_rect = pygame.Rect(50, 520, 800, 70)
        pygame.draw.rect(screen, (240, 240, 240), dash_rect, border_radius=5)
        pygame.draw.rect(screen, (50, 50, 50), dash_rect, 2, border_radius=5)
        
        if current_step < len(steps):
            status_text = steps[current_step]["desc"]
        else:
            status_text = "Cycle complete. Press SPACE to restart or R to reset."
            
        status_surf = font.render(status_text, True, (0, 0, 150))
        screen.blit(status_surf, (dash_rect.x + 15, dash_rect.y + 15))
        
        instr_surf = small_font.render("CONTROLS: SPACE = Next Step | R = Reset to Start", True, (100, 100, 100))
        screen.blit(instr_surf, (dash_rect.x + 15, dash_rect.y + 45))

        if hovered_tt:
            tt_surf = small_font.render(hovered_tt, True, (255, 255, 255))
            tt_rect = tt_surf.get_rect(topleft=(mouse_pos[0] + 15, mouse_pos[1] + 15))
            
            if tt_rect.right > WIDTH:
                tt_rect.right = mouse_pos[0] - 5
            if tt_rect.bottom > HEIGHT:
                tt_rect.bottom = mouse_pos[1] - 5
                
            bg_rect = tt_rect.inflate(12, 8)
            pygame.draw.rect(screen, (40, 40, 40), bg_rect, border_radius=4)
            screen.blit(tt_surf, tt_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()