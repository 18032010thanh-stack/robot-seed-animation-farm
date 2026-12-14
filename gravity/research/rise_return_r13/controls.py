"""Actual V1 return shot F8144–8265; source-space semantic controls only.

The source does not repeat the earlier crouch. It rises, strains, briefly
cries, drops onto the left knee, then pushes that knee forward again.
Positions describe visible illustration anchors. Hidden metric depths are
an inferred native construction and have a separate validation receipt.
"""
import json
import math
from pathlib import Path

START, END = 8144, 8265
RISK_FRAMES = (8144, 8158, 8197, 8220, 8235, 8240, 8265)
VERSION = 'GRAVITY_V1_RISE_RETURN_R13_NATIVE_1'
DATA = json.loads(Path(__file__).with_name('source_controls.json').read_text())


def _pchip(frame, rows):
    """Shape-preserving cubic interpolation with no overshooting knees."""
    rows = sorted(rows)
    if frame <= rows[0][0]: return tuple(rows[0][1:])
    if frame >= rows[-1][0]: return tuple(rows[-1][1:])
    i = next(i for i in range(len(rows)-1) if rows[i][0] <= frame <= rows[i+1][0])
    x0, x1 = rows[i][0], rows[i+1][0]; h = x1-x0; t = (frame-x0)/h
    def slope(j, column):
        if j == 0: return (rows[1][column]-rows[0][column])/(rows[1][0]-rows[0][0])
        if j == len(rows)-1: return (rows[-1][column]-rows[-2][column])/(rows[-1][0]-rows[-2][0])
        ha = rows[j][0]-rows[j-1][0]; hb = rows[j+1][0]-rows[j][0]
        da = (rows[j][column]-rows[j-1][column])/ha
        db = (rows[j+1][column]-rows[j][column])/hb
        if da*db <= 0: return 0.
        w1, w2 = 2*hb+ha, hb+2*ha
        return (w1+w2)/(w1/da+w2/db)
    return tuple((2*t**3-3*t*t+1)*rows[i][c]+(t**3-2*t*t+t)*h*slope(i,c)
                 +(-2*t**3+3*t*t)*rows[i+1][c]+(t**3-t*t)*h*slope(i+1,c)
                 for c in range(1,len(rows[0])))


# Each row is an observed-screen pose, not a retimed first60 drawing.
# Columns: shoulderL/R, elbowL/R, wristL/R, hipL/R, kneeL/R,
# ankleL/R, shirt lower left/right. Points are 960x540 design pixels.
_NAMES = ('shoulder_l','shoulder_r','elbow_l','elbow_r','wrist_l','wrist_r',
          'hip_l','hip_r','knee_l','knee_r','ankle_l','ankle_r','hem_l','hem_r')
_POSES = {
 8144: ((447,251),(563,266),(402,279),(591,290),(393,308),(516,300),
        (448,304),(464,306),(400,312),(538,310),(411,366),(491,366),(432,308),(511,296)),
 8148: ((444,239),(559,251),(402,275),(588,279),(393,309),(518,295),
        (448,300),(464,302),(401,312),(538,310),(411,367),(490,368),(432,301),(515,291)),
 8152: ((442,226),(551,238),(402,268),(568,267),(394,312),(519,294),
        (449,290),(465,293),(401,313),(538,312),(410,372),(488,372),(430,291),(518,291)),
 8158: ((438,211),(544,220),(399,247),(550,258),(395,316),(517,294),
        (448,287),(465,287),(400,314),(539,313),(410,374),(487,374),(428,283),(518,291)),
 8178: ((438,208),(544,218),(399,246),(550,256),(395,316),(518,295),
        (449,285),(465,285),(400,314),(539,314),(411,378),(488,378),(428,281),(518,290)),
 8197: ((433,182),(538,195),(401,241),(543,246),(394,315),(516,290),
        (449,267),(465,268),(401,314),(538,314),(411,381),(487,382),(425,269),(511,282)),
 8208: ((431,165),(531,178),(415,233),(536,235),(405,294),(518,285),
        (449,253),(465,253),(410,308),(534,310),(411,380),(486,380),(425,252),(502,269)),
 8220: ((431,163),(530,175),(418,230),(534,235),(406,291),(518,287),
        (450,250),(466,250),(412,307),(534,310),(411,379),(485,379),(424,249),(500,268)),
 8226: ((432,163),(533,176),(419,235),(537,239),(407,301),(520,296),
        (451,255),(467,256),(412,322),(539,323),(413,389),(489,390),(425,254),(505,275)),
 8235: ((432,185),(540,199),(419,260),(539,269),(407,326),(526,322),
        (455,283),(471,285),(418,344),(546,346),(417,416),(495,416),(428,284),(515,303)),
 8236: ((432,184),(540,198),(420,261),(539,269),(408,327),(526,323),
        (455,284),(471,286),(419,345),(547,347),(417,418),(497,418),(429,284),(516,304)),
 8238: ((435,200),(543,213),(424,280),(543,283),(414,347),(531,337),
        (456,307),(472,309),(430,402),(550,352),(388,421),(519,425),(432,308),(520,320)),
 8240: ((438,240),(545,251),(430,310),(548,309),(434,376),(545,352),
        (455,340),(472,342),(437,427),(552,355),(366,426),(542,430),(432,336),(524,342)),
 8242: ((439,236),(546,248),(430,308),(548,309),(434,376),(545,352),
        (456,339),(472,342),(437,428),(553,356),(366,429),(542,433),(432,335),(524,341)),
 8246: ((440,242),(547,252),(431,312),(549,311),(435,378),(546,354),
        (456,343),(473,345),(438,431),(554,359),(367,432),(543,435),(433,339),(526,345)),
 8251: ((441,243),(548,253),(432,314),(551,314),(436,381),(548,356),
        (457,345),(474,347),(439,434),(555,361),(368,435),(544,439),(434,342),(528,348)),
 8255: ((430,235),(537,248),(426,310),(542,309),(433,377),(541,351),
        (453,340),(469,343),(436,432),(548,357),(365,434),(540,438),(430,336),(521,344)),
 8258: ((425,232),(532,243),(421,308),(537,305),(431,372),(537,348),
        (452,337),(468,339),(441,425),(545,354),(380,432),(537,437),(427,333),(517,341)),
 8265: ((454,230),(556,242),(446,299),(561,299),(454,365),(549,338),
        (462,324),(478,329),(465,403),(558,360),(405,422),(544,436),(439,315),(538,337)),
}


