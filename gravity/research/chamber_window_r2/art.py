"""Frontal V1 cleanup; shared native head construction and semantic surfaces."""
import native_canvas
import head_native
from controls import face,POSE
from profiles import NECK,SHIRT,LEFT_SLEEVE,RIGHT_SLEEVE,LEFT_OUTER,RIGHT_OUTER

INK='20202e'


class Canvas(native_canvas.Canvas):
    domain='body'
    def _emit(self,triangles,color,matrix,clips,name):
        obj=super()._emit(triangles,color,matrix,clips,name)
        if obj is not None:
            obj['gravity_art_anatomical_domain']=self.domain
            obj['gravity_art_component']='window_r2_shared_'+self.domain
        return obj


def _head(p,frame):
    p.domain='head';hx,hy,_=POSE['head'];state=face(frame)
    # The canonical V1 head boundary/outline gauge is retained. Its frontal
    # light field differs from the warm chamber-facing view in the rise shot.
    with head_native._tx(p,hx,hy,146.4/56.5):
        # Same V1 curl; this shot crops nearly all of it above the aperture.
        p.line([.4,-55.7,(-1.5,-65.5,2.5,-74.6,10.1,-75.0),
                (17.4,-78.1,23.7,-72.5,22.5,-67.4),
                (21.1,-62.8,14.5,-62.1,11.3,-65.1)],INK,6.5)
        p.path(head_native._HEAD,'adb3bc',None)
        p.c.save();head_native._trace(p.c,head_native._HEAD);p.c.clip()
        p.box(-70,-70,140,140,p.grad((-8,-55,14,55),[
            (0,'b6bdc5'),(.34,'b3b9c1'),(.66,'aeb3bc'),(1,'9ca0ab')]))
        shadow=[27,-60,(47,-34,50,-9,40,17),(27,41,-1,53,-41,46),
                (-75,70),(75,70),(75,-70),(27,-60),'Z']
        p.path(shadow,p.grad((12,-20,45,50),['8f8fa2','85859b','808197']),None)
        p.line([-47,-28,(-56,-8,-54,14,-46,27)],'9bc0c12d',3.1)
        p.c.restore();p.path(head_native._HEAD,None,INK,3.5)
        # Two pupils face the exterior camera; the raised late brows and
        # short blink are source events, not the earlier clenched face.
        opening=state['eye_open'];relax=state['brow_relax']
        for x,width in ((-4.,12.),(32.,10.)):
            # The upper lid descends toward the slightly raised lower lid;
            # the source blink does not shrink upward into the eyebrow.
            bottom=4.-2.*(1.-opening);top=bottom-14.*opening
            eye=[x-width*.48,top,(x+width*.48,top),
                 (x+width*.52,bottom-3*opening,x+width*.30,bottom,x,bottom),
                 (x-width*.40,bottom,x-width*.57,bottom-4*opening,x-width*.48,top),'Z']
            p.path(eye,INK,None)
            if opening>.3:
                p.c.save();head_native._trace(p.c,eye);p.c.clip()
                p.el(x+1.,top+2.1-1.45*relax,1.55,1.7,'d3d9dd',None)
                p.c.restore()
            # The actual upper lid owns occlusion of the pupil highlight.
            p.line([x-width*.66,top,(x+width*.65,top+.1)],INK,2.3)
        relax=state['brow_relax']
        a=(-15.,-21.-4*relax);b=(3.,-17.-7*relax)
        p.line([*a,(-10.,a[1]-.35*relax,-2.,b[1]-.35*relax,*b)],INK,3.1)
        a=(21.,-17.-7*relax);b=(37.,-21.-3*relax)
        p.line([*a,(26.,a[1]-.35*relax,32.,b[1]-.35*relax,*b)],INK,3.1)
        if state['mouth_open']<.1:p.line([6.,18.4,(16.,18.4)],INK,2.35)
        else:
            p.el(11.8,18.,3.7,5.3*state['mouth_open'],'251526',INK,.75)
            p.el(12.6,20.1,1.8,2.5*state['mouth_open'],'45263a',None)



