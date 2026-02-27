import tkinter as tk

WIDTH = 960
HEIGHT = 540
GROUND_Y = HEIGHT - 60
GRAVITY = 0.85
MOVE_SPEED = 6
JUMP_SPEED = -16


class RectEntity:
    def __init__(self, x, y, w, h, color):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.color = color

    @property
    def left(self):
        return self.x

    @property
    def right(self):
        return self.x + self.w

    @property
    def top(self):
        return self.y

    @property
    def bottom(self):
        return self.y + self.h

    def intersects(self, other):
        return (
            self.left < other.right
            and self.right > other.left
            and self.top < other.bottom
            and self.bottom > other.top
        )


class Player(RectEntity):
    def __init__(self, x, y):
        super().__init__(x, y, 34, 46, "#e53935")
        self.vx = 0
        self.vy = 0
        self.on_ground = False


class Enemy(RectEntity):
    def __init__(self, x, y, patrol_left, patrol_right):
        super().__init__(x, y, 36, 30, "#6d4c41")
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.vx = 2

    def update(self):
        self.x += self.vx
        if self.x <= self.patrol_left or self.x + self.w >= self.patrol_right:
            self.vx *= -1


class Coin(RectEntity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, "#ffeb3b")
        self.collected = False


class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Python 2D Mario Mini Game")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#87ceeb")
        self.canvas.pack()

        self.keys = {"Left": False, "Right": False, "space": False}
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("r", self.on_restart)
        self.root.bind("R", self.on_restart)

        self.camera_x = 0
        self.level_width = 2500
        self.score = 0
        self.game_over = False
        self.win = False

        self.platforms = [
            RectEntity(0, GROUND_Y, self.level_width, 60, "#43a047"),
            RectEntity(260, 410, 160, 20, "#795548"),
            RectEntity(520, 350, 160, 20, "#795548"),
            RectEntity(840, 420, 150, 20, "#795548"),
            RectEntity(1100, 310, 160, 20, "#795548"),
            RectEntity(1380, 250, 180, 20, "#795548"),
            RectEntity(1700, 360, 160, 20, "#795548"),
            RectEntity(2050, 300, 180, 20, "#795548"),
        ]

        self.player = Player(80, GROUND_Y - 46)

        self.enemies = [
            Enemy(620, GROUND_Y - 30, 560, 760),
            Enemy(1240, GROUND_Y - 30, 1160, 1360),
            Enemy(1760, GROUND_Y - 30, 1680, 1880),
            Enemy(2120, GROUND_Y - 30, 2050, 2280),
        ]

        self.coins = [
            Coin(300, 380),
            Coin(560, 320),
            Coin(880, 390),
            Coin(1150, 280),
            Coin(1440, 220),
            Coin(1750, 330),
            Coin(2090, 270),
            Coin(2210, 270),
        ]

        self.goal = RectEntity(self.level_width - 80, GROUND_Y - 120, 30, 120, "#ffd54f")

        self.update()

    def on_key_press(self, event):
        key = event.keysym
        if key in ("Left", "Right"):
            self.keys[key] = True
        if key == "space":
            self.keys["space"] = True

    def on_key_release(self, event):
        key = event.keysym
        if key in ("Left", "Right"):
            self.keys[key] = False
        if key == "space":
            self.keys["space"] = False

    def reset(self):
        self.player = Player(80, GROUND_Y - 46)
        self.score = 0
        self.game_over = False
        self.win = False
        for coin in self.coins:
            coin.collected = False

    def update_player(self):
        self.player.vx = 0
        if self.keys["Left"]:
            self.player.vx = -MOVE_SPEED
        if self.keys["Right"]:
            self.player.vx = MOVE_SPEED
        if self.keys["space"] and self.player.on_ground:
            self.player.vy = JUMP_SPEED
            self.player.on_ground = False

        self.player.x += self.player.vx
        self.player.x = max(0, min(self.player.x, self.level_width - self.player.w))

        self.player.vy += GRAVITY
        self.player.y += self.player.vy
        self.player.on_ground = False

        for platform in self.platforms:
            if self.player.intersects(platform):
                if self.player.vy >= 0 and self.player.bottom - self.player.vy <= platform.top + 4:
                    self.player.y = platform.top - self.player.h
                    self.player.vy = 0
                    self.player.on_ground = True
                elif self.player.vy < 0 and self.player.top - self.player.vy >= platform.bottom - 4:
                    self.player.y = platform.bottom
                    self.player.vy = 0

        if self.player.y > HEIGHT + 120:
            self.game_over = True

    def update_world(self):
        for enemy in self.enemies:
            enemy.update()

            if self.player.intersects(enemy):
                stomp = self.player.vy > 3 and self.player.bottom - self.player.vy <= enemy.top + 8
                if stomp:
                    enemy.x = -999
                    self.player.vy = -10
                    self.score += 100
                else:
                    self.game_over = True

        for coin in self.coins:
            if not coin.collected and self.player.intersects(coin):
                coin.collected = True
                self.score += 10

        if self.player.intersects(self.goal):
            self.win = True

    def update_camera(self):
        target = self.player.x - WIDTH * 0.35
        self.camera_x = max(0, min(target, self.level_width - WIDTH))

    def draw_rect(self, rect):
        self.canvas.create_rectangle(
            rect.x - self.camera_x,
            rect.y,
            rect.x + rect.w - self.camera_x,
            rect.y + rect.h,
            fill=rect.color,
            width=0,
        )

    def render(self):
        self.canvas.delete("all")

        self.canvas.create_rectangle(0, 0, WIDTH, GROUND_Y, fill="#8fd3ff", width=0)
        self.canvas.create_rectangle(0, GROUND_Y, WIDTH, HEIGHT, fill="#4caf50", width=0)

        for platform in self.platforms:
            if platform.x + platform.w >= self.camera_x and platform.x <= self.camera_x + WIDTH:
                self.draw_rect(platform)

        for coin in self.coins:
            if not coin.collected:
                self.canvas.create_oval(
                    coin.x - self.camera_x,
                    coin.y,
                    coin.x + coin.w - self.camera_x,
                    coin.y + coin.h,
                    fill=coin.color,
                    outline="#fbc02d",
                    width=2,
                )

        for enemy in self.enemies:
            if enemy.x > -100 and enemy.x + enemy.w >= self.camera_x and enemy.x <= self.camera_x + WIDTH:
                self.draw_rect(enemy)

        self.draw_rect(self.goal)
        self.draw_rect(self.player)

        self.canvas.create_text(90, 30, text=f"Score: {self.score}", font=("Arial", 16, "bold"), fill="white")
        self.canvas.create_text(240, 30, text="← → 移动 | Space 跳跃", font=("Arial", 14), fill="white")

        if self.game_over:
            self.canvas.create_rectangle(200, 180, 760, 360, fill="#000000", stipple="gray50", width=0)
            self.canvas.create_text(480, 240, text="游戏结束", font=("Arial", 36, "bold"), fill="#ff5252")
            self.canvas.create_text(480, 290, text="按 R 重新开始", font=("Arial", 20), fill="white")

        if self.win:
            self.canvas.create_rectangle(200, 180, 760, 360, fill="#000000", stipple="gray50", width=0)
            self.canvas.create_text(480, 240, text="通关成功!", font=("Arial", 36, "bold"), fill="#ffee58")
            self.canvas.create_text(480, 290, text=f"最终得分: {self.score}  | 按 R 再玩一次", font=("Arial", 20), fill="white")

    def update(self):
        if self.root.focus_get() is None:
            self.canvas.focus_set()

        if not self.game_over and not self.win:
            self.update_player()
            self.update_world()
            self.update_camera()

        self.render()
        self.root.after(16, self.update)

    def on_restart(self, _event):
        if self.game_over or self.win:
            self.reset()


def main():
    root = tk.Tk()
    game = Game(root)
    game.canvas.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
