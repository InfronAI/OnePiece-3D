import AppKit
import Foundation
let output=URL(fileURLWithPath:CommandLine.arguments[1])
let subtitles=try JSONSerialization.jsonObject(with:Data(contentsOf:output.appendingPathComponent("titles.json"))) as! [[String:Any]]
for (i, line) in subtitles.enumerated(){
    let bmp=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1280,pixelsHigh:720,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:bmp)!
    NSColor.clear.setFill()
    NSBezierPath(rect:CGRect(x:0,y:0,width:1280,height:720)).fill()
    func paint(_ s:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat, _ tracking:CGFloat, _ color:NSColor){
        let shadow=NSShadow()
        shadow.shadowColor=NSColor.black.withAlphaComponent(0.94)
        shadow.shadowOffset=NSSize(width:0,height:-1.5)
        shadow.shadowBlurRadius=3
        let font=NSFont(name:"PingFangSC-Semibold",size:size) ?? NSFont.systemFont(ofSize:size,weight:.semibold)
        var fmt:[NSAttributedString.Key:Any]=[.font:font,.foregroundColor:color,.kern:tracking,.strokeWidth:6.4,.strokeColor:NSColor.black.withAlphaComponent(0.84),.shadow:shadow]
        let box=(s as NSString).size(withAttributes:fmt)
        let pt=NSPoint(x:round(x < 0 ? (1280-box.width)/2 : x),y:y)
        (s as NSString).draw(at:pt,withAttributes:fmt)
        fmt.removeValue(forKey:.shadow);fmt.removeValue(forKey:.strokeWidth)
        (s as NSString).draw(at:pt,withAttributes:fmt)
    }
    if let note=line["note"] as? String {
        paint(note,52,637,24,1.45,NSColor(srgbRed:1,green:0.957,blue:0.866,alpha:1))
    }
    paint(line["text"] as! String,-1,37,36,1.28,.white)
    NSGraphicsContext.restoreGraphicsState()
    try bmp.representation(using:.png,properties:[:])!.write(to:output.appendingPathComponent("\(i).png"))
}
