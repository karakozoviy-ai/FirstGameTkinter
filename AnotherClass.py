from Imports import *

class Tank:
    def __init__(self, canvas, x, y, color, controls, is_computer=False):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.color = color
        self.width = 30
        self.height = 20
        self.direction = 0  # угол в градусах (0 - вправо)
        self.speed = 3
        self.bullets = []
        self.controls = controls
        self.is_computer = is_computer
        self.last_shot_time = 0
        self.shot_cooldown = 1000  # миллисекунды между выстрелами
        self.last_decision_time = 0
        self.decision_interval = 500  # миллисекунды между принятием решений
        self.target_direction = None
        self.current_action = None
        self.action_duration = 0
        self.max_action_duration = 2000  # максимальная длительность действия

        # Создание элементов танка
        self.body = canvas.create_rectangle(x - self.width // 2, y - self.height // 2,
                                            x + self.width // 2, y + self.height // 2,
                                            fill=color)
        self.gun = canvas.create_line(x, y, x + 20, y, width=3, fill=color)

    def move(self, direction):
        if direction == "left":
            self.direction = 180
        elif direction == "right":
            self.direction = 0
        elif direction == "up":
            self.direction = 90
        elif direction == "down":
            self.direction = 270

        dx = self.speed * cos(radians(self.direction))
        dy = -self.speed * sin(radians(self.direction))

        new_x = self.x + dx
        new_y = self.y + dy

        # Проверка столкновений с препятствиями
        if not self.check_obstacle_collision(new_x, new_y):
            self.x = max(20, min(780, new_x))
            self.y = max(20, min(580, new_y))

        self.update_position()

    def get_direction_to_player(self, player_tank):
        """Определяет какое направление движения нужно чтобы повернуться к игроку"""
        dx = player_tank.x - self.x
        dy = player_tank.y - self.y

        # Определяем основное направление к игроку
        if abs(dx) > abs(dy):
            # Игрок больше по горизонтали
            if dx > 0:
                return "right"  # Игрок справа
            else:
                return "left"  # Игрок слева
        else:
            # Игрок больше по вертикали
            if dy > 0:
                return "down"  # Игрок снизу
            else:
                return "up"  # Игрок сверху

    def get_free_directions(self):
        """Возвращает список свободных направлений для движения"""
        free_directions = []

        # Проверяем все 4 направления с небольшим запасом
        test_positions = {
            "left": (self.x - self.speed - 5, self.y),
            "right": (self.x + self.speed + 5, self.y),
            "up": (self.x, self.y - self.speed - 5),
            "down": (self.x, self.y + self.speed + 5)
        }

        for direction, (test_x, test_y) in test_positions.items():
            # Проверяем границы экрана с запасом
            if (25 <= test_x <= 775 and 25 <= test_y <= 575):
                # Проверяем препятствия
                if not self.check_obstacle_collision(test_x, test_y):
                    free_directions.append(direction)

        return free_directions

    def is_stuck(self):
        """Проверяет, не застрял ли танк (очень мало свободных направлений)"""
        free_directions = self.get_free_directions()
        return len(free_directions) <= 1  # Застрял если осталось 0-1 направлений

    def is_player_in_sight(self, player_tank, angle_tolerance=25):
        """Проверяет, находится ли игрок на прицеле"""
        try:
            # Вычисляем угол к игроку
            dx = player_tank.x - self.x
            dy = player_tank.y - self.y

            # Если игрок очень близко - считаем что на прицеле
            distance = ((dx) ** 2 + (dy) ** 2) ** 0.5
            if distance < 50:
                return True

            # Определяем в каком направлении должен быть повернут танк чтобы стрелять в игрока
            needed_direction = None
            if abs(dx) > abs(dy):  # Игрок больше по горизонтали
                if dx > 0:
                    needed_direction = 0  # Вправо
                else:
                    needed_direction = 180  # Влево
            else:  # Игрок больше по вертикали
                if dy > 0:
                    needed_direction = 270  # Вниз
                else:
                    needed_direction = 90  # Вверх

            # Проверяем совпадение направлений
            direction_diff = abs(needed_direction - self.direction)
            # Учитываем циклическую природу углов (0° и 360° это одно и то же)
            if direction_diff > 180:
                direction_diff = 360 - direction_diff

            return direction_diff <= angle_tolerance

        except:
            return False

    def has_clear_shot(self, player_tank):
        """Проверяет, есть ли прямая видимость до игрока"""
        # Простая проверка - считаем что видимость всегда есть
        # (можно усложнить позже если нужно)
        return True

    def smooth_turn_to_player(self, player_tank, free_directions):
        """Плавно поворачивается к игроку если это возможно"""
        target_angle = self.calculate_angle_to_target(player_tank.x, player_tank.y)
        angle_diff = (target_angle - self.direction + 180) % 360 - 180

        # Поворачиваемся только если разница значительная и поворот возможен
        if abs(angle_diff) > 30:
            if angle_diff > 0 and "right" in free_directions:
                return "right"
            elif "left" in free_directions:
                return "left"

        return None

    def is_colliding_with_obstacle_or_wall(self):
        """Проверяет, столкнулся ли танк с препятствием или стенкой"""
        # Проверяем выход за границы с запасом
        if self.x <= 25 or self.x >= 775 or self.y <= 25 or self.y >= 575:
            return True

        # Проверяем столкновение с препятствиями с небольшим запасом
        return (self.check_obstacle_collision(self.x - 2, self.y) or
                self.check_obstacle_collision(self.x + 2, self.y) or
                self.check_obstacle_collision(self.x, self.y - 2) or
                self.check_obstacle_collision(self.x, self.y + 2))

    def check_obstacle_collision(self, x, y):
        """Проверка столкновения с препятствиями"""
        try:
            # Проверяем, существует ли canvas
            if not self.canvas.winfo_exists():
                return False

            for obstacle in self.canvas.obstacles:
                coords = self.canvas.coords(obstacle)
                if (x - self.width // 2 < coords[2] and x + self.width // 2 > coords[0] and
                        y - self.height // 2 < coords[3] and y + self.height // 2 > coords[1]):
                    return True
            return False
        except:
            return False

    def update_position(self):
        """Обновление позиции танка"""
        try:
            if not self.canvas.winfo_exists():
                return

            # Обновление позиции корпуса
            self.canvas.coords(self.body,
                               self.x - self.width // 2, self.y - self.height // 2,
                               self.x + self.width // 2, self.y + self.height // 2)

            # Обновление позиции пушки
            gun_length = 20
            gun_x = self.x + gun_length * cos(radians(self.direction))
            gun_y = self.y - gun_length * sin(radians(self.direction))
            self.canvas.coords(self.gun, self.x, self.y, gun_x, gun_y)
        except:
            pass

    def shoot(self):
        # Используем game вместо master
        current_time = self.canvas.game.get_current_time()
        if current_time - self.last_shot_time > self.shot_cooldown:
            self.last_shot_time = current_time
            bullet_speed = 7
            start_x = self.x + 25 * cos(radians(self.direction))
            start_y = self.y - 25 * sin(radians(self.direction))

            bullet = Bullet(self.canvas, start_x, start_y, self.direction, bullet_speed, self.color)
            self.bullets.append(bullet)
            return bullet
        return None

    def calculate_angle_to_target(self, target_x, target_y):
        """Вычисление угла к цели"""
        try:
            dx = target_x - self.x
            dy = target_y - self.y

            # Вычисляем угол в радианах, затем переводим в градусы
            angle_rad = atan2(dy, dx)
            angle_deg = degrees(angle_rad)

            # Нормализуем угол от 0 до 360
            if angle_deg < 0:
                angle_deg += 360

            return angle_deg
        except:
            return 0

    def ai_decision(self, player_tank):
        if not self.is_computer:
            return "stay"

        try:
            current_time = self.canvas.game.get_current_time()

            # ★★★ ПРИОРИТЕТ 1: Стрельба ★★★
            if self.is_player_in_sight(player_tank, angle_tolerance=30) and len(self.bullets) < 2:
                if current_time - self.last_shot_time > self.shot_cooldown:
                    self.current_action = "shoot"
                    self.action_duration = 500
                    self.last_decision_time = current_time
                    return "shoot"

            # ★★★ ПРИОРИТЕТ 2: Если текущее действие еще длится - продолжаем ★★★
            if (self.current_action and
                    current_time - self.last_decision_time < self.action_duration and
                    self.current_action != "shoot"):
                return self.current_action

            self.last_decision_time = current_time

            # ★★★ ПРИОРИТЕТ 3: Если столкнулся - уходим ★★★
            if self.is_colliding_with_obstacle_or_wall():
                free_directions = self.get_free_directions()
                if free_directions:
                    chosen = random.choice(free_directions)
                    self.current_action = chosen
                    self.action_duration = 1000
                    return chosen

            # ★★★ ПРИОРИТЕТ 4: ПОВОРОТ К ИГРОКУ ★★★
            free_directions = self.get_free_directions()
            if not free_directions:
                self.current_action = "stay"
                self.action_duration = 600
                return "stay"

            # Определяем какое направление нужно чтобы смотреть на игрока
            needed_direction = self.get_direction_to_player(player_tank)

            # Если танк не смотрит в нужном направлении - поворачиваемся
            current_direction_name = None
            if self.direction == 0:
                current_direction_name = "right"
            elif self.direction == 90:
                current_direction_name = "up"
            elif self.direction == 180:
                current_direction_name = "left"
            elif self.direction == 270:
                current_direction_name = "down"

            if needed_direction != current_direction_name and needed_direction in free_directions:
                self.current_action = needed_direction
                self.action_duration = 800
                return needed_direction

            # ★★★ ПРИОРИТЕТ 5: Движение к игроку ★★★
            distance = ((self.x - player_tank.x) ** 2 + (self.y - player_tank.y) ** 2) ** 0.5

            # Выбираем направление движения
            if distance > 150:  # Приближаемся
                if needed_direction in free_directions:
                    chosen = needed_direction
                else:
                    # Двигаемся в любом свободном направлении
                    chosen = random.choice(free_directions)
            else:  # Маневрируем или отступаем
                if distance < 80:  # Слишком близко - отступаем
                    # Противоположное направление
                    opposite_directions = {
                        "up": "down", "down": "up",
                        "left": "right", "right": "left"
                    }
                    retreat_direction = opposite_directions.get(needed_direction, needed_direction)
                    if retreat_direction in free_directions:
                        chosen = retreat_direction
                    else:
                        chosen = random.choice(free_directions)
                else:
                    # Случайное маневрирование
                    chosen = random.choice(free_directions)

            self.action_duration = random.randint(1000, 1800)
            self.current_action = chosen
            return chosen

        except Exception as e:
            return "stay"

    def is_player_on_line(self, player_tank, tolerance=50):
        """Проверяет, находится ли игрок на одной линии с танком (горизонтально или вертикально)"""
        # Горизонтальная линия (примерно одинаковый Y) - танк может стрелять влево/вправо
        if abs(self.y - player_tank.y) < tolerance:
            # Проверяем, что игрок действительно слева или справа
            if (player_tank.x < self.x and self.direction == 180) or \
                    (player_tank.x > self.x and self.direction == 0):
                return True

        # Вертикальная линия (примерно одинаковый X) - танк может стрелять вверх/вниз
        if abs(self.x - player_tank.x) < tolerance:
            # Проверяем, что игрок действительно сверху или снизу
            if (player_tank.y < self.y and self.direction == 90) or \
                    (player_tank.y > self.y and self.direction == 270):
                return True

        return False

    def ai_move(self, player_tank):
        if not self.is_computer:
            return

        try:
            action = self.ai_decision(player_tank)

            if action == "shoot":
                self.shoot()
            elif action in ["left", "right", "up", "down"]:
                self.move(action)
            # Для "stay" ничего не делаем

        except Exception as e:
            pass


class Bullet:
    def __init__(self, canvas, x, y, direction, speed, color):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.radius = 4
        self.id = canvas.create_oval(x - self.radius, y - self.radius,
                                     x + self.radius, y + self.radius,
                                     fill=color)

    def move(self):
        try:
            # Проверяем, существует ли canvas
            if not self.canvas.winfo_exists():
                return False

            dx = self.speed * cos(radians(self.direction))
            dy = -self.speed * sin(radians(self.direction))

            self.x += dx
            self.y += dy
            self.canvas.coords(self.id,
                               self.x - self.radius, self.y - self.radius,
                               self.x + self.radius, self.y + self.radius)

            # Проверка столкновения с препятствиями
            for obstacle in self.canvas.obstacles:
                coords = self.canvas.coords(obstacle)
                if (self.x > coords[0] and self.x < coords[2] and
                        self.y > coords[1] and self.y < coords[3]):
                    self.canvas.delete(self.id)
                    return False

            # Проверка выхода за границы
            if (self.x < 0 or self.x > 800 or
                    self.y < 0 or self.y > 600):
                self.canvas.delete(self.id)
                return False
            return True
        except:
            return False