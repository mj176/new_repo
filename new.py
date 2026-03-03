import random
import tkinter as tk

CELL_SIZE = 30
COLUMNS = 10
ROWS = 20
SPEED_MS = 500

SHAPES = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
    "O": [(1, 0), (2, 0), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
}

COLORS = {
    "I": "#00FFFF",
    "J": "#0000FF",
    "L": "#FFA500",
    "O": "#FFFF00",
    "S": "#00FF00",
    "T": "#800080",
    "Z": "#FF0000",
}


class Tetromino:
    def __init__(self, shape_key):
        self.shape_key = shape_key
        self.blocks = SHAPES[shape_key][:]
        self.x = COLUMNS // 2 - 2
        self.y = 0

    def rotated(self):
        rotated_blocks = [(-y, x) for x, y in self.blocks]
        min_x = min(bx for bx, _ in rotated_blocks)
        min_y = min(by for _, by in rotated_blocks)
        normalized = [(bx - min_x, by - min_y) for bx, by in rotated_blocks]
        result = Tetromino(self.shape_key)
        result.blocks = normalized
        result.x, result.y = self.x, self.y
        return result


class Tetris:
    def __init__(self, root):
        self.root = root
        self.root.title("俄罗斯方块（方向键移动，上键旋转，空格快速下落）")
        self.canvas = tk.Canvas(
            root,
            width=COLUMNS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg="black",
        )
        self.canvas.pack()

        self.grid = [[None for _ in range(COLUMNS)] for _ in range(ROWS)]
        self.current = None
        self.game_over = False
        self.score = 0

        self.score_label = tk.Label(root, text="得分：0", font=("Arial", 14))
        self.score_label.pack(pady=5)

        root.bind("<Left>", self.move_left)
        root.bind("<Right>", self.move_right)
        root.bind("<Down>", self.move_down)
        root.bind("<Up>", self.rotate)
        root.bind("<space>", self.hard_drop)

        self.spawn_new()
        self.tick()

    def spawn_new(self):
        shape_key = random.choice(list(SHAPES.keys()))
        self.current = Tetromino(shape_key)
        if not self.is_valid_position(self.current, dx=0, dy=0):
            self.game_over = True
            self.show_game_over()

    def is_valid_position(self, tetromino, dx, dy):
        for bx, by in tetromino.blocks:
            x = tetromino.x + bx + dx
            y = tetromino.y + by + dy
            if x < 0 or x >= COLUMNS or y < 0 or y >= ROWS:
                return False
            if self.grid[y][x] is not None:
                return False
        return True

    def place_current(self):
        color = COLORS[self.current.shape_key]
        for bx, by in self.current.blocks:
            x = self.current.x + bx
            y = self.current.y + by
            if 0 <= y < ROWS and 0 <= x < COLUMNS:
                self.grid[y][x] = color
        self.clear_lines()
        self.spawn_new()

    def clear_lines(self):
        new_grid = [row for row in self.grid if any(cell is None for cell in row)]
        cleared = ROWS - len(new_grid)
        if cleared > 0:
            for _ in range(cleared):
                new_grid.insert(0, [None for _ in range(COLUMNS)])
            self.grid = new_grid
            self.score += cleared * 100
            self.score_label.config(text=f"得分：{self.score}")

    def move_left(self, event=None):
        if self.game_over:
            return
        if self.is_valid_position(self.current, dx=-1, dy=0):
            self.current.x -= 1
            self.draw()

    def move_right(self, event=None):
        if self.game_over:
            return
        if self.is_valid_position(self.current, dx=1, dy=0):
            self.current.x += 1
            self.draw()

    def move_down(self, event=None):
        if self.game_over:
            return
        if self.is_valid_position(self.current, dx=0, dy=1):
            self.current.y += 1
        else:
            self.place_current()
        self.draw()

    def hard_drop(self, event=None):
        if self.game_over:
            return
        while self.is_valid_position(self.current, dx=0, dy=1):
            self.current.y += 1
        self.place_current()
        self.draw()

    def rotate(self, event=None):
        if self.game_over:
            return
        rotated = self.current.rotated()
        if self.is_valid_position(rotated, dx=0, dy=0):
            self.current = rotated
            self.draw()

    def tick(self):
        if not self.game_over:
            self.move_down()
            self.root.after(SPEED_MS, self.tick)

    def draw(self):
        self.canvas.delete("all")
        for y in range(ROWS):
            for x in range(COLUMNS):
                color = self.grid[y][x]
                if color:
                    self.draw_cell(x, y, color)
        if self.current and not self.game_over:
            color = COLORS[self.current.shape_key]
            for bx, by in self.current.blocks:
                x = self.current.x + bx
                y = self.current.y + by
                self.draw_cell(x, y, color)

        for i in range(COLUMNS + 1):
            x = i * CELL_SIZE
            self.canvas.create_line(x, 0, x, ROWS * CELL_SIZE, fill="#333333")
        for j in range(ROWS + 1):
            y = j * CELL_SIZE
            self.canvas.create_line(0, y, COLUMNS * CELL_SIZE, y, fill="#333333")

    def draw_cell(self, x, y, color):
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        x2 = x1 + CELL_SIZE
        y2 = y1 + CELL_SIZE
        self.canvas.create_rectangle(
            x1, y1, x2, y2, fill=color, outline="#111111", width=1
        )

    def show_game_over(self):
        self.canvas.create_text(
            COLUMNS * CELL_SIZE / 2,
            ROWS * CELL_SIZE / 2,
            text="游戏结束",
            fill="white",
            font=("Arial", 24),
        )


def main():
    root = tk.Tk()
    Tetris(root)
    root.mainloop()


if __name__ == "__main__":
    main()
