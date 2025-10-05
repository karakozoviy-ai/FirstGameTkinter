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

            # Решение о стрельбе - повысим вероятность
            if (abs(angle_diff) < 45 and distance < 400 and
                    len(self.bullets) < 2 and random.random() < 0.5):  # Увеличили вероятность до 0.5
                actions.append("shoot")

            # Решение о движении
            if distance > 250:  # Если далеко - приближаемся
                if abs(angle_diff) > 30:  # Уменьшили порог для поворота
                    # Сначала поворачиваемся к цели
                    if angle_diff > 0:
                        actions.append("right")
                    else:
                        actions.append("left")
                else:
                    # Двигаемся вперед
                    actions.append("up")
            else:  # Если близко - маневрируем
                move_choice = random.choice(["up", "down", "left", "right"])
                actions.append(move_choice)

                # Чаще отступаем
                if distance < 150 and random.random() < 0.6:
                    actions.append("down")

            # Всегда добавляем "stay" как запасной вариант
            actions.append("stay")

            # Выбираем случайное действие из доступных
            chosen_action = random.choice(actions)

            # Установка длительности действия
            self.action_duration = random.randint(500, 2000)  # Увеличили длительность
            self.current_action = chosen_action


            return chosen_action

        except Exception as e:
            print(f"Ошибка в ИИ: {e}")
            return "stay"

    def ai_move(self, player_tank):
        if not self.is_computer:
            return

        try:
            action = self.ai_decision(player_tank)

            if action and action != "stay":


                if action == "left":
                    self.move("left")
                elif action == "right":
                    self.move("right")
                elif action == "up":
                    self.move("up")
                elif action == "down":
                    self.move("down")
                elif action == "shoot":
                    bullet = self.shoot()



        except Exception as e:
            print(f"Ошибка в движении ИИ: {e}")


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