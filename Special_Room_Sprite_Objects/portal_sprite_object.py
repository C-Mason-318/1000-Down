from OpenGL.GL import *
import math

class PortalSpriteObject:
    def __init__(self, x, z, texture_id, frame_count=6):
        self.x = x
        self.z = z
        self.y = 0 # Adjust if needed to sit on the floor
        self.texture_id = texture_id
        self.frame_count = frame_count
        self.current_frame = 0
        self.frame_timer = 0.0
        self.frame_duration = 0.12  # Slightly slower animation than merchant

    def update(self, dt):
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

    def distance_from_camera(self, cam_x, cam_y, cam_z):
          # Adjust based on size for sorting
        dx = self.x - cam_x
        dy = self.y - cam_y
        dz = self.z - cam_z
        return math.sqrt(dx * dx + dy * dy + dz * dz)

    def draw(self):
        # Optional: remove if you're handling timing only in `update()`
        self.frame_timer += 0.016
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)
        glColor3f(1.0, 1.0, 1.0)

        u_per_frame = 1.0 / self.frame_count
        u0 = self.current_frame * u_per_frame
        u1 = u0 + u_per_frame

        size = 4  # Slightly larger portal? Adjust as needed
        x, y, z = self.x, 0, self.z

        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(x - size, y, z)
        glTexCoord2f(u1, 1.0); glVertex3f(x + size, y, z)
        glTexCoord2f(u1, 0.0); glVertex3f(x + size, y + size * 2, z)
        glTexCoord2f(u0, 0.0); glVertex3f(x - size, y + size * 2, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)