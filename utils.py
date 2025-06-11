from OpenGL.GL import *
import pygame
from PIL import Image

def draw_texture_quad(texture_id, x, y, width, height):
    """Draws a persistent OpenGL texture (ID) at position (x, y) in ortho space."""
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texture_id)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    glColor4f(1, 1, 1, 1)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + width, y)
    glTexCoord2f(1, 1); glVertex2f(x + width, y + height)
    glTexCoord2f(0, 1); glVertex2f(x, y + height)
    glEnd()

    glDisable(GL_TEXTURE_2D)
    
def analyze_image_colors(image_path, max_colors=10):
    image = Image.open(image_path).convert("RGBA")
    pixels = list(image.getdata())

    # Count RGB values manually (ignoring transparent pixels)
    color_counts = {}
    for r, g, b, a in pixels:
        if a == 0:
            continue  # Skip fully transparent
        rgb = (r, g, b)
        if rgb in color_counts:
            color_counts[rgb] += 1
        else:
            color_counts[rgb] = 1

    # Sort by frequency
    sorted_colors = sorted(color_counts.items(), key=lambda item: item[1], reverse=True)
    top_colors = sorted_colors[:max_colors]

    print(f"Top {len(top_colors)} colors in {image_path}:")
    for i, (color, count) in enumerate(top_colors, 1):
        print(f"{i:>2}. RGB: {color}, Count: {count}")
    
def resize_image_to_screen_size(image_path, target_width, target_height):
    surface = pygame.image.load(image_path).convert_alpha()
    resized = pygame.transform.smoothscale(surface, (target_width, target_height))
    return resized

def load_texture_from_image(path):
    """Loads an image file and returns an OpenGL texture ID."""
    image = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
    image = image.transpose(Image.FLIP_TOP_BOTTOM)  # Flip the image vertically for OpenGL
    image_data = image.tobytes()
    width, height = image.size

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image_data)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texture_id  # ✅ This is what you'll store as entry["icon"]


def swap_color(image_path, original_color, new_color):
    # Open the image from file path
    img = Image.open(image_path).convert("RGBA")
    pixels = img.load()

    # Convert float RGB (0.0-1.0) to int RGB (0-255)
    orig = tuple(int(round(c)) for c in original_color)
    new = tuple(int(round(c)) for c in new_color)

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if (r, g, b) == orig:
                pixels[x, y] = (*new, a)

    # Save to temporary file
    output_path = image_path.replace(".png", "_swapped.png")
    img.save(output_path)

    return output_path

def print_unique_colors(image_path, sample_limit=50):
    img = Image.open(image_path).convert("RGB")
    pixels = img.getdata()

    color_count = {}
    for pixel in pixels:
        if pixel in color_count:
            color_count[pixel] += 1
        else:
            color_count[pixel] = 1

    # Sort colors by frequency, print top N
    sorted_colors = sorted(color_count.items(), key=lambda item: item[1], reverse=True)
    for i, (color, count) in enumerate(sorted_colors[:sample_limit]):
        r, g, b = color
        print(f"{i+1}: RGB({r}, {g}, {b}) - {count} pixels — float tuple: ({r/255:.2f}, {g/255:.2f}, {b/255:.2f})")
        
# load in the background texture
def load_background_texture(path):
    from PIL import Image
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    img_data = image.tobytes()

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, img_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return tex_id
        
def draw_text_overlay(text, font, x, y, screen_width, screen_height):
    text_surface = font.render(text, True, (255, 255, 255))
    text_width, text_height = text_surface.get_size()
    text_data = pygame.image.tostring(text_surface, "RGBA", True)

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, text_width, text_height, 0, GL_RGBA, GL_UNSIGNED_BYTE, text_data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    # Save state
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, screen_width, screen_height, 0, -1, 1)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glPushAttrib(GL_ALL_ATTRIB_BITS)
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)

    glColor4f(1.0, 1.0, 1.0, 1.0)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(x, y)
    glTexCoord2f(1, 1); glVertex2f(x + text_width, y)
    glTexCoord2f(1, 0); glVertex2f(x + text_width, y + text_height)
    glTexCoord2f(0, 0); glVertex2f(x, y + text_height)
    glEnd()

    # Clean up
    glDeleteTextures([tex_id])
    glPopAttrib()

    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()