def camera_state(frame):
    check_frame(frame)
    rows = []
    for f,row in DATA['camera_similarity'].items():
        rows.append((int(f),row['scale'],row['rotation_rad'],*row['translation_design_pixels']))
    scale,roll,tx,ty = _pchip(frame,rows)
    return {'scale':scale,'roll':roll,'translation':(tx,ty),
            'lens':37.5*scale,'shift_x':-tx/960.,'shift_y':ty/960.}


def check_frame(frame):
    if frame != int(frame) or not START <= frame <= END:
        raise ValueError('Native RISE return is scoped to exact F8144–8265')


def unproject_screen(frame, point):
    state=camera_state(frame);s=state['scale'];a=state['roll'];tx,ty=state['translation']
    x=(point[0]-480.-tx)/s;y=(point[1]-270.-ty)/s
    return (480.+math.cos(a)*x+math.sin(a)*y,
            270.-math.sin(a)*x+math.cos(a)*y)


def inverse_screen_matrix(frame):
    state=camera_state(frame);s=state['scale'];a=state['roll'];tx,ty=state['translation']
    co,si=math.cos(a)/s,math.sin(a)/s
    return (co,-si,si,co,480.-co*(480.+tx)-si*(270.+ty),
            270.+si*(480.+tx)-co*(270.+ty))


def pose(frame):
    check_frame(frame)
    result={name:_pchip(frame,[(f,*v[i]) for f,v in _POSES.items()])
            for i,name in enumerate(_NAMES)}
    result['head']=tuple(DATA['head_track'][str(frame)])
    result['curl']=max(.05, min(.95, (8189-frame)/45.)) if frame<8210 else .12
    result['collapse']=max(0.,min(1.,(frame-8236)/4.))
    # The source replants the toes while the knee remains bent. This is
    # independent of the retained knee-collapse rig control.
    result['toe_plant']=_pchip(frame,[(8144,0.),(8255,0.),(8258,.24),(8265,1.)])[0]
    result['phase']=('return_crouch' if frame<8151 else 'rise_and_exhale' if frame<8187
                     else 'stand_and_strain' if frame<8221 else 'pain_and_tears' if frame<8236
                     else 'knee_collapse' if frame<8244 else 'recover_on_knee' if frame<8263
                     else 'renewed_strain')
    return result


def expression(frame):
    if frame<8151 or 8187<=frame<8220 or frame>=8263:
        return {'eyes':'grit','mouth':'grit','vein':.14 if frame>=8263 else 1.,'tears':0.,'sweat':frame>=8153}
    if 8220<=frame<8236:
        return {'eyes':'squeezed','mouth':'grit' if frame<8223 else 'cry',
                'vein':max(0.,1-(frame-8220)/5.),
                'tears':min(1.,(frame-8222)/3.),'sweat':False}
    if 8236<=frame<8244:
        return {'eyes':'wide','mouth':'flat','vein':0.,
                'tears':max(0.,1.-(frame-8236)/3.),'sweat':False}
    return {'eyes':'tired','mouth':'flat','vein':max(0.,1-(frame-8151)/8.) if frame<8187 else 0.,
            'tears':0.,'sweat':8153<=frame<8187}


def event_state(frame):
    check_frame(frame)
    return {'source_frame':frame,'phase':pose(frame)['phase'],
            'x50':frame<8213,'down_arrows':frame<8213,
            'long_bone_progress':max(0.,min(1.,(frame-8156)/11.)),
            'long_bone_visible':8156<=frame<=8218,
            'long_bone_bend':max(0.,min(1.,(frame-8188)/10.)),
            'long_bone_break':max(0.,frame-8208.),
            'x30_progress':max(0.,min(1.,(frame-8198)/8.)),
            'x30_visible':8193<=frame<=8218,
            'leg_flash':math.exp(-((frame-8234.)/2.4)**2),
            'knee_drop':max(0.,min(1.,(frame-8236)/4.)),
            'floor_rings':8240<=frame<=8252,
            'expression':expression(frame)}
