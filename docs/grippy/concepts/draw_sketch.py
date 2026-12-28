from math import *
def gear(cx,cy,rx,ry,n,d,fill,dy=0):
    p=[]
    for i in range(n*4):
        a=2*pi*i/(n*4); k=1+d if i%4 in (1,2) else 1
        p.append(f"{cx+rx*k*cos(a):.1f},{cy+ry*k*sin(a)+dy:.1f}")
    return f'<polygon points="{" ".join(p)}" fill="{fill}" stroke="#27313a" stroke-width="1"/>'
o='''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="600" viewBox="0 0 900 600" font-family="Helvetica,Arial,sans-serif" font-size="17" fill="#1f2933"><rect width="900" height="600" fill="#fff"/>
<text x="30" y="40" font-size="24" font-weight="bold">Grippy: low version, rectangular plate</text>
<g transform="translate(0 36)"><rect x="160" y="335" width="550" height="165" rx="45" fill="#27313a"/></g><path d="M160 380h550v36h-550z" fill="#27313a"/><rect x="160" y="335" width="550" height="165" rx="45" fill="#3e4c59"/>'''
# toothed turntable
o+=gear(455,412,150,46,56,.045,"#1f7a70")+gear(455,398,150,46,56,.045,"#33a394")
# turntable pinion
o+=gear(632,438,30,13,12,.2,"#a8620f")+gear(632,428,30,13,12,.2,"#d97b29")+'<ellipse cx="632" cy="418" rx="19" ry="8" fill="#c9342b"/>'
# short cheeks
o+='<path d="M385 402V350a40 40 0 0 1 80 0v52z" fill="#2a8c80"/>'
# hand
o+='''<g transform="translate(425 350) rotate(-25)">
<rect x="-8" y="-40" width="115" height="78" rx="14" fill="#1f7a70"/>
<path d="M102 -30L170 -36L196 -21L190 -12L166 -19L104 -9z" fill="#9aa5b1" stroke="#52606d" stroke-width="2"/>
<path d="M102 30L170 36L196 21L190 12L166 19L104 9z" fill="#9aa5b1" stroke="#52606d" stroke-width="2"/>
<rect x="166" y="-20" width="30" height="10" rx="4" fill="#d97b29"/><rect x="166" y="10" width="30" height="10" rx="4" fill="#d97b29"/>
<path d="M181 -9V9" stroke="#c9342b" stroke-width="2.5" stroke-dasharray="4 4"/></g>'''
# tilt worm gear + knob
o+=gear(425,350,32,32,20,.13,"#d97b29")+'<circle cx="425" cy="350" r="9" fill="#27313a"/>'
o+='<rect x="340" y="382" width="100" height="18" rx="5" fill="#9aa5b1"/>'+"".join(f'<path d="M{x} 382l7 18" stroke="#52606d" stroke-width="3"/>' for x in range(392,436,9))+gear(336,391,9,22,14,.15,"#c9342b")
o+='''<path d="M225 430L355 456V480L225 454z" fill="#155e56"/><path d="M225 430L250 409L380 434L355 456z" fill="#2a8c80"/>
<ellipse cx="270" cy="425" rx="15" ry="9" fill="#2f9e57"/><ellipse cx="312" cy="434" rx="15" ry="9" fill="#c9342b"/><ellipse cx="348" cy="441" rx="9" ry="6" fill="#4c8dff"/>
<g stroke="#52606d" stroke-width="1.2" fill="none"><path d="M560 160L590 265"/><path d="M215 205L415 330"/><path d="M165 320L330 388"/><path d="M150 525L265 432"/><path d="M735 320L645 420"/><path d="M790 225L495 320"/></g>
<text x="470" y="125" font-weight="bold">Soft jaws with a beam</text><text x="470" y="146">Low over the plate</text>
<text x="70" y="175" font-weight="bold">Tilt gear</text><text x="70" y="196">Holds the angle, no droop</text>
<text x="55" y="290" font-weight="bold">Tilt knob</text><text x="55" y="311">Turns a worm</text>
<text x="60" y="545" font-weight="bold">Grip, Release, light</text>
<text x="690" y="285" font-weight="bold">Turn knob</text><text x="690" y="306">Gear on a toothed disc</text>
<text x="720" y="195" font-weight="bold">Motor box</text><text x="720" y="216">Is the arm</text>
<text x="330" y="580">Weighted plate, size not decided</text></svg>'''
import pathlib; (pathlib.Path(__file__).parent/"sketch-3-low-rect.svg").open("w").write(o)
