// swift sheet.swift video.mp4 out.jpg start seconds [columns=5] [rows=3]
// One contact sheet: evenly spaced frames with their time, so an effect can be judged in one image.
import AVFoundation
import AppKit
let a = CommandLine.arguments
guard a.count >= 5, let start = Double(a[3]), let span = Double(a[4]) else { print("usage: sheet.swift video.mp4 out.jpg start seconds [columns] [rows]"); exit(1) }
let cols = a.count > 5 ? Int(a[5])! : 5, rows = a.count > 6 ? Int(a[6])! : 3, n = cols * rows
let gen = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: a[1])))
gen.requestedTimeToleranceBefore = .zero; gen.requestedTimeToleranceAfter = .zero
let w = 1800 / cols
var cells: [(Double, CGImage)] = []
for i in 0..<n {
    let t = start + span * Double(i) / Double(max(1, n - 1))
    if let im = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) { cells.append((t - start, im)) }
}
guard let f = cells.first?.1 else { print("no frames in that range"); exit(1) }
let h = w * f.height / f.width
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w * cols, pixelsHigh: h * rows, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
for (i, c) in cells.enumerated() {
    let r = NSRect(x: i % cols * w, y: (rows - 1 - i / cols) * h, width: w - 2, height: h - 2)
    NSGraphicsContext.current!.cgContext.draw(c.1, in: r)
    (String(format: "%.2f", c.0) as NSString).draw(at: NSPoint(x: r.minX + 6, y: r.minY + 4), withAttributes: [.font: NSFont.boldSystemFont(ofSize: 18), .foregroundColor: NSColor.white, .strokeColor: NSColor.black, .strokeWidth: -4])
}
try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.82])!.write(to: URL(fileURLWithPath: a[2]))
print(a[2], "\(cells.count) frames")
