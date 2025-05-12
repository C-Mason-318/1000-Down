from OpenGL.GL import *
import math
from enemies.enemyutils import load_sprite_sheet
from coin_drop import CoinDrop
import random

class BaseEnemy:
    def __init__(self, pos=(0, 1, 0), color=(1.0, 0.2, 0.2), speed=6, health=3, texture_path=None, frame_count=6, frame_duration=0.2, size=1.5):
        self.x, self.y, self.z = pos
        self.vx = 0
        self.vz = 0
        self.color = color
        self.speed = speed
        self.health = health
        self.knockback_timer = 0
        self.knockback_velocity = (0, 0)
        self.dead = False
        self.aggro = False
        aggro_start_range = 10
        aggro_end_range = 30
        self.pending_coin = None

        self.size = size
        self.frame_count = frame_count
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.frame_timer = 0.0

        if texture_path:
            self.sprite_texture, self.sheet_width, self.sheet_height = load_sprite_sheet(texture_path)
        else:
            self.sprite_texture = 0
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dy = self.y - cam_y
        dz = self.z - cam_z
        return math.sqrt(dx*dx + dy*dy + dz*dz)
           
    def navigate_toward_player_through_doors(self, player_pos, game_map):
        if getattr(self, "following_door_timer", 0) > 0:
            # Currently navigating toward door → continue
            self.following_door_timer -= 0.016  # Assuming ~60 FPS
            dx = self.target_door[0] - self.x
            dz = self.target_door[1] - self.z
            dist = math.hypot(dx, dz)
            if dist > 0.1:
                dx /= dist
                dz /= dist
                self.x += dx * self.speed * 0.016
                self.z += dz * self.speed * 0.016
            else:
                # Reached door
                self.following_door_timer = 0
            return

        # Not currently following door → check if colliding
        if game_map.is_blocked_by_wall(self.x + self.vx, self.z + self.vz):
            current_room = next((room for room in game_map.rooms if room.contains(self.x, self.z)), None)
            if not current_room or not current_room.doors:
                return  # No doors found → fallback

            # Pick closest door
            closest_door = min(current_room.doors, key=lambda d: math.hypot(player_pos[0]-d[0], player_pos[2]-d[1]))
            self.target_door = closest_door
            self.following_door_timer = 2.0  # Start the 2-second navigation window

    def update(self, dt, target_pos, game_map):
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

        if self.knockback_timer > 0:
            self.knockback_timer -= dt
            self.x += self.knockback_velocity[0] * dt
            self.z += self.knockback_velocity[1] * dt
            return

        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx ** 2 + dz ** 2)

        aggro_start_range = random.randint(10,15)
        aggro_end_range = random.randint(30,40)

        if not hasattr(self, "aggro"):
            self.aggro = False  # initialize on first update

        if not self.aggro and dist <= aggro_start_range:
            self.aggro = True
        elif self.aggro and dist >= aggro_end_range:
            self.aggro = False

        if self.aggro and dist > 0.5:
            dx /= dist
            dz /= dist
            self.x += dx * self.speed * dt
            self.z += dz * self.speed * dt

            
            
    def take_damage(self, amount, knockback_dir=(0, 0), knockback_strength=5, knockback_duration=0.2, coin_drops=None):
        """Apply damage and knockback to this enemy, drop coins if dead."""
        self.health -= amount
        if self.health <= 0:
            self.dead = True
            self.pending_coin = CoinDrop(self.x, self.z, value=1)

        # Apply knockback
        dx, dz = knockback_dir
        self.knockback_velocity = (dx * knockback_strength, dz * knockback_strength)
        self.knockback_timer = knockback_duration
        
        

    def knockback(self, dx, dz, strength=5, duration=0.2):
        print("knockback applied!")
        self.knockback_velocity = (dx * strength, dz * strength)
        self.knockback_timer = duration

    def is_dead(self):
        return self.health <= 0

    def draw_shadow_circle(self, outer_radius=1.8, inner_radius=1.3, segments=48):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)  # Slightly above ground

        glDisable(GL_TEXTURE_2D)
        glColor3f(0.3, 0.0, 0.0)  # Solid dark red

        glBegin(GL_TRIANGLE_STRIP)
        for i in range(segments + 1):
            angle = 2 * math.pi * i / segments
            cos_angle = math.cos(angle)
            sin_angle = math.sin(angle)

            glVertex3f(cos_angle * outer_radius, 0, sin_angle * outer_radius)
            glVertex3f(cos_angle * inner_radius, 0, sin_angle * inner_radius)
        glEnd()

        glPopMatrix()
        

    def draw(self):
        if not self.sprite_texture:
            return

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sprite_texture)
        glColor4f(1.0, 1.0, 1.0, 1.0)

        frame_width = 1.0 / self.frame_count
        u0 = self.current_frame * frame_width
        u1 = u0 + frame_width

        size = self.size
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(-size, 0, 0)
        glTexCoord2f(u1, 1.0); glVertex3f(size, 0, 0)
        glTexCoord2f(u1, 0.0); glVertex3f(size, size * 2, 0)
        glTexCoord2f(u0, 0.0); glVertex3f(-size, size * 2, 0)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()