"""Episode adapter; leaves accepted EP01 renderer and its five assets intact."""
from __future__ import annotations
import hashlib, math
from pathlib import Path
import skia
import render as original
from src import ep02 as episode
from render import paint,line_path,rgba,smooth,clamp,WHITE,TEXT_WHITE,RED

class EpisodeRenderer(original.Renderer):
    def _input_hash(self):
        h=hashlib.sha256(super()._input_hash().encode())
        for p in (Path(__file__),Path(episode.__file__)):
            h.update(p.read_bytes())
        return h.hexdigest()
    def headers(self,c,frame):
        day=frame["day"]
        self.text(c,f"DAY {day}",540,204,96,tracking=18,
                  target_width={1:310,30:400,100:475,365:478}[day],glow=10)
        for name,x,width in [("motivation",180,243),("discipline",540,231),("obsession",900,226)]:
            col=RED if name=="obsession" else TEXT_WHITE
            self.text(c,name.upper(),x,387,33,tracking=5,target_width=width,color=col,glow=7 if name=="obsession" else 3)
            count=frame["counters"][name]
            self.text(c,f"{count}/5",x,440,60,tracking=4,color=(236,197,201) if name=="obsession" else (233,233,233),
                      glow=9,glow_color=RED if name=="obsession" else None)
            for i in range(5):
                xx=x-69+i*29
                p=paint(col if i<count else (44,44,46),1.)
                c.drawRoundRect(skia.Rect.MakeLTRB(xx,518,xx+22,526),3,3,p)
    def injury(self,c,frame):
        # No detached limb/blood from EP01. Gentle new dawn before the actors.
        if frame["day"]==365:
            q=smooth(43.8,49.8,frame["time"])
            self.radial(c,540,1115,830,(122,92,59),q*.20)
    def actor(self,c,a,t,opacity=1.):
        points=a["points"]
        strain=a.get("strain",0)
        if strain>.01:
            for side in ("l","r"):
                chain=[points["wrist_"+side],points["elbow_"+side],points["shoulder_"+side]]
                c.drawPath(line_path(chain),paint((163,27,43),opacity*strain*.72,35,13))
        # Reuse exact white-core body/phone painter; suppress old injury marks.
        super().actor(c,{**a,"strain":0},t,opacity)
        if a.get("bar_front",0)>.01:
            x=points["pelvis"][0]
            # At top support the narrow hip area is behind the original bar.
            # Do not overpaint hands, face, or the adjacent lanes.
            c.save();c.clipRect(skia.Rect.MakeLTRB(x-28,822,x+28,834))
            self.asset(c,"bar",(33,822,1047,1564),tint=(79,79,79),alpha=a["bar_front"]*opacity)
            c.restore()
    def winter_surface(self,c,t):
        return super().winter_surface(c,t+1.8)
    def weather(self,c,frame):
        # Preserve EP01 rain/snow fields, shift global origin to new chapter.
        t=frame["time"]+(2.5 if frame["day"]==100 else 1.9 if frame["day"]==365 else 0)
        return super().weather(c,{**frame,"time":t})
    def captions(self,c,frame):
        t=frame["time"];actors={a["name"]:a for a in frame["actors"]}
        for start,end,who,label in episode.CONFIG["captions"]:
            if not start<=t<end:continue
            alpha=min(smooth(start,start+.09,t),1-smooth(end-.13,end,t))
            if end==50:alpha=smooth(start,start+.12,t)
            if who=="global":
                self.text(c,label,540,556,46 if t<3 else 42,tracking=4,max_width=900,
                          red_words=["5","YOU"],alpha=alpha,glow=6,reveal=clamp((t-start)/.24))
            else:
                x=CENTRE=episode.CENTRES[who]
                h=actors[who]["points"]["head"][1]
                y=max(554,h-116)
                # Keep above heads, within each lane and separate from the goal line.
                if t<2.6:y=max(y,635)
                self.text(c,label,x,y,32,tracking=3,max_width=316,
                          red_words=["TOMORROW.","AHEAD.","AGAIN.","MORE."],alpha=alpha,
                          glow=5,reveal=clamp((t-start)/.18))

def main():
    # Isolated entrypoint: imported baseline main constructs subclass and
    # calls its existing rendering loop; EP01 source files remain unchanged.
    original.Renderer=EpisodeRenderer
    original.evaluate=episode.evaluate
    original.N_FRAMES=episode.N_FRAMES
    original.main()
if __name__=="__main__":main()
