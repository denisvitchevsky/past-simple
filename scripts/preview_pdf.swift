// Local macOS helper. Render a specific, already acquired register page for offline viewing.
import Foundation
import CoreGraphics
import ImageIO

let args = CommandLine.arguments
guard args.count == 4, let number = Int(args[2]), number > 0,
      let book = CGPDFDocument(URL(fileURLWithPath: args[1]) as CFURL),
      !book.isEncrypted, book.allowsCopying, let page = book.page(at: number) else {
    fatalError("Expected a permitted local PDF, existing page number and new JPEG path")
}
let box = page.getBoxRect(.cropBox)
let scale = min(3, 3000 / max(box.width, box.height))
let rotated = page.rotationAngle % 180 != 0
let width = Int((rotated ? box.height : box.width) * scale)
let height = Int((rotated ? box.width : box.height) * scale)
guard width > 0, height > 0, let ctx = CGContext(data: nil, width: width, height: height,
    bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
    bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { fatalError("Invalid page dimensions") }
let rect = CGRect(x: 0, y: 0, width: width, height: height)
ctx.setFillColor(gray: 1, alpha: 1)
ctx.fill(rect)
ctx.concatenate(page.getDrawingTransform(.cropBox, rect: rect, rotate: 0, preserveAspectRatio: true))
ctx.drawPDFPage(page)
let data = NSMutableData()
guard let image = ctx.makeImage(), let dest = CGImageDestinationCreateWithData(data, "public.jpeg" as CFString, 1, nil) else { fatalError("Cannot encode page") }
CGImageDestinationAddImage(dest, image, [kCGImageDestinationLossyCompressionQuality: 0.90] as CFDictionary)
guard CGImageDestinationFinalize(dest) else { fatalError("Cannot save page") }
try (data as Data).write(to: URL(fileURLWithPath: args[3]), options: .withoutOverwriting)
