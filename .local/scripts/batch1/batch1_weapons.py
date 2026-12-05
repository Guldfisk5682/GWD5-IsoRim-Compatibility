"""Sprite-traced closed, beveled weapons with integrated two-sided face details."""
import math
from batch1_common import *

def charge(family,mats,name,x=.60,z=1.04,y=.10):
    s=Surface(family)
    # Pixel-proportioned octagonal breech, twin forward prongs and twin rail nose.
    poly=[(-.37,-.10),(-.27,-.285),(-.08,-.285),(-.025,-.18),(.18,-.18),(.205,-.12),
          (.02,-.12),(.055,-.075),(.83,-.075),(.875,-.035),(.875,.035),(.83,.075),
          (.055,.075),(.02,.12),(.205,.12),(.18,.18),(-.025,.18),(-.08,.285),(-.27,.285),(-.37,.10),(-.335,.075),(-.335,-.075)]
    marks=[]
    marks.append((rect(-.10,.855,-.019,.019),'gun_dark'))
    motif=[(-.28,0),(-.235,-.028),(-.18,-.025),(-.14,-.13),(-.08,-.095),(-.025,0),(-.08,.095),(-.14,.13),(-.18,.025),(-.235,.028)]
    marks.append((motif,'gun_dark'))
    for sign in (-1,1):
        for j in range(5): marks.append((rect(-.23+j*.025,-.218+j*.025,sign*.19-.026,sign*.19+.026),'gun_dark'))
        # Cooling coils read cyan between the forward prongs and barrel rails.
        marks.append(([(.045,sign*.080),(.175,sign*.080),(.165,sign*.112),(.025,sign*.112)],'cyan'))
        for j in range(3):
            yy=.06+j*.035
            marks.append(([(yy,sign*.082),(yy+.012,sign*.082),(yy+.002,sign*.109),(yy-.01,sign*.109)],'steel'))
    marks.append((rect(-.334,-.26,.06,.14),'gun_dark'))
    def mv(pp): return [(a+y,b+z) for a,b in pp]
    s.slab(mv(poly),x-.055,x+.055,'taupe',.014,[(mv(p),m) for p,m in marks],side_mat='gun_dark')
    # Real recessed energy coils bridge the two open cooling channels. Painting
    # their empty-space projection on the receiver cap would produce no faces.
    for sign in (-1,1):
        lo,hi=sorted((sign*.079,sign*.120))
        stripes=[]
        for j in range(3):
            a=.072+j*.036
            stripes.append((mv([(a,lo), (a+.010,lo), (a+.024,hi), (a+.014,hi)]),'steel'))
        s.slab(mv(rect(.043,.183,lo,hi)),x-.043,x+.043,'cyan',.004,stripes)
    return s.object(name,mats)

def psy(family,mats,name,x=.60,z=1.04,y=.10):
    s=Surface(family)
    # Rear is rounded/chamfered; open muzzle forks run along +Y.
    poly=[(-.29,-.10),(.36,-.10),(.41,-.015),(.60,-.015),(.64,-.085),(.79,-.085),
          (.735,.015),(.49,.015),(.57,.085),(.87,.085),(.915,.17),(.755,.17),
          (.70,.125),(.26,.125),(.30,.18),(-.02,.18),(-.105,.10),(-.29,.10),(-.315,.055),(-.315,-.055)]
    marks=[([(-.12,-.065),(.30,-.065),(.34,.04),(.30,.105),(-.05,.105)],'olive'),
           ([(.045,.035),(.17,.035),(.19,.057),(.065,.057)],'lime'),
           ([(.76,.105),(.87,.105),(.85,.147),(.77,.147)],'olive'),
           ([(.66,-.061),(.76,-.061),(.735,-.025),(.64,-.025)],'olive')]
    def mv(pp): return [(a+y,b+z) for a,b in pp]
    s.slab(mv(poly),x-.05,x+.05,'dark',.016,[(mv(p),m) for p,m in marks])
    return s.object(name,mats)

def sword(family,mats,name,x=.88,z=.63,y=.10):
    s=Surface(family)
    # The heavy drive housing and chain bar meet along a deliberately hidden join.
    house=[(-.44,-.24),(-.34,-.37),(-.02,-.37),(.07,-.24),(.07,.24),(-.02,.37),(-.34,.37),(-.44,.24)]
    housing_marks=[]
    for sign in (-1,1):
        for j in range(5): housing_marks.append((rect(-.28+j*.035,-.262+j*.035,sign*.245-.036,sign*.245+.036),'gun_dark'))
    # Four diagonal braces, orange circular hub, dark inner spokes and injector.
    for sign1 in (-1,1):
        for sign2 in (-1,1):
            housing_marks.append((stroke([(-.18+sign1*.04,sign2*.04),(-.18+sign1*.09,sign2*.10)],.022),'gun_dark'))
    housing_marks += [(circle(-.18,0,.086,n=10),'orange'),(circle(-.18,0,.058,n=12),'core')]
    for j in range(4):
        a=j*math.tau/4
        housing_marks.append((circle(-.18+math.cos(a)*.036,math.sin(a)*.036,.016,n=5),'orange'))
    housing_marks.append(([(-.14,-.035),(.00,-.035),(.13,0),(.00,.035),(-.14,.035)],'orange'))
    def mv(pp): return [(a+y,b+z) for a,b in pp]
    # Chain path is a capsule with real, alternating serrations around its nose.
    path=[]
    for j in range(9):
        a=.03+j*.105
        path.extend([(a,.258),(a+.025,.284),(a+.066,.284),(a+.083,.258)])
    for j in range(11):
        a=math.pi/2-j*math.pi/10
        rad=.275 if j%2==0 else .303
        path.append((1.01+rad*math.cos(a),rad*math.sin(a)))
    for j in reversed(range(9)):
        a=.03+j*.105
        path.extend([(a+.083,-.258),(a+.066,-.284),(a+.025,-.284),(a,-.258)])
    # Closed capsule inlays: bright outer track, orange inner edge, metallic guide.
    def capsule(r):
        return [(0,r),(1.01,r)]+[(1.01+r*math.cos(math.pi/2-j*math.pi/14),r*math.sin(math.pi/2-j*math.pi/14)) for j in range(1,15)]+[(0,-r)]
    s.slab(mv(path),x-.047,x+.047,'gun_dark',0,
           [(mv(capsule(.242)),'gold'),(mv(capsule(.195)),'orange'),(mv(capsule(.177)),'gold'),(mv(capsule(.145)),'guide')])
    s.slab(mv(house),x-.09,x+.09,'taupe',.025,[(mv(p),m) for p,m in housing_marks],side_mat='gun_dark')
    # Solid orange injector spikes extend beyond the receiver onto the guide.
    # Both faces share the same 3D detail; the housing inlay blends their base.
    for side in (-1,1):
        points=[(x+side*.09,y-.11,z-.035),(x+side*.09,y-.11,z+.035),
                (x+side*.09,y+.13,z),(x+side*.103,y-.11,z)]
        ii=s.ring(points)
        for face in ((0,1,2),(0,3,1),(1,3,2),(2,3,0)):s.face([ii[i] for i in face],'orange')
    return s.object(name,mats)
