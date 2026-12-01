"""Реализация игры «Змейка» на стандартной библиотеке Python (tkinter)."""

from random import randint
import tkinter as tk
from typing import Optional

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

BOARD_BACKGROUND_COLOR = '#000000'
APPLE_COLOR = '#FF0000'
SNAKE_COLOR = '#00FF00'
BORDER_COLOR = '#5DD8E4'

SPEED = 20
FRAME_DELAY_MS = 1000 // SPEED


class GameObject:
    """Базовый класс для игровых объектов на поле."""

    def __init__(
        self,
        position: tuple[int, int] = SCREEN_CENTER,
        body_color: Optional[str] = None,
    ) -> None:
        """Инициализирует позицию и цвет объекта."""
        self.position = position
        self.body_color = body_color

    def draw(self, canvas: tk.Canvas) -> None:
        """Отрисовывает объект на холсте."""
        pass


class Apple(GameObject):
    """Класс яблока, появляющегося в случайной клетке игрового поля."""

    def __init__(self, body_color: str = APPLE_COLOR) -> None:
        """Инициализирует яблоко и задаёт его начальную позицию."""
        super().__init__(body_color=body_color)
        self.randomize_position()

    def randomize_position(
        self, occupied_positions: Optional[list[tuple[int, int]]] = None
    ) -> None:
        """Устанавливает случайные координаты яблока в пределах сетки."""
        occupied = set(occupied_positions) if occupied_positions else set()
        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if new_position not in occupied:
                self.position = new_position
                break

    def draw(self, canvas: tk.Canvas) -> None:
        """Отрисовывает яблоко на холсте."""
        canvas.delete('apple')
        x0, y0 = self.position
        x1, y1 = x0 + GRID_SIZE, y0 + GRID_SIZE
        canvas.create_rectangle(
            x0,
            y0,
            x1,
            y1,
            fill=self.body_color,
            outline=BORDER_COLOR,
            tags='apple',
        )


class Snake(GameObject):
    """Класс змейки, управляющий её движением, ростом и отрисовкой."""

    def __init__(self, body_color: str = SNAKE_COLOR) -> None:
        """Инициализирует начальное состояние змейки."""
        super().__init__(position=SCREEN_CENTER, body_color=body_color)
        self.length = 1
        self.positions: list[tuple[int, int]] = [self.position]
        self.direction: tuple[int, int] = RIGHT
        self.next_direction: Optional[tuple[int, int]] = None
        self.last: Optional[tuple[int, int]] = None

    def get_head_position(self) -> tuple[int, int]:
        """Возвращает текущие координаты головы змейки."""
        return self.positions[0]

    def update_direction(self) -> None:
        """Применяет новое направление движения, если оно задано."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
        """Перемещает змейку на одну ячейку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx) % SCREEN_WIDTH,
            (head_y + dy) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self, canvas: tk.Canvas) -> None:
        """Отрисовывает сегменты змейки на холсте."""
        canvas.delete('snake')
        for x0, y0 in self.positions:
            x1, y1 = x0 + GRID_SIZE, y0 + GRID_SIZE
            canvas.create_rectangle(
                x0,
                y0,
                x1,
                y1,
                fill=self.body_color,
                outline=BORDER_COLOR,
                tags='snake',
            )

    def reset(self) -> None:
        """Сбрасывает змейку в начальное состояние после столкновения."""
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


def handle_keys(event: tk.Event, snake: Snake) -> None:
    """Обрабатывает нажатия клавиш стрелок для смены направления."""
    opposite_directions = {
        UP: DOWN,
        DOWN: UP,
        LEFT: RIGHT,
        RIGHT: LEFT,
    }
    key_to_direction = {
        'Up': UP,
        'Down': DOWN,
        'Left': LEFT,
        'Right': RIGHT,
    }

    new_direction = key_to_direction.get(event.keysym)
    if new_direction is not None:
        current_direction = snake.direction
        if new_direction != opposite_directions[current_direction]:
            snake.next_direction = new_direction


def main() -> None:
    """Создаёт окно и запускает основной цикл игры."""
    root = tk.Tk()
    root.title('Змейка')
    root.resizable(False, False)

    canvas = tk.Canvas(
        root,
        width=SCREEN_WIDTH,
        height=SCREEN_HEIGHT,
        bg=BOARD_BACKGROUND_COLOR,
        highlightthickness=0,
    )
    canvas.pack()

    snake = Snake()
    apple = Apple()
    apple.randomize_position(snake.positions)

    root.bind('<KeyPress>', lambda event: handle_keys(event, snake))

    def game_step() -> None:
        """Выполняет один игровой шаг и планирует следующий."""
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)

        apple.draw(canvas)
        snake.draw(canvas)
        root.after(FRAME_DELAY_MS, game_step)

    game_step()
    root.mainloop()


if __name__ == '__main__':
    main()