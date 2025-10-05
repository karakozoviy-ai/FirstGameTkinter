from Imports import *
from AnotherClass import *


class TankGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Танчики - Игрок vs Компьютер")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(self.root, width=800, height=600, bg='lightgreen')
        self.canvas.pack()

        # Добавляем препятствия в canvas для доступа из других классов
        self.canvas.obstacles = []
        self.canvas.master = self

        # Создание препятствий
        self.create_obstacles()

        # Создание танков
        self.tank1 = self.create_tank_in_area(is_player=True)
        self.tank2 = self.create_tank_in_area(is_player=False)

        self.tanks = [self.tank1, self.tank2]
        self.player_tank = self.tank1
        self.computer_tank = self.tank2

        # Время начала игры
        self.start_time = self.root.tk.call('clock', 'milliseconds')

        # Привязка клавиш
        self.setup_controls()

        # Счет
        self.player_score = 0
        self.computer_score = 0
        self.score_display = self.canvas.create_text(400, 20,
                                                     text="Игрок: 0 - Компьютер: 0",
                                                     font=("Arial", 14),
                                                     fill="black")

        # Инструкция
        self.instruction = self.canvas.create_text(400, 580,
                                                   text="Управление: WASD - движение, SPACE - стрельба",
                                                   font=("Arial", 12),
                                                   fill="darkblue")

        # Флаг работы игры (но НЕ запускаем game_loop здесь!)
        self.game_loop_running = False

    def run(self):
        """Запускает главный цикл игры"""
        try:
            self.game_loop_running = True
            self.game_loop()
            self.root.mainloop()
        except Exception as e:
            # Игнорируем все ошибки при закрытии
            if "destroy" in str(e) or "children" in str(e):
                pass
            else:
                raise e

    def game_loop(self):
        """Основной игровой цикл"""
        # Проверяем, существует ли еще canvas и окно
        try:
            if not self.root.winfo_exists():
                return
        except:
            return

        if not self.game_loop_running:
            return

        # Обработка движения игрока
        if 'a' in self.keys_pressed:
            self.player_tank.move("left")
        if 'd' in self.keys_pressed:
            self.player_tank.move("right")
        if 'w' in self.keys_pressed:
            self.player_tank.move("up")
        if 's' in self.keys_pressed:
            self.player_tank.move("down")
        if 'space' in self.keys_pressed:
            if len(self.player_tank.bullets) < 3:
                self.player_tank.shoot()
            self.keys_pressed.discard('space')

        # ИИ компьютера
        self.computer_tank.ai_move(self.player_tank)

        # Проверка столкновений
        self.check_collisions()

        # Продолжение игрового цикла
        if self.game_loop_running:
            self.root.after(30, self.game_loop)

    def create_tank_in_area(self, is_player=True):
        """Создает танк в указанной области без пересечения с препятствиями"""
        max_attempts = 50  # Максимальное количество попыток найти свободное место

        for attempt in range(max_attempts):
            if is_player:
                # Игрок - левая половина экрана
                x = random.randint(50, 400 - 25)
                y = random.randint(50, 550)
                color = 'blue'
                controls = ['a', 'd', 'w', 's', 'space']
            else:
                # Компьютер - правая половина экрана
                x = random.randint(400 + 25, 750)
                y = random.randint(50, 550)
                color = 'red'
                controls = ['Left', 'Right', 'Up', 'Down', 'Return']

            # Проверяем, не пересекается ли позиция с препятствиями
            if not self.check_position_collision(x, y, 25):  # 25 - радиус танка
                return Tank(self.canvas, x, y, color, controls, is_computer=not is_player)

        # Если не нашли свободное место после всех попыток, используем дефолтные позиции
        if is_player:
            return Tank(self.canvas, 100, 100, 'blue', ['a', 'd', 'w', 's', 'space'])
        else:
            return Tank(self.canvas, 700, 500, 'red', ['Left', 'Right', 'Up', 'Down', 'Return'], is_computer=True)

    def check_position_collision(self, x, y, radius):
        """Проверяет, пересекается ли позиция с каким-либо препятствием"""
        for obstacle in self.canvas.obstacles:
            coords = self.canvas.coords(obstacle)
            # Проверяем пересечение круга (танк) с прямоугольником (препятствие)
            closest_x = max(coords[0], min(x, coords[2]))
            closest_y = max(coords[1], min(y, coords[3]))

            distance = ((x - closest_x) ** 2 + (y - closest_y) ** 2) ** 0.5
            if distance < radius:
                return True
        return False

    def get_current_time(self):
        return self.root.tk.call('clock', 'milliseconds') - self.start_time

    def create_obstacles(self):
        # Создание случайных препятствий
        self.canvas.obstacles = []
        num_obstacles = random.randint(8, 12)  # Случайное количество препятствий

        for _ in range(num_obstacles):
            # Случайные размеры препятствий
            width = random.randint(30, 80)
            height = random.randint(30, 80)

            # Случайная позиция в пределах окна (с учетом границ)
            x = random.randint(width // 2 + 10, 800 - width // 2 - 10)
            y = random.randint(height // 2 + 10, 600 - height // 2 - 10)

            # Проверка, что препятствие не пересекается с начальными позициями танков
            tank1_distance = ((x - 100) ** 2 + (y - 100) ** 2) ** 0.5
            tank2_distance = ((x - 700) ** 2 + (y - 500) ** 2) ** 0.5

            # Если слишком близко к танкам, генерируем новую позицию
            if tank1_distance < 100 or tank2_distance < 100:
                x = random.randint(width // 2 + 10, 800 - width // 2 - 10)
                y = random.randint(height // 2 + 10, 600 - height // 2 - 10)

            # Случайный цвет для разнообразия
            colors = ['gray', 'darkgray', 'dimgray', 'slategray']
            color = random.choice(colors)

            obstacle = self.canvas.create_rectangle(x - width // 2, y - height // 2,
                                                    x + width // 2, y + height // 2,
                                                    fill=color, outline='black', width=2)
            self.canvas.obstacles.append(obstacle)

    def setup_controls(self):
        self.root.bind('<KeyPress>', self.key_press)
        self.root.bind('<KeyRelease>', self.key_release)

        # Явная привязка конкретных клавиш
        self.root.bind('a', lambda e: self.key_press_special('a'))
        self.root.bind('d', lambda e: self.key_press_special('d'))
        self.root.bind('w', lambda e: self.key_press_special('w'))
        self.root.bind('s', lambda e: self.key_press_special('s'))
        self.root.bind('<space>', lambda e: self.key_press_special('space'))

        self.root.bind('<KeyRelease-a>', lambda e: self.key_release_special('a'))
        self.root.bind('<KeyRelease-d>', lambda e: self.key_release_special('d'))
        self.root.bind('<KeyRelease-w>', lambda e: self.key_release_special('w'))
        self.root.bind('<KeyRelease-s>', lambda e: self.key_release_special('s'))
        self.root.bind('<KeyRelease-space>', lambda e: self.key_release_special('space'))

        self.root.focus_set()
        self.keys_pressed = set()

    def key_press_special(self, key):
        self.keys_pressed.add(key)

    def key_release_special(self, key):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)

    def key_press(self, event):
        # Обрабатываем специальные клавиши отдельно
        if event.keysym in ['a', 'd', 'w', 's', 'space']:
            return

        # Для остальных клавиш используем стандартную обработку
        self.keys_pressed.add(event.keysym)

    def key_release(self, event):
        if event.keysym in self.keys_pressed:
            self.keys_pressed.remove(event.keysym)

    def update_score_display(self):
        self.canvas.itemconfig(self.score_display,
                               text=f"Игрок: {self.player_score} - Компьютер: {self.computer_score}")

    def check_collisions(self):
        # Проверка столкновений пуль с танками
        for tank in self.tanks:
            for bullet in list(tank.bullets):
                if not bullet.move():
                    if bullet in tank.bullets:
                        tank.bullets.remove(bullet)
                    continue

                # Проверка попадания в другой танк
                for target_tank in self.tanks:
                    if target_tank != tank:
                        distance = ((bullet.x - target_tank.x) ** 2 +
                                    (bullet.y - target_tank.y) ** 2) ** 0.5
                        if distance < 25:  # радиус попадания
                            self.canvas.delete(bullet.id)
                            if bullet in tank.bullets:
                                tank.bullets.remove(bullet)

                            # Обновление счета
                            if tank == self.player_tank:
                                self.player_score += 1
                            else:
                                self.computer_score += 1

                            self.update_score_display()
                            self.respawn_tank(target_tank)
                            return

    def respawn_tank(self, tank):
        """Перемещает танк в случайную позицию в своей половине экрана"""
        is_player = (tank == self.player_tank)

        for attempt in range(20):
            if is_player:
                # Игрок - левая половина экрана
                new_x = random.randint(50, 400 - 25)
                new_y = random.randint(50, 550)
            else:
                # Компьютер - правая половина экрана
                new_x = random.randint(400 + 25, 750)
                new_y = random.randint(50, 550)

            # Проверяем, что позиция свободна
            if not self.check_position_collision(new_x, new_y, 25):
                tank.x = new_x
                tank.y = new_y
                tank.update_position()
                return

        # Если не нашли свободное место, используем крайние позиции
        if is_player:
            tank.x, tank.y = 50, 50
        else:
            tank.x, tank.y = 750, 550
        tank.update_position()


# Запуск игры
if __name__ == "__main__":
    game = TankGame()
    game.run()
