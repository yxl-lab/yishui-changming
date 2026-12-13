"""福海声景。波浪气泡、水禽、橹架、院内回声、风铃与喷泉均为本地合成。"""
from engine import *

class Lake(Track):
    def air(self,at,d,p,v,blend):
        t=seconds(d)
        x=np.zeros(len(t),'f')
        for a,b,tone in blend:
            x+=amp(tone)*noise(self.rng,t,a,b,3)
        gain=np.clip(1+.14*drift(self.rng,t,.15)+.24*drift(self.rng,t,.83)+.12*drift(self.rng,t,3.86),.12,1.58)
        x*=gain*fade(t,1.96,1.96)
        self.put(at,x,v,p)
    def ripple(self,at,length,p,v):
        # Short sheets of water fold over one another. The upper edge peaks late.
        d=length
        t=seconds(d)
        q=drift(self.rng,t,.022)
        x=noise(self.rng,t,93,355)*fade(t,d*.22,d*.69)
        x+=.84*noise(self.rng,t,537,1580)*fade(t,d*.51,d*.45)
        x+=.47*noise(self.rng,t,1620,4690)*fade(t,d*.61,d*.35)
        x*=1+.167*q+.21*drift(self.rng,t,.084)
        self.put(at,x,v-5.4,p)
    def bubbles(self,at,d,count,p,v,size):
        # Bubbles radiate short, upward-bending, damped pressure pulses.
        for j in range(count):
            start=at+d*self.u(0,1)
            f=size*2**self.u(-1.04,1.16)
            t=seconds(.105)
            ratio=self.u(.05,.44)
            y=osc(f*(1+ratio*(1-np.exp(-t*66))))
            y*=np.exp(-self.u(85,181)*t*np.sqrt(f/720))*fade(t,.0014,.028)
            self.put(start,y,self.u(v-13,v),np.clip(p+self.u(-.23,.23),-.94,.94))
    def impact(self,at,p,pitch,v,kind='wood'):
        if kind=='wood':
            modes=[(1,1,.087),(2.43,.56,.047),(3.61,.42,.023),(5.12,.17,.018)]
            d=.47
        elif kind=='bronze':
            modes=[(1,.7,2.91),(1.006,.48,2.74),(2.03,.52,2.18),(2.73,.22,1.58),
                   (3.31,.13,1.49),(4.07,.18,.88),(5.54,.08,.69),(7.11,.043,.62)]
            d=9.
        else:
            modes=[(1,1,1.08),(1.002,.41,1.21),(2.73,.29,.56),(4.68,.1,.32)]
            d=4.33
        t=seconds(d)
        x=np.zeros_like(t)
        for ratio,vol,tau0 in modes:
            x+=vol*np.sin(t*tau*pitch*ratio+self.u(0,tau))*np.exp(-t/tau0)
        x+=noise(self.rng,t,477,3590)*np.exp(-t*109)*(.66 if kind=='wood' else .125)
        x*=fade(t,.00084 if kind=='wood' else .004,d*.27)
        self.put(at,x,v,p,ref=rms(x[:int(R*d*.19)]))
    def oar(self,at,p,v,echo=False):
        self.impact(at-.126,p,.93*self.u(129,218),v-2)
        self.impact(at-.078,p,self.u(243,304),v-7)
        t=seconds(.49)
        trem=drift(self.rng,t,.019)
        yaw=166+t*88+32*np.sin(t*13.5)+11*trem
        x=(noise(self.rng,t,160,940)+.69*osc(yaw)+.24*osc(2*yaw))
        x*=fade(t,.15,.24)*(1+.43*trem)
        self.put(at-.055,x,v-5,p)
        self.ripple(at,.41,p,v)
        self.ripple(at+.157,.96,p*.85,v+1)
        self.ripple(at+.88,.48,p*.7,v-1)
        self.bubbles(at,.41,31,p,v-10,482)
        self.bubbles(at+.33,.85,52,p*.76,v-9,989)
        for k in range(4):
            self.bubbles(at+1.15+.08*k,.02,2,p*.7,v-5-k,1520)
        if echo:
            self.impact(at+.036,-p*.6,129,v-6)
            self.ripple(at+.225,1.08,-p*.7,v-5)
    def bird(self,at,p,tone,v,kind):
        # A near call, a different answer from the opposite bank, then room.
        if kind==1:
            seq=[(0,.19,[.78,.94,1.04,.82],0),(.251,.116,[.87,.96,.67],-2),
                 (.42,.148,[1.11,.91,.64],-4)]
        elif kind==2:
            seq=[(0,.126,[.9,1.16,.9],0),(.22,.39,[.88,.93,1.02,1.13,1.16,.96,.93,.98],-1),
                 (.79,.121,[.92,.77,.89],-4)]
        elif kind==3:
            seq=[(0,.35,[.965,1.05,1.03,.96],0),(.43,.52,[.98,.97,.96,.83],-1),
                 (1.12,.34,[.93,.93,.9,.89],-3)]
        else:
            seq=[(j*.085,.083,[1.03,1.12,.75],-abs(j-3)) for j in range(7)]
        for dt,d,keys,l in seq:
            t=seconds(d)
            pitch=tone*np.interp(t,np.linspace(0,d,len(keys)),keys)
            pitch*=1+.006*drift(self.rng,t,.006)+.012*np.sin(t*self.u(75,153))
            x=osc(pitch)+.13*osc(pitch*2)+.052*noise(self.rng,t,tone*.81,tone*1.27)
            x*=fade(t,d*.28,d*.31)*(1+.14*drift(self.rng,t,.009))
            self.put(at+dt,x,v+l,p)
            self.put(at+dt+.115,x,v+l-13,-p*.56)

