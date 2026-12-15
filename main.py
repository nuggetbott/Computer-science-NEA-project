from face_recongition import face_main
import pygame
import pytmx
import math
import multiprocessing 
from pytmx.util_pygame import load_pygame

def get_world_offset(player, screen_width, screen_height): # Finds the distance offset of the player
    map_width = tmx_data.width * tile_size
    map_height = tmx_data.height * tile_size

    world_offset_x = player.x + player.width / 2 - screen_width / 2
    world_offset_y = player.y + player.height / 2 - screen_height / 2 - 160

    if map_width > screen_width:
        world_offset_x = max(0, min(world_offset_x, map_width - screen_width)) # setting a max and min value for x
    if map_height > screen_height:
        world_offset_y = max(0, min(world_offset_y, map_height - screen_height)) # setting a max and min value for y

    return world_offset_x, world_offset_y


def draw_map(screen, tmx_data, world_offset):# adding the each layer of the map into the screen
    for layer in tmx_data.visible_layers:
        for layer in tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    if gid not in scaled_tiles:#  scaling tiles that have not been scaled  
                        tile = tmx_data.get_tile_image_by_gid(gid)
                        if tile:
                            scaled_tiles[gid] = pygame.transform.scale( # scale the size of the tile base on the set tile size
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


class Player: # creating the player class and setting the player attributes
    def __init__(self, x, y, width, height, player_sprite, scale_factor, screen): # initializing the player class and setting the player attributes
        self.image = player_sprite
        self.x = x
        self.y = y
        self.y_velocity = 0
        self.x_velocity = 0
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.is_ground = False
        self.jump_velocity = 0
        self.hold_jump = False
        self.gravity = 1
        self.charge = 0
        self.max_charge = 100
        self.angle = 0
        self.min_angle = -80
        self.max_angle = 80
        self.scale_factor = scale_factor
        self.image = pygame.transform.scale( #scaling the player sprite based on the scale factor
            self.image,
            (int(self.width * self.scale_factor), int(self.height * self.scale_factor)),
        )
        self.screen = screen

    def draw_spring(self): #draws the base of the character
        R = 0.6 # radius
        T = 0.25 #3D rotation
        k = 5 #spring constatn
        N = 7 #number of turns

        charge_ratio = self.charge / self.max_charge
        scale_x = 10
        scale_y =-(4 + (16 * (1 - charge_ratio)))

        # Anchor at the player's feet (bottom-center) on screen
        anchor_x = (self.x + self.width / 2) - world_offset[0]
        anchor_y = (self.y + self.height) - world_offset[1]

        rad = math.radians(self.angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        self.points = [] #
        step = 200
        for i in range(step + 1):
            t = i / step
            x = (R + 0.06 * k) * math.sin(2 * math.pi * N * t) # calculates the x coord
            y = (10 - k) * t + T * math.sin(math.pi * t) * math.cos(2 * math.pi * N * t) # calculates the y coord

            scaled_x = x * scale_x
            scaled_y = y * scale_y

            rot_x = scaled_x * cos_a - scaled_y * sin_a #find the x value after change in angle
            rot_y = scaled_x * sin_a + scaled_y * cos_a#find the y value after change in angle

            self.points.append((anchor_x + rot_x, anchor_y + rot_y))
        print(charge_ratio)

        pygame.draw.lines(self.screen, "black", False, self.points, 3) #draw the spring using tuple of coordinates in points

    def charge_jump(self): # charging the jump power and angle when the player is on the ground and holding the jump key
        if self.is_ground == True:
            if keys[pygame.K_SPACE]:
                self.hold_jump = True
                self.charge += 1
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
                        
    def release_jump(self): # releasing the jump power and angle when the player is on the ground and not holding the jump key
        if self.is_ground == True:
            if self.hold_jump == True:
                if not keys[pygame.K_SPACE]:
                    self.hold_jump = False
                    self.y_velocity = -self.charge * 0.5
                    self.x_velocity = self.charge * 0.5 * (self.angle / 90)
                    self.is_ground = False
                    self.charge = 0
                    print("reset")
    def apply_gravity(self): #  applying gravity to the player when the player is not on the ground
        if not self.is_ground:
            self.y_velocity += self.gravity


    def update(self): # updating the player position and checking for collisions with the floor tiles
        self.draw_spring()
        self.apply_gravity()
        self.rect.x = self.x
        self.rect.y = self.y
        self.check_boudaries()
        self.rect.x = self.x
        self.rect.y = self.y
        self.charge_jump()
        self.release_jump()
        return

    def check_boudaries(self): # checking for collisions with the floor tiles and updating the player position accordingly
        self.is_ground = False
        next_x = int(self.x + self.x_velocity) 
        x_predict = pygame.Rect(next_x, self.rect.y, self.width, self.height)# predicting the next position of the player based on the current velocity
        for tile in floor_rects:
            if x_predict.colliderect(tile):
                if self.x_velocity > 0:
                    self.x = float(tile.left - self.width)
                elif self.x_velocity < 0:
                    self.x = float(tile.right)
                self.x_velocity = 0
                break
        else:
            self.x = float(next_x)

        next_y = int(self.y + self.y_velocity)
        y_predict = pygame.Rect(self.x, next_y, self.width, self.height) # predicting the next position of the player based on the current velocity
        for tile in floor_rects:
            if y_predict.colliderect(tile):
                if self.y_velocity > 0:
                    self.y = float(tile.top - self.height)
                elif self.y_velocity < 0:
                    self.y = float(tile.bottom)
                self.y_velocity = 0
                break
        else:
            self.y = float(next_y)

        # Check if the player is on the ground
        feet_check = pygame.Rect(
            int(self.x), int(self.y + self.height), self.width, 1
        )
        if feet_check.collidelist(floor_rects) != -1:
            self.is_ground = True
            self.x_velocity = 0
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

move_speed = 5
jump_power = 5
def main():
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

    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
        keys = pygame.key.get_pressed()
        world_offset = get_world_offset(player, screen.get_width(), screen.get_height())
        screen.fill((0, 0, 0))
        draw_map(screen, tmx_data, world_offset)
        player.update()
        pygame.display.update()
        clock.tick(60)
if __name__ == "__main__":
    p1 = multiprocessing.Process(target=main)
    p2 = multiprocessing.Process(target=face_main)
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    print("Done!")
    
