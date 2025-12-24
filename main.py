import pygame
import sys
import random
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 40
FPS = 10

BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
GRAY = (100, 100, 100)

LEVEL_MAP = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
    [1, 0, 1, 0, 1, 1, 0, 1, 1, 9, 9, 1, 1, 0, 1, 1, 1, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1, 9, 9, 9, 9, 1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
    [1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]

DIFFICULTY_LEVELS = {
    "EASY": {"wander": True, "seek": False, "separation": False},
    "MEDIUM": {"wander": True, "seek": True, "separation": False},
    "HARD": {"wander": True, "seek": True, "separation": True}
}


class Pacman:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = TILE_SIZE // 2 - 4

    def move(self, dx, dy):
        if LEVEL_MAP[self.y + dy][self.x + dx] != 1:
            self.x += dx
            self.y += dy

    def draw(self, screen):
        center = (self.x * TILE_SIZE + TILE_SIZE // 2, self.y * TILE_SIZE + TILE_SIZE // 2)
        pygame.draw.circle(screen, YELLOW, center, self.radius)


class Ghost:
    def __init__(self, x, y, ghost_id):
        self.x = x
        self.y = y
        self.id = ghost_id
        self.can_see_target = False
        self.debug_target_pos = None

    def get_possible_moves(self):
        moves = []
        candidates = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in candidates:
            if LEVEL_MAP[self.y + dy][self.x + dx] != 1:
                moves.append((dx, dy))
        return moves

    def manhattan_distance(self, x1, y1, x2, y2):
        return abs(x1 - x2) + abs(y1 - y2)

    def check_vision(self, target_x, target_y):
        dist = math.sqrt((self.x - target_x) ** 2 + (self.y - target_y) ** 2)
        if dist > 7:
            return False

        steps = int(dist * 2)
        if steps == 0: return True

        for i in range(1, steps + 1):
            t = i / steps
            cx = self.x + (target_x - self.x) * t
            cy = self.y + (target_y - self.y) * t
            if LEVEL_MAP[int(cy + 0.5)][int(cx + 0.5)] == 1:
                return False
        return True

    def think_and_move(self, pacman_x, pacman_y, all_ghosts, rules):
        options = self.get_possible_moves()
        if not options:
            return

        best_move = options[0]
        best_score = -float('inf')

        self.can_see_target = False
        self.debug_target_pos = None

        can_see_pacman = self.check_vision(pacman_x, pacman_y)
        if can_see_pacman:
            self.can_see_target = True
            self.debug_target_pos = (pacman_x, pacman_y)

        for dx, dy in options:
            next_x = self.x + dx
            next_y = self.y + dy
            score = 0

            if rules["wander"]:
                score += random.uniform(0, 2)

            if rules["seek"] and can_see_pacman:
                dist_to_pacman = self.manhattan_distance(next_x, next_y, pacman_x, pacman_y)
                score += (30 - dist_to_pacman)

            if rules["separation"]:
                for other in all_ghosts:
                    if other.id == self.id:
                        continue

                    dist_to_ghost = self.manhattan_distance(next_x, next_y, other.x, other.y)
                    if dist_to_ghost < 3:
                        score -= 50

            if score > best_score:
                best_score = score
                best_move = (dx, dy)

        self.x += best_move[0]
        self.y += best_move[1]

    def draw(self, screen):
        rect = pygame.Rect(self.x * TILE_SIZE + 5, self.y * TILE_SIZE + 5, TILE_SIZE - 10, TILE_SIZE - 10)
        pygame.draw.rect(screen, RED, rect)

    def draw_debug(self, screen):
        start_pos = (self.x * TILE_SIZE + TILE_SIZE // 2, self.y * TILE_SIZE + TILE_SIZE // 2)
        if self.can_see_target and self.debug_target_pos:
            target_px = (self.debug_target_pos[0] * TILE_SIZE + TILE_SIZE // 2,
                         self.debug_target_pos[1] * TILE_SIZE + TILE_SIZE // 2)
            pygame.draw.line(screen, GREEN, start_pos, target_px, 2)


def draw_map(screen):
    for y, row in enumerate(LEVEL_MAP):
        for x, tile in enumerate(row):
            if tile == 1:
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(screen, BLUE, rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Final")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 20)

    pacman = Pacman(1, 1)

    ghosts = []
    ghosts.append(Ghost(9, 5, 0))
    ghosts.append(Ghost(10, 5, 1))
    ghosts.append(Ghost(9, 6, 2))

    current_difficulty = "EASY"
    debug_mode = False

    MOVE_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(MOVE_EVENT, 300)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    pacman.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    pacman.move(1, 0)
                elif event.key == pygame.K_UP:
                    pacman.move(0, -1)
                elif event.key == pygame.K_DOWN:
                    pacman.move(0, 1)

                if event.key == pygame.K_1: current_difficulty = "EASY"
                if event.key == pygame.K_2: current_difficulty = "MEDIUM"
                if event.key == pygame.K_3: current_difficulty = "HARD"
                if event.key == pygame.K_d: debug_mode = not debug_mode

            elif event.type == MOVE_EVENT:
                active_rules = DIFFICULTY_LEVELS[current_difficulty]
                for ghost in ghosts:
                    ghost.think_and_move(pacman.x, pacman.y, ghosts, active_rules)

        screen.fill(BLACK)
        draw_map(screen)
        pacman.draw(screen)

        for ghost in ghosts:
            ghost.draw(screen)
            if debug_mode:
                ghost.draw_debug(screen)

        info_text = font.render(f"Diff: {current_difficulty} | Debug (D): {'ON' if debug_mode else 'OFF'}", True, WHITE)
        screen.blit(info_text, (10, SCREEN_HEIGHT - 30))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
