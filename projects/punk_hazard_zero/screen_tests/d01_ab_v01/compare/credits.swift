import AppKit
let dst=URL(fileURLWithPath:CommandLine.arguments[1])
let a=CommandLine.arguments[2],b=CommandLine.arguments[3]
let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1920,pixelsHigh:80,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:bmp)!
func rgb(_ r:Double,_ g:Double,_ b:Double)->NSColor{NSColor(srgbRed:r/255,green:g/255,blue:b/255,alpha:1)}
let mint=rgb(118,220,210),gold=rgb(255,190,117),white=rgb(237,240,243)
func paint(_ s:String,_ x:CGFloat,_ color:NSColor,_ size:CGFloat) {
 let opts:[NSAttributedString.Key:Any]=[.font:NSFont.systemFont(ofSize:size,weight:.semibold),.foregroundColor:color]
 let h=(s as NSString).size(withAttributes:opts).height
 (s as NSString).draw(at:NSPoint(x:x,y:(80-h)/2+1),withAttributes:opts)
}
rgb(12,19,27).setFill(); NSBezierPath(rect:NSRect(x:0,y:0,width:1920,height:80)).fill()
paint("A",28,mint,34);paint(a,84,white,26);paint("B",988,gold,34);paint(b,1044,white,26)
NSGraphicsContext.restoreGraphicsState()
try bmp.representation(using:.png,properties:[:])!.write(to:dst)
