"""R08 proposal: native, source-observed wide-foot foreground occlusion.

Replace only room_native.draw_contact_foreground with the function below.
No source image, foot contour, camera, or background geometry is consumed.
The three actual source frames 8058/8098/8117 define the bounded support;
this remains a proposal pending same-frame native renders.
"""


def draw_contact_foreground(p):
    """Loaded-foot earth lip in fixed world/design coordinates.

    The far foot's descending toe edge at x~472 remains exposed.  A local,
    softly graded bank breaks its horizontal sole across x~475--495.  The
    upper ankle is intentionally not masked: its contour/rim discrepancy
    requires a separate geometric/material review, not a larger cover.
    """
    # Retain the established basin lip and the near-foot patch exactly.
    p.path([364,350.5,(373,352.5,394,354.4,415,354.5),
            (438,355.5,463,356,484,354.5),(508,353.5,525,351.5,533,349.8),
            (533,352.2),(523,355,508,356.5,485,357.5),
            (462,359,435,359,414,358),(393,357.5,373,355,364,352.3),'Z'],
           p.grad((375,354,530,354),['302c39e8','383342ec','6f6477d9']),None,0)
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
