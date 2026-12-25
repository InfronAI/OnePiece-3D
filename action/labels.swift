// Type for the two strips on the comparison print. No video frame is read or altered here.
import AppKit
import Foundation
guard CommandLine.arguments.count==7 else {fatalError("Usage: labels dest A|B shot note range speed")}
let output=URL(fileURLWithPath:CommandLine.arguments[1])
let take=CommandLine.arguments[2],pass=take=="B"
let shot=CommandLine.arguments[3],note=CommandLine.arguments[4]
let interval=CommandLine.arguments[5],speed=CommandLine.arguments[6]
let w=1268, h=74
let frame=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:w,pixelsHigh:h,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
let ctx=NSGraphicsContext(bitmapImageRep:frame)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current=ctx
func color(_ hex:Int) -> NSColor {
    NSColor(srgbRed:CGFloat((hex>>16)&255)/255, green:CGFloat((hex>>8)&255)/255,blue:CGFloat(hex&255)/255,alpha:1)
}
func rect(_ x:CGFloat,_ y:CGFloat,_ width:CGFloat,_ height:CGFloat,_ ink:Int) {
    color(ink).setFill()
    NSBezierPath(rect:NSRect(x:x,y:y,width:width,height:height)).fill()
}
@discardableResult func setType(_ text:String,_ x:CGFloat,_ size:CGFloat,_ tone:Int,
                 bold:Bool=false,mono:Bool=false,right:Bool=false,kern:CGFloat=0.4) -> CGFloat {
    let weight=bold ? NSFont.Weight.semibold : NSFont.Weight.regular
    let font=mono ? NSFont.monospacedSystemFont(ofSize:size,weight:weight) : NSFont.systemFont(ofSize:size,weight:weight)
    let str=NSAttributedString(string:text,attributes:[.font:font,.kern:kern,.foregroundColor:color(tone)])
    let bounds=str.size()
    let left=right ? x-bounds.width : x
    str.draw(at:NSPoint(x:left,y:(CGFloat(h)-bounds.height)*0.5+0.5))
    return left+bounds.width
}
let accent=pass ? 0x8BEEEC : 0xBAC4CF
let paper=pass ? 0x112732 : 0x151C24
rect(0,0,1268,74,paper)
rect(0,0,8,74,accent)
let left=setType(pass ? "03" : "02",32,28,accent,bold:true,mono:true,kern:1)
let lead=setType(pass ? "动作修订" : "原剪辑",left+18,25,0xF7FAF8,bold:true,kern:1.1)
rect(246,20,1,34,pass ? 0x49737D : 0x495460)
let end=setType(pass ? note : shot,273,25,pass ? 0xDCFEFF : 0xE3E5E6,bold:pass,kern:1.7)
assert(lead<243 && end<908)
setType(pass ? interval : speed,1234,22,accent,bold:true,mono:true,right:true,kern:1.0)
ctx.flushGraphics()
NSGraphicsContext.restoreGraphicsState()
try frame.representation(using:.png, properties:[:])!.write(to:output)
