"""One shared source-specific shoulder/neck boundary in the V1 design gauge.

Sleeve caps consume the same cubic segments as the neck silhouette. Their
upper edges do not add another closed contour or a flat horizontal cap.
All upper surfaces use the same body support, appropriate to this fixed-pose
frontal shot; underarm/forearm articulation retains its existing own support.
"""
LEFT_CAP=[180,332,(156,335,134,341,123,352)]
RIGHT_CAP=[396,332,(422,339,442,347,450,355)]
LEFT_OUTER=[237,276,(241,294,240,305,229,312),(211,323,197,326,180,332),*LEFT_CAP[2:]]
RIGHT_OUTER=[330,276,(329,294,328,304,338,311),(352,319,375,322,396,332),*RIGHT_CAP[2:]]
NECK=[*LEFT_OUTER,(119,364),(176,369),(194,359),(236,381),(312,389),
      (357,380),(389,357),(446,365),(450,355),
      (442,347,422,339,396,332),(375,322,352,319,338,311),
      (328,304,329,294,330,276),'Z']
SHIRT=[197,337,(192,348,213,370,244,380),(271,389,295,389,310,388),
       (352,381,389,365,384,333),(396,332),
       (422,339,442,347,450,355),(438,410,413,443,393,477),
       (383,516,379,561,377,604),(310,614,247,613,185,607),
       (182,565,182,510,174,468),(176,442,176,430,177,422),
       (182,395,183,363,180,332),(197,337),'Z']
LEFT_SLEEVE=[*LEFT_CAP,(116,365,111,392,107,418),
             (118,425,150,427,177,422),(178,406,182,396,182,379),
             (181,361,176,344,180,332),'Z']
RIGHT_SLEEVE=[*RIGHT_CAP,(453,377,455,401,459,416),
              (449,424,421,425,397,421),(400,399,404,370,396,332),'Z']
