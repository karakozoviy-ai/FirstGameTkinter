from Imports import *
from AnotherClass import *


class TankGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Танчики - Игрок vs Компьютер")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(self.root, width=800, height=600, bg='lightgreen')
        self.canvas.pack()

        # Создаем ссылку на игру в canvas
        self.canvas.game = self
        self.canvas.obstacles = []

        # Создание препятствий
        self.create_obstacles()

        # Создание танков
        self.tank1 = self.create_tank_in_area(is_player=True)

        # Создаем 5 вражеских танков
        self.enemy_tanks = []
        for i in range(5):
            enemy_tank = self.create_tank_in_area(is_player=False)
            self.enemy_tanks.append(enemy_tank)

        # Все танки в одном списке для удобства
        self.tanks = [self.tank1] + self.enemy_tanks
        self.player_tank = self.tank1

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
                                                   text="Управление: WASD/ФЫВЦ - движение, SPACE - стрельба",
                                                   font=("Arial", 12),
                                                   fill="darkblue")

        # Флаг работы игры
        self.game_loop_running = True

    def run(self):
        # Простой обработчик закрытия
        self.root.protocol("WM_DELETE_WINDOW", self.safe_close)

        # ЗАПУСКАЕМ ИГРОВОЙ ЦИКЛ СРАЗУ
        self.game_loop()

        # Запускаем главный цикл
        self.root.mainloop()

    def safe_close(self):
        """Безопасное закрытие игры"""
        self.game_loop_running = False
        self.root.destroy()

    def game_loop(self):
        """Основной игровой цикл"""
        if not self.game_loop_running:
            return

        try:
            if not self.root.winfo_exists():
                return

            # Обработка движения игрока (используем действия вместо клавиш)
            if 'left' in self.keys_pressed:
                self.player_tank.move("left")
            if 'right' in self.keys_pressed:
                self.player_tank.move("right")
            if 'up' in self.keys_pressed:
                self.player_tank.move("up")
            if 'down' in self.keys_pressed:
                self.player_tank.move("down")
            if 'shoot' in self.keys_pressed:
                if len(self.player_tank.bullets) < 3:
                    self.player_tank.shoot()
                self.keys_pressed.discard('shoot')

            # ИИ всех вражеских танков
            for enemy_tank in self.enemy_tanks:
                enemy_tank.ai_move(self.player_tank)

            # Проверка столкновений
            self.check_collisions()

            # Проверка условий окончания игры
            if self.check_game_over():
                return

            # Обновление счета
            self.update_score_display()

            if self.game_loop_running:
                self.root.after(30, self.game_loop)

        except Exception as e:
            pass

    def create_tank_in_area(self, is_player=True):
        """Создает танк в указанной области без пересечения с препятствиями"""
        max_attempts = 50

        for attempt in range(max_attempts):
            if is_player:
                # Игрок - левая половина экрана
                x = random.randint(50, 350)
                y = random.randint(50, 550)
                color = 'blue'
                controls = ['a', 'd', 'w', 's', 'space']
            else:
                # Враги - правая половина экрана, равномерно распределяем
                x = random.randint(400, 750)
                y = random.randint(50, 550)
                # Разные цвета для врагов для разнообразия
                colors = ['red', 'darkred', 'maroon', 'firebrick', 'crimson']
                color = colors[random.randint(0, len(colors) - 1)]
                controls = ['Left', 'Right', 'Up', 'Down', 'Return']

            # Проверяем, не пересекается ли позиция с препятствиями
            if not self.check_position_collision(x, y, 25):
                # Для врагов дополнительно проверяем расстояние до других танков
                if not is_player:
                    too_close = False
                    for existing_tank in self.enemy_tanks:
                        if hasattr(existing_tank, 'x'):
                            distance = ((x - existing_tank.x) ** 2 + (y - existing_tank.y) ** 2) ** 0.5
                            if distance < 80:  # Минимальное расстояние между врагами
                                too_close = True
                                break
                    if too_close:
                        continue

                return Tank(self.canvas, x, y, color, controls, is_computer=not is_player)

        # Резервные позиции
        if is_player:
            return Tank(self.canvas, 100, 100, 'blue', ['a', 'd', 'w', 's', 'space'])
        else:
            return Tank(self.canvas, 400 + random.randint(0, 350), random.randint(50, 550),
                        'red', ['Left', 'Right', 'Up', 'Down', 'Return'], is_computer=True)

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
        """Возвращает текущее время в миллисекундах"""
        try:
            return self.root.tk.call('clock', 'milliseconds') - self.start_time
        except:
            return 0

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
        """Настройка управления"""
        self.keys_pressed = set()

        # Привязываем по keycode (наиболее надежно)
        self.root.bind('<KeyPress>', self.on_key_press)
        self.root.bind('<KeyRelease>', self.on_key_release)
        self.root.focus_set()

    def on_key_press(self, event):
        """Обработка нажатия по keycode"""
        # Keycodes для WASD и стрелок
        keycode_to_action = {
            65: 'left', 68: 'right', 87: 'up', 83: 'down',  # A, D, W, S
            37: 'left', 39: 'right', 38: 'up', 40: 'down',  # Стрелки
            32: 'shoot',  # Пробел
            # Русская раскладка использует те же keycodes что и английская
            # Ф -> A (65), Ы -> S (83), В -> D (68), Ц -> W (87)
        }

        action = keycode_to_action.get(event.keycode)
        if action:
            self.keys_pressed.add(action)

    def on_key_release(self, event):
        """Обработка отпускания по keycode"""
        keycode_to_action = {
            65: 'left', 68: 'right', 87: 'up', 83: 'down',
            37: 'left', 39: 'right', 38: 'up', 40: 'down',
            32: 'shoot',
        }

        action = keycode_to_action.get(event.keycode)
        if action and action in self.keys_pressed:
            self.keys_pressed.remove(action)

    def key_press_special(self, key):
        """Обработка нажатия специальных клавиш"""
        self.keys_pressed.add(key)

    def key_release_special(self, key):
        """Обработка отпускания специальных клавиш"""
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
        """Обновление отображения счета"""
        kills_to_win = 25 - self.player_score
        self.canvas.itemconfig(self.score_display,
                               text=f"Убийств до победы: {kills_to_win} | Смертей: {self.computer_score}/10")

    def check_collisions(self):
        """Проверка всех столкновений"""
        # Проверка столкновений пуль с танками
        for tank in self.tanks:
            for bullet in list(tank.bullets):
                if not bullet.move():
                    if bullet in tank.bullets:
                        tank.bullets.remove(bullet)
                    continue

                # Проверка попадания в другие танки
                for target_tank in self.tanks:
                    if target_tank != tank:
                        distance = ((bullet.x - target_tank.x) ** 2 +
                                    (bullet.y - target_tank.y) ** 2) ** 0.5
                        if distance < 25:  # радиус попадания
                            self.canvas.delete(bullet.id)
                            if bullet in tank.bullets:
                                tank.bullets.remove(bullet)

                            # Обновление счета
                            if tank == self.player_tank and target_tank in self.enemy_tanks:
                                self.player_score += 1
                                self.update_score_display()
                                self.respawn_tank(target_tank)
                                return
                            elif tank in self.enemy_tanks and target_tank == self.player_tank:
                                self.computer_score += 1
                                self.update_score_display()
                                self.respawn_tank(target_tank)
                                return

        # Проверка столкновения игрока с вражескими танками
        for enemy_tank in self.enemy_tanks:
            distance = ((self.player_tank.x - enemy_tank.x) ** 2 +
                        (self.player_tank.y - enemy_tank.y) ** 2) ** 0.5
            if distance < 30:  # радиус столкновения танков
                self.computer_score += 1
                self.update_score_display()
                self.respawn_tank(self.player_tank)
                self.respawn_tank(enemy_tank)
                return

    def respawn_tank(self, tank):
        """Перемещает танк в случайную позицию в своей половине экрана"""
        is_player = (tank == self.player_tank)

        for attempt in range(20):
            if is_player:
                new_x = random.randint(50, 350)
                new_y = random.randint(50, 550)
            else:
                new_x = random.randint(400, 750)
                new_y = random.randint(50, 550)

            # Проверяем, что позиция свободна от препятствий
            if not self.check_position_collision(new_x, new_y, 25):
                # Для врагов проверяем расстояние до других врагов
                if not is_player:
                    too_close = False
                    for other_enemy in self.enemy_tanks:
                        if other_enemy != tank and hasattr(other_enemy, 'x'):
                            distance = ((new_x - other_enemy.x) ** 2 + (new_y - other_enemy.y) ** 2) ** 0.5
                            if distance < 60:
                                too_close = True
                                break
                    if too_close:
                        continue

                tank.x = new_x
                tank.y = new_y
                tank.update_position()
                return

        # Резервные позиции
        if is_player:
            tank.x, tank.y = 100, 100
        else:
            tank.x, tank.y = 400 + random.randint(0, 350), random.randint(50, 550)
        tank.update_position()

    def check_game_over(self):
        """Проверка условий окончания игры"""
        # Если игрок набрал 25 очков - победа
        if self.player_score >= 25:
            self.show_game_over("ПОБЕДА! Игрок уничтожил 25 врагов!")
            return True

        # Если компьютер набрал 10 очков - поражение
        if self.computer_score >= 10:
            self.show_game_over("ПОРАЖЕНИЕ! Враги победили!")
            return True

        return False

    def show_game_over(self, message):
        """Показывает сообщение об окончании игры"""
        self.game_loop_running = False
        self.canvas.create_text(400, 300, text=message,
                                font=("Arial", 24), fill="white")
        self.canvas.create_text(400, 350, text="Закройте окно для выхода",
                                font=("Arial", 16), fill="white")


# Запуск игры
if __name__ == "__main__":
    game = TankGame()
    game.run()