def _print_100g(p):
    # Source stencil has heavy chamfered split zeros, not seven-segment bars.
    # Native paths share the shirt support and are clipped by its silhouette.
    color='39434cda'
    p.path([260.8,431.7,(267.5,425),(273.5,425),(274.6,456.5),
            (268.6,456.6),(268.1,434.4),(263.1,437.0),'Z'],color,None)
    left=[0,5,(3,1),(10,0),(10,6),(7,7),(6,25),(10,26),(10,31),(3,31),(-1,26),'Z']
    right=[13,0,(20,1),(23,5),(21,25),(17,30),(11,31),(11,25),(14,24),(16,7),(13,6),'Z']
    for x,y in ((278.5,424.),(306.5,422.8)):
        p.c.save();p.c.translate(x,y);p.path(left,color,None);p.path(right,color,None);p.c.restore()
    p.c.save();p.c.translate(333.,419.)
    p.path([4,2,(19,0),(22,3),(21,9),(16,10),(16,6),(9,7),(6,25),
            (13,25),(14,18),(11,18),(12,13),(22,12),(19,28),(15,32),(1,32),
            (-1,28),(2,7),'Z'],color,None)
    p.c.restore()

def draw(p,frame):
    # Far arm and near arm have independent anatomical skinning domains.
    p.domain='arm_r'
    p.path([399,418,(413,430,412,453,410,478),(412,497,403,526,400,554),
            (424,562,443,552,447,539),(449,512,447,490,450,472),
            (454,452,450,434,450,419),'Z'],
           p.grad((404,450,448,493),['9fa8b3','9fa5b0','747c8c']),INK,5.6)
    p.line([419,433,(416,463,426,472,420,493),(416,511,413,531,414,543)],'72758c',3.)
    p.line([442,442,(438,465,444,493,438,514)],'ced1d84a',2.3)
    p.domain='arm_l'
    p.path([111,416,(121,433,119,459,119,480),(116,504,113,522,106,545),
            (116,561,144,565,158,548),(164,532,157,500,159,480),
            (160,459,166,440,169,420),'Z'],
           p.grad((112,440,166,482),['b5c1c8','9ea9b4','7b8495']),INK,5.8)
    p.line([150,433,(155,464,146,477,148,501),(148,520,141,540,139,549)],'74778e',3.6)
    p.line([126,441,(131,465,126,487,125,501)],'c5d2d652',2.7)

    p.domain='body'
    # A single skin surface extends beneath both source-specific caps.
    # One outer stroke owns each neck-to-shoulder edge; no closed cap seam.
    p.path(NECK,p.grad((260,290,285,388),['9298a7','aeb8c3','aeb9c6']),None)
    p.path([239,284,(258,293,296,299,330,286),(330,296,329,301,332,306),
            (296,302,267,297,237,292),'Z'],'75788b6f',None)
    p.line([237,344,(260,342,278,344,289,349)],'77758e',3.2)
    p.line([316,349,(333,342,348,340,360,340)],'77758e',3.2)
    p.path(SHIRT,p.grad((250,344,304,605),['878f9b','757d88','616975','4d586a']),None)
    p.c.save();head_native._trace(p.c,SHIRT);p.c.clip()
    p.path([392,345,(390,392,371,432,364,477),(361,520,360,564,363,606),
            (378,604),(380,551,383,510,393,477),(410,440,433,402,441,353),'Z'],
           p.grad((372,368,402,565),['4a5263','414a5a','354358']),None)
    p.path([177,379,(189,415,221,440,249,446),(223,421,210,396,197,370),'Z'],
           'a7adb52b',None)
    p.line([189,353,(192,381,191,391,181,400)],'383f51',2.9)
    p.line([391,345,(382,404,367,441,365,469),(358,518,360,562,361,590)],'212b3c',4.0)
    _print_100g(p);p.c.restore()
    p.path(SHIRT,None,INK,5.0)
    # In this static upper-body shot the caps, collar and neck deliberately
    # share one native support domain/facet field. Forearms remain arm-owned.
    p.path(LEFT_SLEEVE,p.grad((126,340,152,421),['adc2c8','9daab6','808b9b']),None)
    p.line([123,352,(116,365,111,392,107,418),(118,425,150,427,177,422),
            (178,406,182,396,182,379),(181,361,176,344,180,332)],INK,5.4)
    p.line([124,355,(119,375,123,400,128,410)],'c6d5d745',2.6)
    p.line([126,387,(130,410)],'626f80',3.6)
    p.line([174,347,(178,383,181,404,177,418)],'4d5969',2.8)
    p.path(RIGHT_SLEEVE,p.grad((409,342,433,420),['a2b0bb','8e9aa9','748293']),None)
    p.line([450,355,(453,377,455,401,459,416),(449,424,421,425,397,421),
            (400,399,404,370,396,332)],INK,5.4)
    p.line([441,385,(436,411)],'626e81',3.3)
    p.line([449,360,(448,383,451,404,454,413)],'ced2d52c',2.)
    p.line(LEFT_OUTER,INK,5.4);p.line(RIGHT_OUTER,INK,5.4)
    _head(p,frame)

