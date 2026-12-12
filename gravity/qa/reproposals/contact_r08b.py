"""Native foreground earth at actual wide frames8058--8117.

R08B removes the hard flat front strip seen in native pixel comparisons.
The far-foot occlusion mask and near-foot contact patch remain unchanged.
Only geometry and native shader fields are emitted, never reference pixels.
"""
from room_native import _soft_field, _material_wear


def draw_contact_foreground(p):
    """Loaded-foot earth lip in fixed world/design coordinates.

    The far foot's descending toe edge at x~472 remains exposed.  A local,
    softly graded bank breaks its horizontal sole across x~475--495.  The
    upper ankle is intentionally not masked: its contour/rim discrepancy
    requires a separate geometric/material review, not a larger cover.
    """
    # The observed near edge is shallow worn earth, with rounded falloff and
    # broken local ridges. The former opaque constant-depth strip made an
    # unsupported flat slab and square endpoints in all three actual keys.
    _soft_field(p,448,357.0,89,4.3,
        [(0,'302b3e8c'),(.6,'342e4170'),(.86,'3f374b35'),(1,'49415600')])
    lip=p.grad((450,350,450,361),
        [(0,'72677700'),(.20,'7567798c'),(.43,'4a4054e0'),
         (.68,'423a4bc0'),(.90,'5d526247'),(1,'70667400')])
    p.path([360.4,351.0,(369,351.7,379,354.1,389,354.4),
            (397,354.9,406,355.5,415,355.1),
            (424,355.0,432,355.8,442,355.4),
            (454,355.6,468,355.8,480,354.8),
            (491,354.0,501,354.5,511,353.0),
            (520,352.7,528,351.0,535.1,349.9),
            (535.4,352.8,529,354.1,524,355.3),
            (515,357.5,502,357.2,491,358.2),
            (479,358.6,467,359.3,455,359.0),
            (443,359.9,430,358.5,418,358.9),
            (405,359.0,394,357.9,384,357.0),
            (374,355.9,365,355.1,360.4,351.0),'Z'],lip,None,0)
    _material_wear(p,lip,.28,.55,.32)

    # Existing back-rim geometry stays cached. These source-visible side
    # crests lie outside the feet, so they cannot conceal an ankle defect.
    crests=[
        [358.7,350.4,(359.2,347.9),(362.8,348.0),(362.0,346.7),
         (366.2,347.0),(365.5,345.6),(370.0,345.1),(371.7,346.2),
         (376.4,345.0),(379.8,345.8),(377.3,348.9),
         (370.8,351.9),(363.7,353.1),'Z'],
        [512.5,345.7,(516.7,344.8),(519.0,346.0),(521.8,346.0),
         (522.3,347.2),(526.6,346.8),(528.0,348.0),(532.6,348.0),
         (532.0,349.0),(536.5,350.0),(534.4,352.7),
         (528.5,353.4),(521.0,351.6),(515.8,348.8),'Z']]
    crest=p.grad((449,344,449,355),
        [(0,'a598a33b'),(.27,'897c8bba'),(.58,'66586ee6'),
         (.82,'55475c9b'),(1,'5f526700')])
    for q in crests:p.path(q,crest,None,0)
    _material_wear(p,crest,.33,.6,.35)
    for q in [
        [359.9,348.7,(362.1,347.9),(364.9,348.7)],
        [365.6,346.6,(369.6,346.0),(371.5,346.7)],
        [373.0,346.5,(376.4,345.9),(378.1,346.1)],
        [514.7,346.6,(517.5,346.0),(519.0,346.8)],
        [522.8,348.2,(525.6,347.7),(527.9,348.8)],
        [530.0,349.5,(532.5,349.2),(534.1,350.0)]]:
        p.path(q,None,'d0bac176',.62)
    # Broken horizontal scrape marks, positioned on the front bank face.
    for q in [
        [366,352.9,(371.9,353.5,378.2,354.2,383.4,354.3)],
        [390.1,356.0,(397.8,356.8,405.1,357.0,410.1,356.9)],
        [420.2,356.6,(427.4,356.9,432.1,357.3,438.5,356.9)],
        [452.2,357.3,(461.3,357.8,468.1,357.6,474.5,357.0)],
        [483.4,356.2,(492.2,356.3,499.8,355.9,505.4,355.2)],
        [516.5,354.0,(522.5,353.9,528.3,352.4,531.0,352.0)]]:
        p.path(q,None,'b29ea74a',.48)
    # Preserve the established near-foot patch exactly.
    p.path([415,350.4,(420,348.8,425,349.1,429,351.8),
            (421,352.5),(415,351.8),'Z'],'5b4d59e8',None,0)

    # The bank crest undulates rather than following a straight mask edge.
    # Radial alpha falloffs produce native feathering in both directions;
    # the clip only bounds the observed earth, never the upper ankle/cuff.
    p.c.save()
    p.c.new_path()
    p.c.move_to(473.3,350.7)
    p.c.curve_to(475.3,350.2,475.7,348.5,478.6,348.0)
    p.c.curve_to(481.2,347.4,483.8,348.2,486.2,347.7)
    p.c.curve_to(489.1,347.2,492.9,347.2,494.5,348.4)
    p.c.curve_to(496.0,349.1,497.1,350.0,498.1,351.3)
    p.c.curve_to(495.5,353.8,490.5,354.7,483.4,354.7)
    p.c.curve_to(477.6,354.5,474.2,353.6,473.3,350.7)
    p.c.close_path()
    p.c.clip()

    def bank_lobe(x, y, rx, ry, stops):
        # CanvasUV retains this local coordinate system for the material.
        p.c.save()
        p.c.translate(x,y)
        p.c.scale(rx,ry)
        p.el(0,0,1,1,p.grad((0,0,1),stops),None,0)
        p.c.restore()

    bank_lobe(479.8,350.4,6.5,2.7,
        [(0,'635d73fa'),(.56,'645e75f7'),(.73,'5c566cce'),
         (.89,'544e6650'),(1,'514c6200')])
    bank_lobe(486.0,350.3,8.2,2.8,
        [(0,'736c82ff'),(.43,'716a80ff'),(.69,'676074df'),
         (.87,'5a536b62'),(1,'544e6500')])
    bank_lobe(492.0,350.1,5.6,2.5,
        [(0,'766f83f5'),(.40,'746d82f3'),(.70,'696175b8'),
         (.89,'60596b3b'),(1,'58516700')])
    # The lower scuffed face is darker than the lip, as in the reference.
    bank_lobe(484.6,352.4,11.0,1.8,
        [(0,'514c5fe6'),(.37,'514b5fe0'),(.72,'514a5b80'),
         (1,'4e465700')])
    p.c.restore()

    # Small broken scuffs restore the observed low-contrast grain, without
    # drawing a substitute black outline along the concealed sole.
    p.path([475.4,351.0,(478.1,350.8,481.2,351.6,483.2,351.3)],
           None,'b0a4b323',.42)
    p.path([485.6,352.1,(488.1,351.9,491.5,352.4,494.1,352.0)],
           None,'302a3b33',.42)
    p.path([373,352.2,(387,354.4,402,355.0,413,355.2)],None,'b3a1ad36',.55)
