import pygame
import random
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple

# reset
# reward
# play(action) -> direction
# game_iteration
# is_collision


class Direction(Enum):
    """Enum for snake movement directions."""
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4


@dataclass
class Position:
    """Represents a position on the game board."""
    x: int
    y: int

    def __add__(self, direction: Direction) -> 'Position':
        dx, dy = direction.value
        return Position(self.x + dx, self.y + dy)

    def __eq__(self, other):
        if isinstance(other, Position):
            return self.x == other.x and self.y == other.y
        return False

    def __hash__(self):
        return hash((self.x, self.y))


class Snake:
    """Represents the snake entity in the game."""

    def __init__(self, start_pos: Position, length: int = 3):
        """Initialize snake with a starting position and length."""
        self.body = [Position(start_pos.x - i, start_pos.y) for i in range(length)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT

    def move(self) -> None:
        """Move the snake in the current direction."""
        self.direction = self.next_direction
        new_head = self.body[0] + self.direction
        self.body.insert(0, new_head)
        self.body.pop()

    def grow(self) -> None:
        """Grow the snake by one segment."""
        tail = self.body[-1]
        self.body.append(tail)

    def get_head(self) -> Position:
        """Get the position of the snake's head."""
        return self.body[0]

    def check_collision_with_self(self) -> bool:
        """Check if snake collides with itself."""
        head = self.get_head()
        return head in self.body[1:]

    def is_out_of_bounds(self, width: int, height: int) -> bool:
        """Check if snake head is out of game bounds."""
        head = self.get_head()
        return head.x < 0 or head.x >= width or head.y < 0 or head.y >= height


class Food:
    """Represents the food entity in the game."""

    def __init__(self, position: Position):
        """Initialize food at a given position."""
        self.position = position

    def spawn_random(self, width: int, height: int, snake_body: List[Position]) -> None:
        """Spawn food at a random position not occupied by snake."""
        while True:
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            pos = Position(x, y)
            if pos not in snake_body:
                self.position = pos
                break

    def check_collision(self, position: Position) -> bool:
        """Check if food is eaten at given position."""
        return self.position == position


class GameBoard:
    """Represents the game board and game logic."""

    def __init__(self, width: int = 20, height: int = 20):
        """Initialize the game board with given dimensions."""
        self.width = width
        self.height = height
        self.snake = Snake(Position(width // 2, height // 2))
        self.food = Food(Position(width // 2 + 5, height // 2))
        self.score = 0
        self.game_over = False

    def update(self) -> None:
        """Update game state."""
        if self.game_over:
            return

        self.snake.move()

        # Check collisions
        if self.snake.is_out_of_bounds(self.width, self.height):
            self.game_over = True
            return

        if self.snake.check_collision_with_self():
            self.game_over = True
            return

        # Check food collision
        if self.food.check_collision(self.snake.get_head()):
            self.score += 10
            self.snake.grow()
            self.food.spawn_random(self.width, self.height, self.snake.body)

    def set_direction(self, action) -> None:
        """Set the next direction for the snake."""
        # Prevent reversing into itself
        if (self.snake.direction == Direction.UP and action == Direction.DOWN) or \
           (self.snake.direction == Direction.DOWN and action == Direction.UP) or \
           (self.snake.direction == Direction.LEFT and action == Direction.RIGHT) or \
           (self.snake.direction == Direction.RIGHT and action == Direction.LEFT):
            return
        self.snake.next_direction = action


class GameAI:
    """Main game controller."""

    def __init__(self, cell_size: int = 20, fps: int = 10):
        """Initialize the game."""
        pygame.init()
        
        self.board = GameBoard(width=20, height=20)
        self.cell_size = cell_size
        self.fps = fps
        self.iteration = 0
        
        self.screen_width = self.board.width * cell_size
        self.screen_height = self.board.height * cell_size
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Snake Game")
        
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.running = True

    def reset(self):
        self.iteration = 0
        self.board = GameBoard()

    def handle_input(self) -> None:
        """Handle user input."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def render(self) -> None:
        """Render the game state."""
        self.screen.fill((0, 0, 0))
        
        # Draw snake
        for i, segment in enumerate(self.board.snake.body):
            color = (0, 255, 0) if i == 0 else (0, 200, 0)
            pygame.draw.rect(
                self.screen,
                color,
                (segment.x * self.cell_size, segment.y * self.cell_size, 
                 self.cell_size - 1, self.cell_size - 1)
            )
        
        # Draw food
        pygame.draw.rect(
            self.screen,
            (255, 0, 0),
            (self.board.food.position.x * self.cell_size,
             self.board.food.position.y * self.cell_size,
             self.cell_size - 1, self.cell_size - 1)
        )
        
        # Draw score
        score_text = self.font.render(f"Score: {self.board.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        
        # Draw game over message
        if self.board.game_over:
            self.reset()
        
        pygame.display.flip()

    def run(self) -> None:
        """Main game loop."""
        while self.running:
            self.handle_input()
            self.board.update()
            self.render()
            self.clock.tick(self.fps)
            self.iteration += 1
        
        pygame.quit()


if __name__ == "__main__":
    game = GameAI(cell_size=20, fps=10)
    game.run()
