import pygame
import time
from OpenGL.GL import *
from sound_manager import load_sound_bank
from skill_tree_data import build_skill_texture_queue, preload_skill_textures_incrementally
from utils import load_background_texture

def surface_to_texture(surface):
    data = pygame.image.tostring(surface, "RGBA", 1)
    width, height = surface.get_size()
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    return tex_id, width, height

def loading_screen(screen):
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 42)

    # Load and slice animated sprite
    sprite_sheet = pygame.image.load(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Loading_animation.png").convert_alpha()
    frame_width = sprite_sheet.get_width() // 10
    frame_height = sprite_sheet.get_height()
    frames = [sprite_sheet.subsurface((i * frame_width, 0, frame_width, frame_height)) for i in range(10)]

    sprite_index = 0
    sprite_timer = 0
    text_timer = 0
    loading_text_stages = ["l", "lo", "loa", "load", "loadi", "loadin", "loading", "loading.", "loading..", "loading..."]
    text_index = 0

    # Build incremental loading queue for skill textures
    skill_texture_queue = build_skill_texture_queue()

    # 🔁 Main visual loop
    while (skill_texture_queue):
        glClearColor(0, 0, 0, 1)  # Black background, full alpha
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        current_time = pygame.time.get_ticks()

        # Update sprite
        if current_time - sprite_timer > 100:
            sprite_index = (sprite_index + 1) % 10
            sprite_timer = current_time

        # Update text
        if current_time - text_timer > 200:
            text_index += 1
            if text_index >= len(loading_text_stages):
                text_index = 0  # Reset to beginning after "loading..."
            text_timer = current_time

        # 🖼️ Draw sprite using OpenGL texture
        sprite = frames[sprite_index]
        sprite_tex_id, fw, fh = surface_to_texture(sprite)
        sprite_x = screen.get_width() - fw - 40
        sprite_y = screen.get_height() - fh - 80

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, sprite_tex_id)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 1); glVertex2f(sprite_x, sprite_y)
        glTexCoord2f(1, 1); glVertex2f(sprite_x + fw, sprite_y)
        glTexCoord2f(1, 0); glVertex2f(sprite_x + fw, sprite_y + fh)
        glTexCoord2f(0, 0); glVertex2f(sprite_x, sprite_y + fh)
        glEnd()
        glDisable(GL_TEXTURE_2D)
        glDeleteTextures([sprite_tex_id])  # Clean up texture after draw

        # 📝 Draw loading text using OpenGL texture
        text_surface = font.render(loading_text_stages[text_index], True, (200, 200, 255))
        text_tex_id, tw, th = surface_to_texture(text_surface)
        text_x = sprite_x + fw // 2 - tw // 2
        text_y = sprite_y + fh + 10

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, text_tex_id)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 1); glVertex2f(text_x, text_y)
        glTexCoord2f(1, 1); glVertex2f(text_x + tw, text_y)
        glTexCoord2f(1, 0); glVertex2f(text_x + tw, text_y + th)
        glTexCoord2f(0, 0); glVertex2f(text_x, text_y + th)
        glEnd()
        glDisable(GL_TEXTURE_2D)
        glDeleteTextures([text_tex_id])  # Clean up texture after draw

        # 🔃 Incremental loads
        if skill_texture_queue:
            preload_skill_textures_incrementally(skill_texture_queue)

        glFlush()
        pygame.display.flip()
        clock.tick(60)
