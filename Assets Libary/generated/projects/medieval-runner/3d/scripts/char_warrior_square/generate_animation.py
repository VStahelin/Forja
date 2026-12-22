"""FK em graus. O cabo gira no centro da mão e o fogo viaja no encaixe."""
from math import sin, cos, tau
from lib import AnimationEditor
from Tools.recipe_context import recipe_paths


def cycle(editor, name, duration, power):
    clip = editor.animation(name, duration=duration, loop=True)
    for frame in range(33):
        t = duration * frame/32
        p = tau * frame/32
        step = sin(p)
        beat = cos(2*p)
        swing = step*power
        def turn(group,x=0,y=0,z=0):
            clip.group(group).key(t,rotation=(x,y,z))

        rise = (.35-.49*beat)*power if power else .06*step
        clip.group('Pelvis').key(t,position=(.22*swing,rise,0))
        turn('Body',2+8*power+1.6*step,-8*swing,2*swing)
        turn('Head',-2-5*power-1.3*step,6*swing,-1.5*swing)
        for side,sign in [('L',1),('R',-1)]:
            hip = power*(34*step*sign-12)
            knee = power*(11+62*max(0,-sign*cos(p+.40))**2)
            turn('Hip_'+side,hip)
            turn('Knee_'+side,knee)
            turn('Ankle_'+side,-(hip+knee)+power*(max(0,step*sign)*29+max(0,-sign*cos(p+.35))**2*46))
        turn('Shoulder_L',7-35*swing,0,19+4*swing)
        turn('Elbow_L',-14-27*power+11*power*cos(p-.32))
        turn('Wrist_L',7*power*sin(p-.4),0,-4)
        # A mão avança junto com a perna oposta. Pulso e punho atrasam o balanço.
        turn('Shoulder_R',3+28*swing,-5,-29-5*power*cos(p))
        turn('Elbow_R',-27-19*power-10*power*sin(p-.85),-6,-9)
        turn('Wrist_R',31+11*power-7*power*sin(p-.42),5,30+4*cos(p-.4))
        turn('Torch',3*sin(p-.8)+6*power*sin(2*p-.84),-3*step,4*step+5*power*cos(p-.74))
        turn('Cape',5+16*power+3*power*sin(2*p-.48),3*swing,4*swing)
        turn('Hem',3+9*power+power*8*sin(2*p-1.63)+2*step,0,3*power*sin(p-1.2))


if __name__ == '__main__':
    editor = AnimationEditor.from_bbmodel(recipe_paths(__file__).model)
    for args in [('Idle',2.4,0),('Run',.62,1),('Sprint',.5,1.16)]:
        cycle(editor,*args)
    editor.save()

