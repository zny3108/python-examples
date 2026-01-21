#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇小游戏
使用 pygame 库实现的经典贪吃蛇游戏

控制方式：
- 方向键（↑↓←→）或 WASD 控制蛇的移动方向
- 空格键：暂停/继续游戏
- R 键：游戏结束后重新开始
- ESC 键：退出游戏

作者：Claude
日期：2026-01-21
"""

import pygame
import random
import sys

# 初始化 pygame
pygame.init()

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)

# 游戏设置
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# 方向定义
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class Snake:
    """蛇类"""

    def __init__(self):
        self.reset()

    def reset(self):
        """重置蛇的状态"""
        # 蛇的初始位置（屏幕中央）
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grow = False

    def get_head_position(self):
        """获取蛇头位置"""
        return self.positions[0]

    def change_direction(self, direction):
        """改变方向（不能直接掉头）"""
        # 检查是否是相反方向
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.next_direction = direction

    def move(self):
        """移动蛇"""
        self.direction = self.next_direction
        head = self.get_head_position()
        new_head = (
            (head[0] + self.direction[0]) % GRID_WIDTH,
            (head[1] + self.direction[1]) % GRID_HEIGHT
        )

        # 检查是否撞到自己
        if new_head in self.positions[1:]:
            return False

        self.positions.insert(0, new_head)

        if not self.grow:
            self.positions.pop()
        else:
            self.grow = False

        return True

    def eat(self):
        """吃到食物"""
        self.grow = True

    def draw(self, surface):
        """绘制蛇"""
        for i, pos in enumerate(self.positions):
            rect = pygame.Rect(
                pos[0] * GRID_SIZE,
                pos[1] * GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE
            )
            # 蛇头用深绿色，身体用浅绿色
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(surface, color, rect)
            # 绘制边框
            pygame.draw.rect(surface, BLACK, rect, 1)


class Food:
    """食物类"""

    def __init__(self):
        self.position = (0, 0)
        self.randomize_position([])

    def randomize_position(self, snake_positions):
        """随机生成食物位置（避开蛇身）"""
        while True:
            self.position = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1)
            )
            if self.position not in snake_positions:
                break

    def draw(self, surface):
        """绘制食物"""
        rect = pygame.Rect(
            self.position[0] * GRID_SIZE,
            self.position[1] * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(surface, RED, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)


class Game:
    """游戏主类"""

    def __init__(self):
        # 创建窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('贪吃蛇小游戏')

        # 创建时钟
        self.clock = pygame.time.Clock()

        # 字体
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        # 初始化游戏对象
        self.snake = Snake()
        self.food = Food()

        # 游戏状态
        self.score = 0
        self.high_score = 0
        self.game_over = False
        self.paused = False
        self.speed = 10  # 游戏速度（每秒移动次数）

    def reset(self):
        """重置游戏"""
        self.snake.reset()
        self.food.randomize_position(self.snake.positions)
        self.score = 0
        self.game_over = False
        self.paused = False
        self.speed = 10

    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset()
                else:
                    # 方向控制
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.snake.change_direction(UP)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.snake.change_direction(DOWN)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.snake.change_direction(LEFT)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.snake.change_direction(RIGHT)
                    elif event.key == pygame.K_SPACE:
                        self.paused = not self.paused

        return True

    def update(self):
        """更新游戏状态"""
        if self.game_over or self.paused:
            return

        # 移动蛇
        if not self.snake.move():
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
            return

        # 检查是否吃到食物
        if self.snake.get_head_position() == self.food.position:
            self.snake.eat()
            self.score += 10
            self.food.randomize_position(self.snake.positions)

            # 每吃5个食物加速
            if self.score % 50 == 0 and self.speed < 20:
                self.speed += 1

    def draw(self):
        """绘制游戏画面"""
        # 清空屏幕
        self.screen.fill(BLACK)

        # 绘制网格线
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y), 1)

        # 绘制蛇和食物
        self.snake.draw(self.screen)
        self.food.draw(self.screen)

        # 绘制分数
        score_text = self.font.render(f'Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (10, 10))

        high_score_text = self.small_font.render(f'High Score: {self.high_score}', True, WHITE)
        self.screen.blit(high_score_text, (10, 45))

        # 绘制暂停提示
        if self.paused:
            pause_text = self.font.render('PAUSED', True, WHITE)
            text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(pause_text, text_rect)

            hint_text = self.small_font.render('Press SPACE to continue', True, WHITE)
            hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))
            self.screen.blit(hint_text, hint_rect)

        # 绘制游戏结束画面
        if self.game_over:
            # 半透明遮罩
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill(BLACK)
            overlay.set_alpha(128)
            self.screen.blit(overlay, (0, 0))

            # 游戏结束文字
            game_over_text = self.font.render('GAME OVER', True, RED)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
            self.screen.blit(game_over_text, text_rect)

            final_score_text = self.font.render(f'Final Score: {self.score}', True, WHITE)
            score_rect = final_score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 10))
            self.screen.blit(final_score_text, score_rect)

            restart_text = self.small_font.render('Press R to restart or ESC to quit', True, WHITE)
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
            self.screen.blit(restart_text, restart_rect)

        # 更新显示
        pygame.display.flip()

    def run(self):
        """运行游戏主循环"""
        running = True

        print("=" * 50)
        print("       贪吃蛇小游戏")
        print("=" * 50)
        print("控制方式：")
        print("  方向键（↑↓←→）或 WASD：控制移动方向")
        print("  空格键：暂停/继续游戏")
        print("  R 键：游戏结束后重新开始")
        print("  ESC 键：退出游戏")
        print("=" * 50)

        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.speed)

        pygame.quit()
        print("\n游戏结束！感谢游玩！")
        print(f"最高分：{self.high_score}")


def main():
    """主函数"""
    game = Game()
    game.run()


if __name__ == '__main__':
    main()