def lake():
    p=Lake('04_Water',5711)
    # Low, soft, mostly lateral. The shorter current layer gives the wind a depth cue.
    for k in range(9):
        for s in [-1,1]:
            p.air(k*14.9,17.0,s*.72,-47.5,[(44,147,-1),(133,498,-6),(440,1810,-13),(2300,6280,-19)])
    for start,d,intensity in [(0,16,0),(16.5,7.5,2),(24,11,2),(43.11,25,0),
                             (68.3,7.6,-3),(86.14,10.82,-2),(106.69,13,.8)]:
        for s in [-1,1]:
            p.air(start,d,s*.75,-48+intensity,[(184,816,-1),(437,1631,-4),(1570,4720,-7),(4330,8300,-12)])
        for _ in range(round(d*.86)):
            a=p.u(start,start+d-1.58)
            pos=p.u(-.85,.85)
            level=p.u(-51,-45)+intensity
            p.ripple(a,p.u(.5,1.69),pos,level)
            p.bubbles(a+.32,.73,17,pos,level-8,p.u(677,1921))
    for a,d,pn,v in [(.14,1.29,-.19,-38),(.47,1.48,.28,-40),(2.08,1.09,-.47,-39),
                     (7.48,1.22,.45,-40),(11.81,1.4,-.59,-42),(15.44,1.18,.33,-38),
                     (32.04,1.85,.66,-39),(43.56,1.7,-.44,-39),(49.8,1.9,.36,-40),
                     (54.27,1.37,.38,-40),(59.38,1.28,-.36,-42),(65.68,1.06,.57,-40),
                     (90.02,1.29,.61,-41),(106.88,1.52,.35,-38),(109.11,1.23,-.43,-41),
                     (114.,1.22,.51,-40),(116.54,1.44,-.24,-37)]:
        p.ripple(a,d,pn,v)
        p.bubbles(a+d*.31,.53,26,pn,v-8,779)
    p.bubbles(.51,.095,7,-.15,-44,832)
    p.bubbles(107.38,.114,7,.13,-47,821)
    # First gust at the waterline. Air over the canopy returns in the ruins.
    for a,d,pos,v in [(16.17,4.86,-.66,-36),(17.65,5.66,.71,-39),(20.68,3.67,.38,-41),
                     (42.56,5.6,-.43,-38),(45.13,5.9,.58,-41),(53.86,4.4,.65,-42),
                     (85.07,4.71,.74,-42),(96.33,6.12,-.59,-42),(100.55,6.55,.52,-44),
                     (108.32,5.3,-.45,-41),(111.4,5.41,.59,-43)]:
        p.air(a,d,pos,v-2,[(57,194,0),(177,612,-3),(730,1860,-5),(1910,4970,-8),(4980,8050,-12)])
    for a,pos,v,echo in [(23.94,-.55,-36,0),(26.84,-.32,-37,1),(29.47,.2,-37,1),
                        (32.37,.53,-36,0),(44.05,.47,-38,0),(47.19,.29,-40,0),(50.5,.05,-42,0)]:
        p.oar(a,pos,v,echo)
    # Light footsteps and wooden latch in the court, two banks answering the morning song.
    for at,pos,tone,v,k in [(.63,.67,2053,-44,2),(2.55,-.61,2663,-49,1),
        (5.21,.39,2377,-47,0),(9.11,-.54,1864,-49,1),(15.88,-.73,2514,-44,1),
        (20.11,.45,1542,-49,2),(23.42,-.59,3372,-52,0),(33.86,-.51,2118,-44,2),
        (35.74,.62,2645,-48,1),(38.36,.45,534,-47,3),(41.23,-.71,2541,-49,1),
        (43.14,.51,2780,-46,0),(50.7,.73,1836,-49,1),(57.18,-.6,1512,-49,2),
        (61.91,.7,507,-46,3),(69.3,-.51,2180,-50,1),(75.02,.44,2430,-47,2),
        (87.67,-.69,479,-46,3),(107.5,.66,1995,-44,2),(112.03,-.48,2667,-49,1),
        (116.51,-.39,1738,-47,2)]:
        p.bird(at,pos,tone,v-3,k)
    for k,a in enumerate([34.76,35.38,36.01,36.6,37.31,38.02]):
        pos=-.56+.06*k
        p.impact(a,pos,p.u(117,172),-40-k*.7)
        p.ripple(a-.01,.161,pos,-47-k*.7)
    p.impact(40.63,.36,216,-42)
    p.impact(40.81,.41,167,-45)
    # Distant bronze enters late at Fanghu. A quieter upper partial answers it.
    p.impact(66.24,-.45,195.94,-29,'bronze')
    for a,pn,f,v in [(6.18,.5,880,-41),(16.62,-.52,1174,-43),(17.18,-.56,988,-46),
                    (33.52,.61,784,-42),(34.27,.63,1174,-47),(54.82,.46,880,-43),
                    (67.86,.43,1174,-39),(69.14,.45,880,-43),(74.44,-.47,784,-42),
                    (86.66,.51,988,-41),(87.04,.48,784,-44),(91.3,-.44,1174,-47),
                    (94.04,-.39,880,-45),(116.21,.53,784,-43)]:
        p.impact(a,pn,f,v+1,'chime')
    # The tiny water clocks merge into a broad, many-jet fountain.
    for a,d,pos,v in [(74.8,8.14,-.67,-40),(76.12,9.89,.64,-42),
                     (79.84,6.93,-.15,-43),(81.37,5.21,.54,-44)]:
        p.air(a,d,pos,v,[(121,540,-4),(440,927,-1),(930,2740,0),(2670,6980,-5),(6120,10120,-13)])
        p.bubbles(a+.43,d-.89,round(54*d),pos,v-8,1462)
    for i in range(38):
        a=p.u(75.36,85.63)
        pn=p.u(-.82,.82)
        p.ripple(a,p.u(.23,.64),pn,p.u(-45,-39))
        p.bubbles(a,.38,16,pn,-53,p.u(1010,2312))
    # Dusk insects, changing distances and periods.
    for i in range(20):
        at=p.u(86.95,96.74)
        pitch=p.u(3780,5340)
        pos=p.u(-.81,.81)
        for k in range(p.rng.integers(3,7)):
            t=seconds(p.u(.029,.046))
            y=np.sin(tau*t*pitch+.54*np.sin(t*157))*np.maximum(0,np.sin(pi*t/t[-1]))**1.51
            p.put(at+.057*k,y,p.u(-62,-54),pos)
    p.done(1.81,.019,.182,4520,points=(0,1,2,0,16,0,17,1,24,0,37,0,44,0,56,1,65,0,
           71,0,75,.5,79,0,84,-.5,87,0,96,0,98.37,-4,103,-4,106,-2,107,1,112,0,116,1,120,0))
if __name__=='__main__':
    lake()
