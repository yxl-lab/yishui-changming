"""Place the principal ensembles and their linked, independently editable buildings."""
from garden import *

def fuhai(parent):
    c=collection('01　蓬岛瑶台 ｜ 一池三山',parent)
    pad(c,'瑶台 · 石砌岛心',-3,10,28,15,G+.11,False)
    pad(c,'临水月台',-3,-2.6,18,9.5,G+.12,True,gap=6)
    hall(c,'蓬岛瑶台 · 正殿',-3,11,16,10,'gold',2,z=G+.12)
    hall(c,'东暖阁',10.6,9,10,5.4,'teal',a=pi/2,z=G+.11)
    hall(c,'西暖阁',-16.6,9,10,5.4,'teal',a=-pi/2,z=G+.11)
    gate(c,'仙山牌楼',-3,-2.6,11.5,'teal',z=G+.13)
    g=Geo();stair(g,-3,-7.35,G+.12,6,-.22,6);g.done(c,'游船埠头 · 石阶')
    corridor(c,'碧瓦小廊',[(-16,15),(-16,18),(10,18),(10,15)],G+.11,'teal',1.75)
    hall(c,'西岛 · 值房院',-40,10,11,6.2,'slate',1,a=-.14)
    hall(c,'东岛 · 瀛海仙山亭',33,6,7.8,7.8,'gold',1,'hex',.13)
    zig(c,'西曲桥',[(-32.8,9),(-28.6,9),(-26,5.4),(-19.8,5.4)],2.2)
    zig(c,'东曲桥',[(13.6,5),(19.5,5),(22.5,2.9),(27.6,5.8)],2.2)
    for x,y,k,s in [(-41,15,'pine',1.25),(-36,5.2,'maple',.77),(-45,6,'willow',.87),(-19,14,'pine',1.18),(-12,1,'apricot',.92),(7,1,'pine',1.15),(13,14,'maple',1.05),(36.8,9.5,'pine',1.18),(29.8,10,'maple',.81)]:
        plant(c,x,y,k,s,2,(x*.23)%tau)
        reserve(x,y,4.5,4.5)
    c=collection('02　方壶胜境 ｜ 山字形白石崇基',parent)
    # Raised white plinths and three double-eaved forward pavilions.
    pad(c,'琼岛 · 大平台',39,78,69,16,3.27,True,gap=14)
    pad(c,'后殿 · 青砖院面',39,96,71,25,3.27)
    for j,x in enumerate((15,39,63)):
        mid=j==1
        y=48.5 if mid else 56
        w=16 if mid else 13
        z=3.5 if mid else 3.28
        label='西中东'[j]
        pad(c,label+' · 白玉崇基',x,y,w+2.2,w+1.9,z,True,gap=5.6)
        g=Geo();stair(g,x,y-w/2-.95,z,5.6,-.22,11)
        g.done(c,label+' · 水阶')
        pad(c,label+' · 甬道',x,(y+w/2+70)/2,7.1,70-y-w/2+1,z)
        hall(c,label+' · 重檐金顶大亭',x,y,w-1.3,w-1.3,'gold',2,'point',z=z)
        for s in (-1,1):
            g=Geo();rail(g,(x+s*3.14,y+w/2+.8),(x+s*3.14,70),z);g.done(c,label+' · 水廊石栏')
        hall(c,label+' · 前排楼阁',x,78,21 if mid else 14.5,11.5 if mid else 8.8,'gold' if mid else 'teal',2,z=3.28)
        hall(c,label+' · 后排殿宇',x,98,23 if mid else 15,13 if mid else 10,'gold',2 if mid else 1,z=3.28)
    for x in [7,71]:
        corridor(c,'朱柱回廊',[(x,77),(x,90),(x,103)],3.28,'teal')
    corridor(c,'殿间长廊',[(10,89),(68,89)],3.28,'gold')
    for x in (24,54):gate(c,'山门',x,89,8,'teal',z=3.28)
    for x in [2,76]:
        for y in [81,87,95,102,107]:
            plant(c,x,y,'cypress',1.15,(y//2)%3,y)
    c=collection('03　福海沿岸 ｜ 望瀛洲 · 平湖秋月',parent)
    for name,x,y,w,d,style,a,roof,tiers in [
          ('平湖秋月',-14,94,17,9,'hip',-.12,'slate',1),('接秀山房',87,7,10,6,'hip',pi*.45,'slate',1),
          ('望瀛洲',-84,2,8,8,'hex',.12,'teal',2),('别有洞天',-7,-81,12,8,'hip',pi-.16,'slate',1),
          ('涵虚朗鉴',-57,-50,7.2,7.2,'point',.35,'slate',2),('夹镜鸣琴',77,-44,7,7,'hex',.2,'teal',1)]:
        z=G+.13
        pad(c,name+' · 小筑',x,y,max(w,d)+1.4,max(d,w if abs(a)>1 and a<2 else 0)+1.25,z)
        hall(c,name,x,y,w,d,roof,tiers,style,a,z)
    for x,y,a,b in [(-17,-16,.295,1),(24,28,-.53,1),(-61,15,.86,0),(48,-15,-.2,0),(18,-49,.38,0),(-29,42,.08,0)]:
        boat(c,x,y,a,bool(b))

def jiuzhou(parent):
    c=collection('04　正大光明 ｜ 大宫门 · 前湖',parent)
    pad(c,'御道与院面',-147,-117,71,42,G+.09)
    corridor(c,'西侧宫墙',[(-153,-136),(-183,-136),(-183,-97),(-159,-97)],G+.1,'slate',1.55,True)
    corridor(c,'东侧宫墙',[(-141,-136),(-111,-136),(-111,-97),(-135,-97)],G+.1,'slate',1.55,True)
    hall(c,'正大光明殿',-147,-105,27,12.3,'slate',z=G+.1)
    hall(c,'大宫门',-147,-134,19.5,7.7,'slate',z=G+.1,op=True)
    for sign in (-1,1):
        x=-147+sign*23
        hall(c,'朝房',x,-118,22,6.8,'slate',a=-sign*pi*.5,z=G+.11)
        corridor(c,'东西廊房',[(x,-129),(x,-132),(-147+sign*10,-132)],G+.12,'slate',3.2)
        gate(c,'宫门外牌坊',-147+sign*23,-141,11,'slate',z=G+.05)
        for y in [-126,-120,-114]:
            plant(c,-147+sign*14,y,'cypress',1.1,1,y,z=G+.14)
    g=Geo()
    g.box((-147,-119,G+.15),(5.6,20,.13),'stone')
    for i in (-1,1):g.box((-147+i*3.1,-119,G+.17),(.25,20,.12),'ivory')
    g.done(c,'御路')
    hall(c,'勤政亲贤',-94,-104,17,9,'slate',a=.06)
    bridge(c,'前湖 · 南大桥',(-147,-96),(-147,-68.8),4.5,3,2.25)
    boat(c,-124,-82,.28,False)
    c=collection('05　九洲清晏 ｜ 三进院 · 后湖九洲',parent)
    pad(c,'九洲岛 · 青砖院落',-147,-49,40,39.7,G+.1)
    for i,n in enumerate(['圆明园殿','奉三无私','九洲清晏殿']):
        hall(c,n,-147,-63+i*14,20 if i!=1 else 16,8.2,'slate',z=G+.11)
    for s in [-1,1]:
        x=-147+s*14.65
        for j in [-58,-40]:
            hall(c,'天地一家春' if s==1 else '乐安和',x,j,11.4,4.8,'teal' if j==-40 else 'slate',a=-s*pi/2,z=G+.11,detail=0)
        corridor(c,'曲廊',[(x,-66),(x+s*4.75,-66),(x+s*4.75,-32),(x,-32)],G+.14,'slate',1.8)
        for y in [-55,-44]:plant(c,-147+s*10.5,y,'pine' if y==-44 else 'maple',.85,1,y,z=G+.15)
    for n,x,y,w,d,s,r,t,a in [
       ('镂月开云',-103,-44,16,8,'hip','teal',1,-.22),('天然图画',-99,17,15,8,'hip','slate',2,1.41),
       ('碧桐书院',-113,47,16,8,'hip','slate',1,.11),('慈云普护',-147,49,20,10,'hip','slate',1,0),
       ('上下天光',-182,34,15,9,'hip','slate',2,-.39),('杏花春馆',-194,-44,15,8,'hip','slate',1,.37),
       ('坦坦荡荡',-180,-24,7,7,'point','slate',1,.22),('光风霁月',-92,-16,7,7,'hex','slate',1,0)]:
        pad(c,n+' · 露台',x,y,(d if a>1 else w)+1.5,(w if a>1 else d)+1.45,G+.1)
        hall(c,n,x,y,w,d,r,t,s,a,G+.1)
    for i in [-1,1]:
        hall(c,'配殿',-147+i*12,52,10,4.8,'slate',a=pi/2,z=G+.14,detail=0)
    # Wan Fang An He. Waterborne bent arms of the traditional wan plan.
    x,y=-196,4
    for j in range(4):
        a=j*pi/2
        p=(x+8.4*cos(a),y+8.4*sin(a));q=(p[0]-8.4*sin(a),p[1]+8.4*cos(a))
        corridor(c,'万方安和 · 曲折水廊',[(x,y),p,q],G,'slate',4.1)
        g=Geo()
        for u,v in [((x,y),p),(p,q)]:
            xx,yy,l,ang=part(u,v)
            g.box((xx,yy,G-.23),(l,4.3,.5),'claret',ang)
            for k in [0,.5,1]:
                for s in [-1,1]:
                    bx=u[0]+(v[0]-u[0])*k-s*1.62*sin(ang);by=u[1]+(v[1]-u[1])*k+s*1.62*cos(ang)
                    g.beam((bx,by,-1),(bx,by,G-.3),.26,'stone')
        g.done(c,'万方安和 · 水中石柱')
    hall(c,'万方安和 · 中亭',x,y,5.8,5.8,'slate',1,'point',z=G)
    for n,p,q in [('棕亭桥',(-128,-55),(-112,-54)),('如意桥',(-167,-54),(-183,-57)),('杏花桥',(-199,-19),(-194,-6.4)),('接廊',(-197,14.3),(-191,28)),('迴桥',(-171,52),(-160,50)),('慈云桥',(-134,45),(-123,43)),('碧桐桥',(-105,41),(-97,25)),('画桥',(-99,5),(-95,-12)),('景桥',(-89,-38),(-79,-47))]:
        bridge(c,n,p,q,2.65,1,1.83)
    boat(c,-143,13,-.2,True);boat(c,-168,-10,.83,False)
    c=collection('06　北苑 ｜ 文源阁 · 濂溪乐处',parent)
    for n,x,y,w,d,ss,r,t in [('文源阁',-172,95,18,10,'hip','slate',2),('舍卫城',-97,85,16,8,'hip','gold',1),('濂溪乐处',-139,91,10,6,'hip','slate',1),('北远山村',-41,109,7,7,'point','slate',1),('山亭',-205,64,6,6,'hex','slate',1)]:
        pad(c,n+' · 砌台',x,y,w+1.2,d+1.2,G+.13)
        hall(c,n,x,y,w,d,r,t,ss,z=G+.14)
    bridge(c,'濂溪乐处 · 石拱桥',(-143,74),(-140,87),2.6)
    bridge(c,'曲溪',(-115,72),(-109,102),2.8,3)

def changchun(parent):
    c=collection('07　长春园 ｜ 海岳开襟',parent)
    x,y=161,28
    g=Geo()
    for z0,z1,r,m in [(-1,.55,22,'bridge'),(.55,.85,22.3,'ivory'),(.85,2.07,21.6,'stone'),(2.07,2.42,21.96,'ivory'),(2.42,3.29,15,'bridge'),(3.29,3.58,15.3,'ivory')]:
        g.beam((x,y,z0),(x,y,z1),r,m,112)
    for j in range(4):
        a=j*pi/2
        pts=[(x+21.35*cos(a+.195+i*(pi/2-.39)/15),y+21.35*sin(a+.195+i*(pi/2-.39)/15)) for i in range(16)]
        for p,q in zip(pts,pts[1:]):rail(g,p,q,2.42)
        cx,cy=x+19.4*cos(a),y+19.4*sin(a)
        gate(c,'海岳开襟 · 四面牌楼',cx,cy,9,'teal',a+pi*.5,2.42)
        stair(g,x+21.3*cos(a),y+21.3*sin(a),2.42,6,-.1,9,a+pi*.5)
        stair(g,x+14.9*cos(a),y+14.9*sin(a),3.58,5,2.42,5,a+pi*.5)
        px,py=x+16.5*cos(a+pi/4),y+16.5*sin(a+pi/4)
        hall(c,'海岳开襟 · 四隅亭',px,py,5.7,5.7,'teal',2,'point',z=2.43)
    g.done(c,'海岳开襟 · 双层环岛石台')
    hall(c,'海岳开襟 · 主阁',x,y,15.5,14.4,'teal',2,z=3.58)
    for s in [-1,1]:
        hall(c,'南北配殿',x,y+s*11.3,10.8,4.65,'slate',a=0 if s<0 else pi,z=3.59)
        for k in [-1,1]:
            pts=[(x+k*16.65*cos(.93+i*.108),y+s*16.65*sin(.93+i*.108)) for i in range(5)]
            corridor(c,'临湖弧廊',pts,2.42,'slate',1.72)
    boat(c,127,39,.95,True);boat(c,184,-1,-.25,False)
    hall(c,'湖心亭',198,12,6.2,6.2,'slate',1,'hex')
    c=collection('08　西洋楼 ｜ 远瀛观 · 大水法 · 海晏堂',parent)
    reserve(162,109,99,42)
    reserve(139,84,18,12);reserve(184,84,18,12)
    def section(g,title,x,y):
        from mathutils import Matrix
        me=g.data(title)
        me.transform(Matrix.Translation((-x,-y,0)))
        put(c,me,title,(162+x,109+y,G+.045))
        g.__init__()
    western.western(Geo(),section)
    for i in range(15):
        for y in [86.8,131.4]:
            if y<90 and i in (3,4,10,11):continue
            plant(c,115+6.7*i,y,'cypress',1.1+i%3*.08,i%3,i+1)
    c=collection('09　长春园 ｜ 含经堂 · 狮子林',parent)
    pad(c,'含经堂 · 方院',158,-42,55,31,G+.12)
    hall(c,'含经堂',158,-36,23,10,'slate',z=G+.13)
    hall(c,'含经堂 · 南门',158,-54,14,5.5,'slate',z=G+.13,op=True)
    for s in [-1,1]:
        hall(c,'侧殿',158+s*19.5,-43,16,7,'slate',a=-s*pi*.5,z=G+.13)
        corridor(c,'含经堂 · 抄手游廊',[(158+s*6,-54),(158+s*24,-54),(158+s*24,-29),(158+s*10,-29)],G+.15,'slate')
        for y in (-47,-43):plant(c,158+s*11.8,y,'ginkgo',.85,2,y,z=G+.16)
    hall(c,'狮子林 · 水榭',203,-63,15,7,'slate',a=.12)
    bridge(c,'虹桥',(200,-54),(187,-43),3)
    bridge(c,'长春桥',(101,73),(117,85),3.9,3)
    bridge(c,'园门桥',(156,-59),(156,-94),3.5,3)

def qichun(parent):
    c=collection('10　绮春园 ｜ 鉴碧亭 · 凤麟洲',parent)
    hall(c,'鉴碧亭',89,-101,9.2,9.2,'teal',2,'point')
    hall(c,'凤麟洲',148,-102,17,8.4,'slate',1)
    hall(c,'凤麟洲 · 东亭',160,-104,5.4,5.4,'teal',1,'point')
    hall(c,'涵秋馆',66,-117,10,5.5,'slate',a=.34)
    hall(c,'绮春园宫门',37,-135,18,7,'slate',op=True)
    gate(c,'绮春园牌坊',37,-144,11,'slate')
    pad(c,'正觉寺 · 院落',32,-108,29,30,G+.09)
    hall(c,'正觉寺 · 主殿',32,-101,18,9,'slate',z=G+.1)
    hall(c,'正觉寺 · 山门',32,-119,12,5.5,'slate',z=G+.1,op=True)
    for s in [-1,1]:
        hall(c,'厢房',32+s*11,-111,11.6,4.85,'slate',a=-s*pi*.5,z=G+.11,detail=0)
    bridge(c,'三孔桥',(96,-101),(131,-104),3.45,3,2.32)
    zig(c,'碧亭曲桥',[(69,-115),(78,-113),(80,-106),(85,-104)],2.2)
    bridge(c,'凤麟洲 · 南桥',(147,-111),(149,-133),2.95)
    bridge(c,'鉴碧亭 · 西桥',(45,-115),(60,-117),2.55)
    boat(c,111,-115,.33,False);boat(c,174,-97,.52,True)
    c=collection('11　曲院风荷 ｜ 九孔桥',parent)
    hall(c,'曲院风荷 · 荷风亭',-54,-90,7.8,7.8,'teal',1,'point')
    hall(c,'水榭',3,-123,16,8,'slate',a=.13)
    bridge(c,'九孔石桥',(-47.5,-91),(-6,-98),3.3,9,1.81)
    zig(c,'莲池曲桥',[(-57,-94),(-63,-98),(-61,-105),(-66,-111),(-48,-119)],2.1)
    boat(c,-42,-101,-.41,False)
