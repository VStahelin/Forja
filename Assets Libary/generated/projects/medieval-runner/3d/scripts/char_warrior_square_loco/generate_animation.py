"""FK em graus. O cabo gira no centro da mão e o fogo viaja no encaixe.

Variante _loco: mesmos Idle/Run/Sprint do char_warrior_square (side=0 dá a mesma curva)
mais corrida diagonal para o desvio lateral do Medieval Runner Battle.
side=+1 = o herói desvia para a direita dele (-X no modelo), side=-1 para a esquerda.
Convenções do modelo: frente +Z, esquerda do personagem +X, rotações pela regra da mão direita.
Na corrida diagonal a bacia gira para o lado do desvio, o tronco e a cabeça giram de volta
(o peito continua mirando para frente), o corpo inclina para dentro da curva, a perna que
avança alcança o lado do desvio, o braço de fora abre para equilibrar e a capa fica para trás.
"""
from math import sin, cos, tau
from lib import AnimationEditor
from Tools.recipe_context import recipe_paths


def cycle(editor, name, duration, power, side=0.0):
    clip = editor.animation(name, duration=duration, loop=True)
    s = side
    for frame in range(33):
        t = duration * frame/32
        p = tau * frame/32
        step = sin(p)
        beat = cos(2*p)
        swing = step*power
        def turn(group,x=0,y=0,z=0):
            clip.group(group).key(t,rotation=(x,y,z))

        rise = (.35-.49*beat)*power if power else .06*step
        # Na diagonal a bacia balança um pouco para o lado de fora a cada apoio.
        clip.group('Pelvis').key(t,position=(.22*swing+.12*s*beat*power,rise,0))
        clip.group('Pelvis').key(t,rotation=(0,-26*s+3*s*step,4*s))
        turn('Body',2+8*power+1.6*step+2*abs(s),-8*swing+17*s,2*swing+9*s)
        turn('Head',-2-5*power-1.3*step,6*swing+7*s,-1.5*swing-11*s)
        for side_name,sign in [('L',1),('R',-1)]:
            hip = power*(34*step*sign-12)
            knee = power*(11+62*max(0,-sign*cos(p+.40))**2)
            # A perna que avança alcança o lado do desvio; a de trás cruza de leve.
            reach = -s*(6+9*max(0,step*sign))*power
            turn('Hip_'+side_name,hip,0,reach)
            turn('Knee_'+side_name,knee)
            turn('Ankle_'+side_name,-(hip+knee)+power*(max(0,step*sign)*29+max(0,-sign*cos(p+.35))**2*46),0,-reach-3*s)
        turn('Shoulder_L',7-35*swing,0,19+4*swing+6*s)
        turn('Elbow_L',-14-27*power+11*power*cos(p-.32))
        turn('Wrist_L',7*power*sin(p-.4),0,-4)
        # A mão avança junto com a perna oposta. Pulso e punho atrasam o balanço.
        turn('Shoulder_R',3+28*swing,-5,-29-5*power*cos(p)+6*s)
        turn('Elbow_R',-27-19*power-10*power*sin(p-.85),-6,-9)
        turn('Wrist_R',31+11*power-7*power*sin(p-.42),5,30+4*cos(p-.4))
        turn('Torch',3*sin(p-.8)+6*power*sin(2*p-.84),-3*step,4*step+5*power*cos(p-.74)-4*s)
        turn('Cape',5+16*power+3*power*sin(2*p-.48),3*swing+6*s,4*swing+9*s)
        turn('Hem',3+9*power+power*8*sin(2*p-1.63)+2*step,0,3*power*sin(p-1.2)+5*s)


if __name__ == '__main__':
    editor = AnimationEditor.from_bbmodel(recipe_paths(__file__).model)
    for args in [('Idle',2.4,0),('Run',.62,1),('Sprint',.5,1.16)]:
        cycle(editor,*args)
    # Mesma duração e fase do Run/Sprint para misturar em sincronia no Godot.
    for name,duration,power in [('Run',.62,1),('Sprint',.5,1.16)]:
        cycle(editor,name+'_Strafe_L',duration,power,-1)
        cycle(editor,name+'_Strafe_R',duration,power,1)
    # Ataques de classe do guerreiro (Throw_Axe_L/R e Charge), em mr_lib/herois_anima.py, 21/12/2026.
    import sys
    sys.path.insert(0, str(recipe_paths(__file__).project))
    from mr_lib.herois_anima import ataques
    grupos = {'Body', 'Head', 'Shoulder_L', 'Elbow_L', 'Wrist_L', 'Shoulder_R', 'Elbow_R', 'Wrist_R'}
    ataques(editor, grupos, 'guerreiro')
    editor.save()
