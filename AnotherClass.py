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

    def get_free_directions(self):
        """Возвращает список свободных направлений для движения"""
        free_directions = []

        # Проверяем все 4 направления
        test_positions = {
            "left": (self.x - self.speed, self.y),
            "right": (self.x + self.speed, self.y),
            "up": (self.x, self.y - self.speed),
            "down": (self.x, self.y + self.speed)
        }

        for direction, (test_x, test_y) in test_positions.items():
            # Проверяем границы экрана
            if (20 <= test_x <= 780 and 20 <= test_y <= 580):
                # Проверяем препятствия
                if not self.check_obstacle_collision(test_x, test_y):
                    free_directions.append(direction)

        return free_directions

    def is_player_in_sight(self, player_tank, angle_tolerance=15):
        """Проверяет, находится ли игрок на прицеле"""
        target_angle = self.calculate_angle_to_target(player_tank.x, player_tank.y)
        angle_diff = abs((target_angle - self.direction + 180) % 360 - 180)

        # Дополнительная проверка - нет ли препятствий между танками
        if not self.has_clear_shot(player_tank):
            return False

        return angle_diff <= angle_tolerance

    def has_clear_shot(self, player_tank):
        """Проверяет, есть ли прямая видимость до игрока (нет препятствий)"""
        # Проверяем несколько точек вдоль линии выстрела
        steps = 10
        for i in range(1, steps + 1):
            t = i / steps
            check_x = self.x + (player_tank.x - self.x) * t
            check_y = self.y + (player_tank.y - self.y) * t

            # Проверяем столкновение с препятствиями
            for obstacle in self.canvas.obstacles:
                coords = self.canvas.coords(obstacle)
                if (coords[0] <= check_x <= coords[2] and
                        coords[1] <= check_y <= coords[3]):
                    return False

        return True

    def is_colliding_with_obstacle_or_wall(self):
        """Проверяет, столкнулся ли танк с препятствием или стенкой"""
        # Проверяем выход за границы
        if self.x <= 20 or self.x >= 780 or self.y <= 20 or self.y >= 580:
            return True

        # Проверяем столкновение с препятствиями
        return self.check_obstacle_collision(self.x, self.y)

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

            # Если танк столкнулся с препятствием или стенкой - немедленно разворачиваемся
            if self.is_colliding_with_obstacle_or_wall():
                free_directions = self.get_free_directions()
                if free_directions:
                    chosen_direction = random.choice(free_directions)
                    self.current_action = chosen_direction
                    self.action_duration = 1000
                    self.last_decision_time = current_time
                    return chosen_direction

            # Проверяем, находится ли игрок на линии с танком (горизонтально или вертикально)
            is_on_same_line = self.is_player_on_line(player_tank)

            # Если игрок на линии и мы не смотрим в его сторону - быстрый разворот и выстрел
            if is_on_same_line and not self.is_player_in_sight(player_tank, angle_tolerance=30):
                # Определяем нужное направление для разворота к игроку
                target_angle = self.calculate_angle_to_target(player_tank.x, player_tank.y)
                angle_diff = (target_angle - self.direction + 180) % 360 - 180

                # Быстрый разворот
                if abs(angle_diff) > 90:
                    # Если нужно развернуться более чем на 90 градусов, выбираем кратчайший путь
                    if angle_diff > 0:
                        turn_action = "right"
                    else:
                        turn_action = "left"
                else:
                    # Малый разворот
                    if angle_diff > 10:
                        turn_action = "right"
                    elif angle_diff < -10:
                        turn_action = "left"
                    else:
                        turn_action = "shoot"  # Уже прицелились

                if turn_action in ["left", "right"]:
                    self.current_action = turn_action
                    self.action_duration = 200  # Короткий разворот
                    self.last_decision_time = current_time
                    return turn_action
                else:
                    # Стреляем сразу после разворота
                    if len(self.bullets) < 2 and current_time - self.last_shot_time > self.shot_cooldown:
                        self.current_action = "shoot"
                        self.action_duration = 500
                        self.last_decision_time = current_time
                        return "shoot"

            # Если игрок на прицеле - стреляем и останавливаем движение
            if self.is_player_in_sight(player_tank) and len(self.bullets) < 2:
                if current_time - self.last_shot_time > self.shot_cooldown:
                    self.current_action = "shoot"
                    self.action_duration = 500
                    self.last_decision_time = current_time
                    return "shoot"

            # Если текущее действие еще длится, продолжаем его
            if (self.current_action and
                    current_time - self.last_decision_time < self.action_duration):
                return self.current_action

            self.last_decision_time = current_time

            # Вычисление расстояния до игрока
            distance = ((self.x - player_tank.x) ** 2 + (self.y - player_tank.y) ** 2) ** 0.5

            # Вычисление угла к игроку
            target_angle = self.calculate_angle_to_target(player_tank.x, player_tank.y)

            # Разница между текущим направлением и нужным
            angle_diff = (target_angle - self.direction + 180) % 360 - 180

            actions = []

            # Тактика движения в зависимости от расстояния
            if distance > 300:
                if abs(angle_diff) > 30:
                    if angle_diff > 0:
                        actions.append("right")
                    else:
                        actions.append("left")
                else:
                    actions.append("up")

            elif distance > 150:
                if abs(angle_diff) > 45:
                    if angle_diff > 0:
                        actions.append("right")
                    else:
                        actions.append("left")
                else:
                    actions.extend(["up", "left", "right"])

            else:
                if distance < 100:
                    actions.append("down")
                actions.extend(["left", "right", "up", "down"])

            # Фильтруем действия - убираем те, которые ведут в препятствия
            free_directions = self.get_free_directions()
            valid_actions = [action for action in actions if action in free_directions]

            if not valid_actions and free_directions:
                valid_actions = free_directions

            valid_actions.append("stay")

            chosen_action = random.choice(valid_actions)

            self.action_duration = random.randint(800, 1500)
            self.current_action = chosen_action

            return chosen_action

        except Exception as e:
            return "stay"

    def is_player_on_line(self, player_tank, tolerance=40):
        """Проверяет, находится ли игрок на одной линии с танком (горизонтально или вертикально)"""
        # Горизонтальная линия (примерно одинаковый Y)
        if abs(self.y - player_tank.y) < tolerance:
            return True

        # Вертикальная линия (примерно одинаковый X)
        if abs(self.x - player_tank.x) < tolerance:
            return True

        return False

    def ai_move(self, player_tank):
        if not self.is_computer:
            return

        try:
            action = self.ai_decision(player_tank)

            if action == "shoot":
                # При стрельбе не двигаемся, только стреляем
                bullet = self.shoot()
            elif action and action != "stay":
                # Двигаемся только если действие не "shoot" и не "stay"
                self.move(action)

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