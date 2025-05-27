class ExpOrb:
    def __init__(self, x, z, exp_amount=1):
        self.x = x
        self.z = z
        self.exp_amount = exp_amount
        self.collected = False

    def check_pickup(self, player):
        dist = ((player.x - self.x)**2 + (player.z - self.z)**2)**0.5
        if dist < 1.5 and not player.dead:
            player.exp = getattr(player, 'exp', 0) + self.exp_amount  # fallback if 'exp' isn't initialized
            self.collected = True
            print(f"✨ {player.name} picked up an EXP orb! EXP: {player.exp}")
            return True
        return False

    def draw(self):
        from OpenGL.GL import glPushMatrix, glPopMatrix, glTranslatef, glBegin, glEnd, glVertex3f, glColor3f, GL_POLYGON
        import math

        glPushMatrix()
        glTranslatef(self.x, 0.05, self.z)
        glColor3f(0.6, 0.2, 0.8)  # purple orb
        glBegin(GL_POLYGON)
        for i in range(20):
            angle = 2 * math.pi * i / 20
            glVertex3f(math.cos(angle) * 0.3, 0, math.sin(angle) * 0.3)
        glEnd()
        glPopMatrix()