import math

def route(x,y,angle):

    return x*math.cos(angle) - y*math.sin(angle), x*math.sin(angle) + y*math.cos(angle)

def fire_ball(particle, t):
    # 提取参数，angle是角度，u是一个0到1之间的值，表示粒子的位置
    angle=particle.angle+math.sin(t*0.9+particle.phase)*0.35*(1.0-particle.u)
    u=particle.u
    #粒子再距离中心位置多远的地方移动
    radius=145*u
    #呼吸效果
    pulse=math.sin(t*4.0+particle.phase)*(7+18*u)
    #火焰效果
    flame=max(0,math.sin(t*3.0+particle.phase))*particle.flame_power
    #粒子的实际位置
    radius_single=radius+pulse+flame
    x=math.cos(angle)*radius_single
    y=math.sin(angle)*radius_single
    #一点混沌扰动   
    swirl=math.sin(t*2.4+particle.phase)*particle.chaos
    x+=math.cos(angle*2.0+t*0.7+particle.phase)*swirl
    y+=math.sin(angle*3.0-t*0.4+particle.phase)*swirl
    #再来一点深度
    z=math.cos(particle.z_angle*4.0+particle.phase)*0.8+math.sin(angle+t)*0.2

    return x,y,z
def feijian(particle, t, sword_angle):
    # 提取参数，angle是角度，u是一个0到1之间的值，表示粒子的位置
    angle=particle.angle*particle.spin+math.sin(t*0.8+particle.phase)*0.35*(1.0-particle.u)
    u=particle.u
    #剑身和剑格
    long_radium=230
    short_radium=34
    #粒子的位置
    x=math.cos(angle)*long_radium*u
    y=math.sin(angle)*short_radium*u
    y+=math.sin(angle*5.0+t*1.4+particle.phase)*18*particle.warp*(1.0-u)
    #判断右边的粒子
    tip=max(0,math.cos(angle))
    #剑尖方向更细长
    x*=1+tip*0.45
    y*=1-tip*0.18
    #剑格
    if particle.kind<0.12:
        x=-115+math.cos(angle)*42*u
        y=math.sin(angle)*95*u
    #飞剑的倾斜角度
    x,y=route(x,y,sword_angle)
    #飞剑闪烁
    shining=math.sin(t*4.0+particle.phase)*particle.chaos*0.45
    x+=math.cos(angle+particle.phase)*shining
    y+=math.cos(angle*2+particle.phase)*shining
    x+=math.sin(t*1.7+particle.phase+u*5.0)*14*(1.0-u)
    y+=math.cos(t*2.3+particle.phase+u*3.0)*10*(1.0-u)
    #z的坐标
    z=math.sin(particle.z_angle+particle.phase)*0.65+math.cos(angle+sword_angle)*0.35
    return x,y,z
#爱心的绘制
def heart(particle,t):
    angle=particle.angle*particle.spin+math.sin(t*0.7+particle.phase)*0.42*(1.0-particle.u)
    u=particle.u
    #爱心的轮廓
    hx = 16 * math.sin(angle) ** 3
    hy = -(13 * math.cos(angle) - 5 * math.cos(2 * angle) - 2 * math.cos(3 * angle) - math.cos(4 * angle))
    #实际的坐标,填充内部
    x=hx*u*11
    y=hy*u*11
    twist=math.sin(t*0.9+particle.phase+u*6.0)*particle.warp*(1.0-u)
    x,y=route(x,y,twist*0.55)
    #爱情摆动
    shift=math.sin(t*2.3+particle.phase)*particle.chaos*(0.45+particle.layer*0.7)
    x+=math.cos(angle*(2.0+particle.layer*3.5)+t*(0.4+particle.layer)+particle.phase)*shift
    y+=math.sin(angle*(1.5+particle.layer*4.0)-t*(0.3+particle.layer*0.8)+particle.phase)*shift
    #计算深度
    z = math.sin(particle.z_angle + particle.phase) * 0.75 + math.cos(angle) * 0.25
    return x,y,z
