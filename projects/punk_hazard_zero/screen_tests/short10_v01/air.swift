// A 24 Hz atmospheric pass over the timed animation. Screen coordinates are in pixels.
import Foundation
import CoreGraphics

let w=1280, h=720, bytes=w*h*4
let memory=UnsafeMutableRawPointer.allocate(byteCount:bytes,alignment:64)
let ctx=CGContext(data:memory,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.translateBy(x:0,y:720);ctx.scaleBy(x:1,y:-1)
let out=FileHandle.standardOutput
typealias C=(Double,Double,Double)
let gold:C=(1,0.79,0.42), glint:C=(1,0.98,0.86), spray:C=(0.82,0.94,1),orange:C=(1,0.41,0.10)
func hash(_ i:Int,_ seed:Int)->Double {
    let x=sin(Double(i*2117+seed*4929)+0.672)*43758.5453123
    return x-floor(x)
}
func paint(_ c:C,_ a:Double) {ctx.setFillColor(red:c.0,green:c.1,blue:c.2,alpha:a)}
func dot(_ x:Double,_ y:Double,_ size:Double,_ c:C,_ a:Double) {
    paint(c,a);ctx.fillEllipse(in:CGRect(x:x-size,y:y-size,width:2*size,height:2*size))
}
func line(_ x:Double,_ y:Double,_ dx:Double,_ dy:Double,_ weight:Double,_ c:C,_ a:Double){
    let l=max(0.1,hypot(dx,dy)), sx=dy*weight/l, sy = -dx*weight/l
    paint(c,a);ctx.beginPath()
    ctx.move(to:CGPoint(x:x,y:y))
    ctx.addLine(to:CGPoint(x:x+0.25*dx+sx,y:y+0.25*dy+sy))
    ctx.addLine(to:CGPoint(x:x+dx,y:y+dy))
    ctx.addLine(to:CGPoint(x:x+0.25*dx-sx,y:y+0.25*dy-sy))
    ctx.closePath();ctx.fillPath()
}
func light(_ x:Double,_ y:Double,_ radius:Double,_ c:C,_ intensity:Double) {
    let colors=[CGColor(red:c.0,green:c.1,blue:c.2,alpha:intensity),CGColor(red:c.0,green:c.1,blue:c.2,alpha:intensity*0.27),CGColor(red:c.0,green:c.1,blue:c.2,alpha:0)]
    let grad=CGGradient(colorsSpace:CGColorSpaceCreateDeviceRGB(),colors:colors as CFArray,locations:[0,0.37,1])!
    let p=CGPoint(x:x,y:y)
    ctx.drawRadialGradient(grad,startCenter:p,startRadius:0,endCenter:p,endRadius:radius,options:[])
}
func star(_ t:Double,_ x:Double,_ y:Double,_ scale:Double,_ c:C) {
    if abs(t)>4{return}
    let k=max(0,sin(Double.pi*(t+4)/8))
    light(x,y,39*scale,c,k*0.57)
    for angle in [0.0, Double.pi/2,Double.pi,Double.pi*1.5] {
        let a=angle+0.17
        line(x,y,cos(a)*23*k*scale,sin(a)*12*k*scale,1.15*scale,glint,k*0.85)
    }
    dot(x,y,2.25*k*scale,glint,k)
}
func flurry(_ f:Double,_ n:Int,_ x0:Double,_ y0:Double,_ spread:Double,_ speed:Double,_ vx0:Double,_ style:Int) {
    if f < 0 || f > 29 {return}
    for i in 0..<n {
        let k=i+Int(x0)
        let t=(f-(style==2 ? 5:2)*hash(k,0))/24
        let ttl=0.16+0.44*hash(k,1)
        if t<0 || t>=ttl{continue}
        let a=(1.6*hash(k,2)-0.8)*Double.pi
        let v=speed*(0.24+0.79*hash(k,3))
        let g=style==2 ? 660.0:1490.0
        let vx=v*sin(a)+vx0, vy = -v*abs(cos(a))
        let drag=style==2 ? 1.8:0.7
        let dist=(1-exp(-drag*t))/drag
        let x=x0+(hash(k,4)-0.5)*spread+dist*vx
        let y=y0+(hash(k,5)-0.5)*spread*0.22+dist*vy+0.5*g*t*t
        let r=0.4+1.75*pow(hash(k,6),2.85)
        let alpha=min(1.0,3*(1-t/ttl))*(0.29+0.66*hash(k,7))
        let shutter=(style==2 ? 0.026:0.013)
        let dx = -vx*exp(-drag*t)*shutter, dy = -(vy*exp(-drag*t)+g*t)*shutter
        let c=style==2 ? orange:(style==3 ? glint:spray)
        if style==2 && r>0.9 {light(x,y,r*6,orange,alpha*0.54)}
        if style==1 {
            line(x,y,dx*1.2,dy*1.2,r*1.32,c,alpha)
        } else if style==3 {
            line(x,y,cos(t*18+Double(i))*r*4,sin(t*24+Double(i))*r*2,r,c,0.79*alpha)
        } else {
            line(x,y,dx,dy,r*0.69,c,alpha)
            dot(x,y,r*(style==2 ? 0.78:0.99),glint,alpha)
        }
    }
}
func frame(_ F:Int) {
    let t=Double(F)
    switch F{
    case 0..<34:
        star(t-12,430,288,0.92,gold)
        flurry(t-20,43,902,381,482,279,68,0)
        star(t-23,782,477,0.83,gold)
    case 34..<72:
        for i in 0..<7 {
            star(t-Double(i*6+35),600-45*Double(i),391+38*Double(i),hash(i,33)*0.7+0.36,gold)
        }
        flurry(t-53,55,521,719,816,542,-210,0)
    case 72..<120:
        flurry(t-79,61,867,391,181,493,-170,0)
        flurry(t-87,69,297,569,120,865,0,0)
        flurry(t-103,35,361,508,104,267,63,3)
        flurry(t-102,35,352,508,181,326,59,0)
    case 120..<156:
        flurry(t-133,44,654,425,96,419,0,0)
        for i in 0..<35 {
            let dt=(min(t,149)-124-12*hash(i,6))/24
            let x=610+606*(hash(i,1)-0.5)+48*sin(hash(i,4)*6+dt*7)
            let y=740-259*hash(i,2)-dt*(63+121*hash(i,3))
            if dt>0 && y>451 {dot(x,y,(1+4*hash(i,7)),spray,0.3);dot(x-1,y-1,1.35,glint,0.67)}
        }
        star(t-152,726,613,1.34,spray)
    case 156..<180:
        flurry(t-157,103,166,707,320,612,236,1)
        flurry(t-161,134,584,558,530,762,389,0)
        flurry(t-165,90,763,422,207,789,188,1)
        flurry(t-169,104,970,490,405,516,227,0)
        star(t-174,826,273,1.78,spray)
    case 180..<204:
        flurry(t-192,45,816,466,201,274,112,0)
    case 204..<233:
        let heat=max(0,1-abs(t-218)/11)
        light(884,353,174,orange,0.36*heat)
        if F==218 {ctx.setFillColor(red:1,green:0.86,blue:0.62,alpha:0.19);ctx.fill(CGRect(x:0,y:0,width:w,height:h))}
        flurry(t-211,48,881,350,57,359,110,2)
        flurry(t-216,115,887,355,108,1020,224,2)
        flurry(t-218,39,907,356,128,603,-278,2)
    case 233..<264:
        flurry(t-239,76,335,272,141,523,69,3)
        flurry(t-240,25,362,282,81,649,-53,0)
    default:break
    }
}
for i in 0..<302 {
    autoreleasepool{
        memset(memory,0,bytes);frame(i)
        out.write(Data(bytesNoCopy:memory,count:bytes,deallocator:.none))
    }
}
