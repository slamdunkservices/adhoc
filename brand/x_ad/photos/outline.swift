// Black-and-white photo with neon outlines around its subjects.
//
//   swift photos/outline.swift <in.jpg> <out.jpg> [main|none] [color-hex] [x,y,w,h ...]
//
// Apple's Vision framework lifts the foreground subjects (the same thing as
// "copy subject" in Photos); each one gets a ring drawn a few pixels off its
// edge, with a soft glow, over the photo in grayscale. "main" (default) outlines
// what Vision finds in the whole frame; "none" skips that and uses only the
// regions. The photo is upscaled 2x first so the line stays crisp at ad size.
import CoreImage
import Foundation
import Vision

let args = CommandLine.arguments
guard args.count >= 3 else { fatalError("usage: outline.swift in out [main|none] [hex] [x,y,w,h ...]") }
let inURL = URL(fileURLWithPath: args[1]), outURL = URL(fileURLWithPath: args[2])
let pick = args.count > 3 ? args[3] : "main"
let hex = args.count > 4 ? args[4] : "39ff14"
let UPSCALE: CGFloat = 2, GAP = 5.0, WIDTH = 7.0, GLOW = 11.0

let ctx = CIContext()
func rgb(_ h: String) -> CIColor {
    let v = UInt32(h.replacingOccurrences(of: "#", with: ""), radix: 16)!
    return CIColor(red: CGFloat((v >> 16) & 255) / 255, green: CGFloat((v >> 8) & 255) / 255, blue: CGFloat(v & 255) / 255)
}

var photo = CIImage(contentsOf: inURL)!
photo = photo.applyingFilter("CILanczosScaleTransform", parameters: ["inputScale": UPSCALE, "inputAspectRatio": 1.0])
let ext = photo.extent.integral
let cg = ctx.createCGImage(photo, from: ext)!

// The whole frame usually yields only the main subject. Extra arguments are
// regions "x,y,w,h" (fractions of the photo, origin top-left): each is cropped
// and searched separately, so background players can be picked up too.
func subjects(in cgImage: CGImage) throws -> CIImage? {
    let handler = VNImageRequestHandler(cgImage: cgImage)
    let req = VNGenerateForegroundInstanceMaskRequest()
    try handler.perform([req])
    guard let obs = req.results?.first else { return nil }
    let buf = try obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler)
    return CIImage(cvPixelBuffer: buf)
}

let black = CIImage(color: .black).cropped(to: ext)
var mask = black
if pick != "none", let m = try subjects(in: cg) { mask = m.cropped(to: ext).composited(over: black) }
for r in args.dropFirst(5) {
    let f = r.split(separator: ",").map { CGFloat(Double($0)!) }
    let px = CGRect(x: f[0] * ext.width, y: f[1] * ext.height, width: f[2] * ext.width, height: f[3] * ext.height).integral
    guard let sub = cg.cropping(to: px), let m = try subjects(in: sub) else { print("region \(r): nothing found"); continue }
    let placed = m.transformed(by: CGAffineTransform(translationX: px.minX, y: ext.height - px.maxY))
    mask = placed.applyingFilter("CIMaximumCompositing", parameters: ["inputBackgroundImage": mask]).cropped(to: ext)
    print("region \(r): subject found")
}

let gray = photo.applyingFilter("CIColorControls", parameters: ["inputSaturation": 0.0, "inputContrast": 1.12])
let outer = mask.applyingFilter("CIMorphologyMaximum", parameters: ["inputRadius": GAP + WIDTH])
let inner = mask.applyingFilter("CIMorphologyMaximum", parameters: ["inputRadius": GAP])
let ring = black.applyingFilter("CIBlendWithRedMask", parameters: ["inputBackgroundImage": outer, "inputMaskImage": inner])
    .applyingFilter("CIGaussianBlur", parameters: ["inputRadius": 0.7]).cropped(to: ext)
let clear = CIImage(color: .clear).cropped(to: ext)
let line = CIImage(color: rgb(hex)).cropped(to: ext)
    .applyingFilter("CIBlendWithRedMask", parameters: ["inputBackgroundImage": clear, "inputMaskImage": ring])
let glow = line.applyingFilter("CIGaussianBlur", parameters: ["inputRadius": GLOW]).cropped(to: ext)
let out = line.composited(over: glow.composited(over: glow.composited(over: gray)))
try ctx.writeJPEGRepresentation(of: out, to: outURL, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!,
    options: [kCGImageDestinationLossyCompressionQuality as CIImageRepresentationOption: 0.92])
print("wrote \(outURL.path)  \(Int(ext.width)) x \(Int(ext.height))")
