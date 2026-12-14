# import face_recongition
import pygame
import pytmx
import math
from pytmx.util_pygame import load_pygame

pygame.init()
tile_size = 80
Columns = 17
Rows = 9
scaled_tiles = {}
screen = pygame.display.set_mode((Columns * tile_size, Rows * tile_size))
clock = pygame.time.Clock()
run = True
tmx_data = load_pygame("maps/testmap.tmx")
player_sprite = pygame.image.load("pixel_art/player.png")
ti = tmx_data.get_tile_image_by_gid

keys = pygame.key.get_pressed()


def get_world_offset(player, screen_width, screen_height):
    map_width = tmx_data.width * tile_size
    map_height = tmx_data.height * tile_size

    world_offset_x = player.x + player.width / 2 - screen_width / 2
    world_offset_y = player.y + player.height / 2 - screen_height / 2

    if map_width > screen_width:
        world_offset_x = max(0, min(world_offset_x, map_width - screen_width))
    if map_height > screen_height:
        world_offset_y = max(0, min(world_offset_y, map_height - screen_height))

    return world_offset_x, world_offset_y


def draw_map(screen, tmx_data, world_offset):
    for layer in tmx_data.visible_layers:
        if isinstance(layer, pytmx.TiledTileLayer):
            for x, y, gid in layer:
                if gid not in scaled_tiles:
                    tile = tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        scaled_tiles[gid] = pygame.transform.scale(
                            tile, (tile_size, tile_size)
                        )
                tile = scaled_tiles.get(gid)
                if tile:
                    screen.blit(
                        tile,
                        (
                            round(x * tile_size - world_offset[0]),
                            round(y * tile_size - world_offset[1]),
                        ),
                    )


class Player:
    def __init__(self, x, y, width, height, player_sprite, scale_factor, screen):
        self.image = player_sprite
        self.x = x
        self.y = y
        self.y_velocity = 0
        self.x_velocity = 0
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.is_ground = True
        self.jump_velocity = 0
        self.hold_jump = False
        self.gravity = 1
        self.charge = 0
        self.max_charge = 100
        self.angle = 0
        self.min_angle = -80
        self.max_angle = 80
        self.scale_factor = scale_factor
        self.image = pygame.transform.scale(
            self.image,
            (int(self.width * self.scale_factor), int(self.height * self.scale_factor)),
        )
        self.screen = screen

    def draw(self):
        self.screen.blit(
            self.image, (self.x - world_offset[0], self.y - world_offset[1])
        )
        return

    def draw_spring(self):
        R = 0.6
        T = 0.25
        k = 0
        N = 7

        charge_ratio = self.charge / self.max_charge
        scale_x = 20
        scale_y = -(4 + (16 * (1 - charge_ratio)))

        # Anchor at the player's feet (bottom-center) on screen
        anchor_x = (self.x + self.width / 2) - world_offset[0]
        anchor_y = (self.y + self.height) - world_offset[1]

        rad = math.radians(self.angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        self.points = []
        step = 200
        for i in range(step + 1):
            t = i / step
            x = (R + 0.06 * k) * math.sin(2 * math.pi * N * t)
            y = (10 - k) * t + T * math.sin(math.pi * t) * math.cos(2 * math.pi * N * t)

            scaled_x = x * scale_x
            scaled_y = y * scale_y

            rot_x = scaled_x * cos_a - scaled_y * sin_a
            rot_y = scaled_x * sin_a + scaled_y * cos_a

            self.points.append((anchor_x + rot_x, anchor_y + rot_y))
        print(charge_ratio)

        pygame.draw.lines(self.screen, "black", False, points, 3)
    
    def charge_jump(self):
        if self.is_ground == True:
            if keys[pygame.K_SPACE]:
                self.hold_jump = True
                self.charge += 0.2
                if self.charge > self.max_charge:
                    self.charge = self.max_charge
                if keys[pygame.K_a]:
                    self.angle -= 1
                    if self.angle < self.min_angle:
                        self.angle = self.min_angle
                if keys[pygame.K_d]:
                    self.angle += 1
                    if self.angle > self.max_angle:
                        self.angle = self.max_angle

    def release_jump(self):
        if self.is_ground == True:
            if self.hold_jump == True:
                self.hold_jump = False
                if not keys[pygame.K_SPACE]:
                    self.y_velocity = -self.charge * 0.5
                    self.x_velocity = self.charge * 0.5 * (self.angle / 90)
                    self.is_ground = False
                    self.charge = 0
                    self.angle = 0

    def apply_gravity(self):
        if not self.is_ground:
            self.y_velocity += self.gravity
            self.y += self.y_velocity
            self.x += self.x_velocity
            for i in self.points:
                i[1] += self.y_velocity

    def update(self):
        self.apply_gravity()
        self.charge_jump()
        self.release_jump()
        self.draw_spring()
        self.check_boudaries()
        self.rect.x = self.x
        self.rect.y = self.y
        return

    def check_boudaries(self):
        if self.rect.collidelist(floor_rects) != -1:
            print(floor_rects[self.rect.collidelist(floor_rects)])



player = Player(800, 400, 50, 50, player_sprite, 1, screen)
world_offset = get_world_offset(player, screen.get_width(), screen.get_height())

floor_layer = tmx_data.get_layer_by_name("floor")
if not isinstance(floor_layer, pytmx.TiledTileLayer):
    raise TypeError("The 'floor' layer must be a tile layer")
floor_rects = [
    pygame.Rect(x * tile_size, y * tile_size, tile_size, tile_size)
    for x, y, gid in floor_layer
    if gid != 0
]

while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_RIGHT]:
        player.x += 10
    if keys[pygame.K_LEFT]:
        player.x -= 10
    if keys[pygame.K_UP]:
        player.y -= 10
    if keys[pygame.K_DOWN]:
        player.y += 10

    world_offset = get_world_offset(player, screen.get_width(), screen.get_height())
    screen.fill((0, 0, 0))
    draw_map(screen, tmx_data, world_offset)
    player.check_boudaries()
    player.update()
    pygame.display.update()
    clock.tick(60)
