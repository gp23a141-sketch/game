import pygame
import sys

width, height = 1200, 720
floor_y = 600
size = 24
fps = 30

speed = 12
jump_power = -60
gravity = 6

pygame.init()
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("jump action game - fixed map")
clock = pygame.time.Clock()

try:
    bg = pygame.image.load("image/bg.png").convert()
    block = pygame.image.load("image/block.png").convert_alpha()
    princess = pygame.image.load("image/princess.png").convert_alpha()
    devil = pygame.image.load("image/devil.png").convert_alpha()
    player_imgs = [
        pygame.image.load("image/player0.png").convert_alpha(),
        pygame.image.load("image/player1.png").convert_alpha(),
        pygame.image.load("image/player0.png").convert_alpha(),
        pygame.image.load("image/player2.png").convert_alpha(),
    ]
except pygame.error as e:
    print(e)
    pygame.quit()
    sys.exit()

font_large = pygame.font.Font(None, 60)
font_medium = pygame.font.Font(None, 40)
font_small = pygame.font.Font(None, 30)

# ---------------- マップ ----------------
MAP = """
11111111111111111111
11111111111100001111
11111111110000111111
11000111111111110001
11111111100001111111
"""

floor = [int(c) for line in MAP.split() for c in line]
goal_map_x = len(floor) - 3

camera_x = 0
camera_y = 0
pl_x = width // 2
pl_y = floor_y
pl_yp = 0
pl_jump = False
scene = "タイトル"
timer = 0
# 敵関連の変数
enemies = []

def render_text(surface, x, y, txt, font, color):
    surf = font.render(txt, True, color)
    rect = surf.get_rect(center=(x, y))
    surface.blit(surf, rect.topleft)

def game_loop():
    global scene, pl_x, pl_y, pl_yp, pl_jump, camera_x, timer

    bg_w = bg.get_width()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if scene == "タイトル":
                    camera_x = 0
                    pl_y = floor_y
                    pl_yp = 0
                    pl_jump = False
                    scene = "ゲーム"
                    timer = 0

                elif scene == "ゲーム" and not pl_jump:
                    pl_jump = True
                    pl_yp = jump_power

        timer += 1

        if scene == "ゲーム":
            keys = pygame.key.get_pressed()
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                camera_x += speed
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                camera_x = max(0, camera_x - speed)

            pl_x = camera_x + width // 2

            if pl_jump:
                pl_y += pl_yp
                pl_yp += gravity
                if pl_y >= floor_y:
                    pl_y = floor_y
                    pl_jump = False
            else:
                foot_map_x = int(pl_x // size)
                if foot_map_x < len(floor) and floor[foot_map_x] == 0:
                    scene = "ゲームオーバー"
                    timer = 0

            # クリア判定
            goal_world_x = goal_map_x * size
            if abs(pl_x - goal_world_x) < size:
                scene = "クリア"
                timer = 0
            # --- 敵の処理 ---        
            # 敵生成（ワールド座標で生成し、画面右端の外側にする）
            if camera_x == 100: #距離:100で敵を生成
                # 画面右端のワールド座標に敵を生成
                enemy_world_x = camera_x + width + 50
                enemies.append({
                    "x": enemy_world_x,
                    "y": floor_y - 24
                })

            # 敵移動 (任意スクロールでは敵はワールド座標で移動)
            for e in enemies:
                e["x"] -= 0 # プレイヤーよりも遅い速度で動く。確認用で今は速度０に設定
            
            # 敵削除（画面左端の外側）
            # 敵のワールド座標が現在の画面の左端より左になったら削除
            enemies[:] = [e for e in enemies if e["x"] > camera_x - 50]
                
        elif scene in ["ゲームオーバー", "クリア"]:
            if timer > 150:
                scene = "タイトル"

        start_x = -(camera_x % bg_w)
        x = start_x
        while x < width:
            screen.blit(bg, (x, 0))
            x += bg_w

        first_map = int(camera_x // size)
        for i in range(width // size + 2):
            map_i = first_map + i
            if map_i < len(floor) and floor[map_i] == 1:
                world_x = map_i * size
                screen_x = world_x - camera_x
                rect = block.get_rect(center=(screen_x + size // 2, floor_y + 56))
                screen.blit(block, rect.topleft)

        # ゴール（姫）
        goal_screen_x = goal_map_x * size - camera_x
        princess_rect = princess.get_rect(
            center=(goal_screen_x + size // 2, floor_y - 40)
        )
        screen.blit(princess, princess_rect.topleft)

        ani = int(timer / 3) % 4
        player_rect = player_imgs[ani].get_rect(
            center=(width // 2, pl_y)
        )
        screen.blit(player_imgs[ani], player_rect.topleft)

        for e in enemies:
            # 敵のワールド座標 e["x"] から camera_x を引いて画面座標を計算
            draw_x = e["x"] - camera_x
            devil_rect = devil.get_rect(center=(draw_x, e["y"]))
            screen.blit(devil, devil_rect.topleft) 

        render_text(screen, 120, 40, f"camera {camera_x}", font_small, (255,255,255))
               
        if scene == "タイトル":
            render_text(screen, width//2, height*0.3, "jump action game", font_large, (255,215,0))
            render_text(screen, width//2, height*0.6, "click to start", font_medium, (135,206,250))
        elif scene == "ゲームオーバー":
            render_text(screen, width//2, height//2, "game over", font_large, (255,0,0))
        elif scene == "クリア":
            render_text(screen, width//2, height//2, "game clear!", font_large, (255,255,0))

        pygame.display.flip()
        clock.tick(fps)

if __name__ == "__main__":
    try:
        game_loop()
    finally:
        pygame.quit()
        sys.exit()
