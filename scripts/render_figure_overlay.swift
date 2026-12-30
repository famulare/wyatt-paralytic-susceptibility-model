import Foundation
import PDFKit
import CoreGraphics
import AppKit
import ImageIO
import UniformTypeIdentifiers

// Zero-dependency native macOS PDF renderer, coordinate-grid stamper, and
// red-overlay verifier for Polio Phenotype Atlas Milestone M6.
//
// All coordinates (crop x,y,w,h, grid labels, and overlay px,py,py_lo,py_hi)
// use upright TOP-LEFT pixel coordinates: origin (0,0) at top-left, +x right,
// +y down.

struct CLIError: Error, CustomStringConvertible {
    let description: String
}

func parseArgs(_ argv: [String]) -> (cmd: String, flags: [String: String]) {
    guard argv.count >= 2 else { return ("", [:]) }
    let cmd = argv[1]
    var flags: [String: String] = [:]
    var i = 2
    while i < argv.count {
        let k = argv[i]
        if k.hasPrefix("--") {
            let key = String(k.dropFirst(2))
            if i + 1 < argv.count && !argv[i + 1].hasPrefix("--") {
                flags[key] = argv[i + 1]
                i += 2
            } else {
                flags[key] = "true"
                i += 1
            }
        } else {
            i += 1
        }
    }
    return (cmd, flags)
}

func parseColor(_ hex: String?, fallback: CGColor) -> CGColor {
    guard let raw = hex?.trimmingCharacters(in: .whitespacesAndNewlines), !raw.isEmpty else {
        return fallback
    }
    var h = raw
    if h.hasPrefix("#") { h.removeFirst() }
    guard h.count == 6, let val = UInt32(h, radix: 16) else { return fallback }
    let r = CGFloat((val >> 16) & 0xFF) / 255.0
    let g = CGFloat((val >> 8) & 0xFF) / 255.0
    let b = CGFloat(val & 0xFF) / 255.0
    return CGColor(srgbRed: r, green: g, blue: b, alpha: 1.0)
}

func writePNG(_ image: CGImage, to path: String) throws {
    let url = URL(fileURLWithPath: path)
    let dir = url.deletingLastPathComponent()
    try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
    guard let dest = CGImageDestinationCreateWithURL(
        url as CFURL,
        UTType.png.identifier as CFString,
        1,
        nil
    ) else {
        throw CLIError(description: "Failed to create PNG destination at \(path)")
    }
    CGImageDestinationAddImage(dest, image, nil)
    guard CGImageDestinationFinalize(dest) else {
        throw CLIError(description: "Failed to write PNG at \(path)")
    }
}

func drawLabel(_ text: String, topLeftX: CGFloat, topLeftY: CGFloat, height: CGFloat, fontSize: CGFloat, textColor: NSColor, bgColor: NSColor?, in ctx: CGContext) {
    let attrs: [NSAttributedString.Key: Any] = [
        .font: NSFont.monospacedSystemFont(ofSize: fontSize, weight: .bold),
        .foregroundColor: textColor
    ]
    let attrStr = NSAttributedString(string: text, attributes: attrs)
    let sz = attrStr.size()
    // Convert top-left origin rect to bottom-left CoreGraphics coordinates.
    let rect = CGRect(x: topLeftX, y: height - topLeftY - sz.height, width: sz.width + 4, height: sz.height + 1)
    if let bg = bgColor {
        ctx.saveGState()
        ctx.setFillColor(bg.cgColor)
        ctx.fill(rect)
        ctx.restoreGState()
    }
    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = nsCtx
    attrStr.draw(at: NSPoint(x: rect.minX + 2, y: rect.minY + 0.5))
    NSGraphicsContext.restoreGraphicsState()
}

func drawGrid(on ctx: CGContext, width: Int, height: Int, step: Int) {
    let w = CGFloat(width)
    let h = CGFloat(height)
    let majorEvery = (step <= 25) ? (step * 4) : (step * 2)
    let fontSize: CGFloat = (step <= 25) ? 9.0 : 11.0

    ctx.saveGState()
    // Minor & major vertical lines
    var x = 0
    while x <= width {
        let isMajor = (x % majorEvery == 0)
        ctx.setStrokeColor(CGColor(srgbRed: 0.0, green: 0.45, blue: 0.90, alpha: isMajor ? 0.55 : 0.28))
        ctx.setLineWidth(isMajor ? 1.0 : 0.6)
        let gx = CGFloat(x) + 0.5
        ctx.move(to: CGPoint(x: gx, y: 0))
        ctx.addLine(to: CGPoint(x: gx, y: h))
        ctx.strokePath()
        x += step
    }
    // Minor & major horizontal lines (top-left y converted to CG y)
    var y = 0
    while y <= height {
        let isMajor = (y % majorEvery == 0)
        ctx.setStrokeColor(CGColor(srgbRed: 0.0, green: 0.45, blue: 0.90, alpha: isMajor ? 0.55 : 0.28))
        ctx.setLineWidth(isMajor ? 1.0 : 0.6)
        let gy = h - CGFloat(y) - 0.5
        ctx.move(to: CGPoint(x: 0, y: gy))
        ctx.addLine(to: CGPoint(x: w, y: gy))
        ctx.strokePath()
        y += step
    }
    ctx.restoreGState()

    let labelFg = NSColor(srgbRed: 0.0, green: 0.22, blue: 0.68, alpha: 0.98)
    let labelBg = NSColor(srgbRed: 1.0, green: 1.0, blue: 1.0, alpha: 0.78)
    let innerFg = NSColor(srgbRed: 0.0, green: 0.30, blue: 0.78, alpha: 0.85)
    let innerBg = NSColor(srgbRed: 1.0, green: 1.0, blue: 1.0, alpha: 0.55)

    // Top edge X labels
    x = 0
    while x < width {
        let isMajor = (x % majorEvery == 0)
        if isMajor || step >= 40 {
            drawLabel("\(x)", topLeftX: CGFloat(x) + 2, topLeftY: 2, height: h, fontSize: fontSize, textColor: labelFg, bgColor: labelBg, in: ctx)
        }
        x += step
    }
    // Left edge Y labels
    y = step
    while y < height {
        let isMajor = (y % majorEvery == 0)
        if isMajor || step >= 40 {
            drawLabel("\(y)", topLeftX: 2, topLeftY: CGFloat(y) + 2, height: h, fontSize: fontSize, textColor: labelFg, bgColor: labelBg, in: ctx)
        }
        y += step
    }
    // Sparse interior coordinate markers so cropped centers stay effortless to read
    let interiorStep = majorEvery * 2
    if interiorStep > 0 {
        var iy = interiorStep
        while iy < height - 20 {
            var ix = interiorStep
            while ix < width - 45 {
                drawLabel("\(ix),\(iy)", topLeftX: CGFloat(ix) + 2, topLeftY: CGFloat(iy) + 2, height: h, fontSize: max(fontSize - 1.5, 8.0), textColor: innerFg, bgColor: innerBg, in: ctx)
                ix += interiorStep
            }
            iy += interiorStep
        }
    }
}

func runRender(flags: [String: String]) throws {
    guard let pdfPath = flags["pdf"],
          let pageStr = flags["page"], let pageNum = Int(pageStr), pageNum >= 1,
          let outPath = flags["out"] else {
        throw CLIError(description: "Usage: render --pdf <path> --page <1-based> --out <png> [--dpi 300] [--crop x,y,w,h] [--grid step_px]")
    }
    let dpi = Double(flags["dpi"] ?? "300") ?? 300.0
    guard dpi > 0 && dpi <= 1200 else {
        throw CLIError(description: "Invalid --dpi \(dpi)")
    }
    guard let doc = PDFDocument(url: URL(fileURLWithPath: pdfPath)) else {
        throw CLIError(description: "Failed to open PDF: \(pdfPath)")
    }
    guard pageNum <= doc.pageCount, let page = doc.page(at: pageNum - 1) else {
        throw CLIError(description: "Page \(pageNum) out of range (1..\(doc.pageCount))")
    }

    let scale = CGFloat(dpi / 72.0)
    let box = PDFDisplayBox.cropBox
    let bounds = page.bounds(for: box)
    let rotation = ((page.rotation % 360) + 360) % 360
    let uprightPts: CGSize = (rotation == 90 || rotation == 270)
        ? CGSize(width: bounds.height, height: bounds.width)
        : CGSize(width: bounds.width, height: bounds.height)

    let fullW = max(1, Int(ceil(uprightPts.width * scale)))
    let fullH = max(1, Int(ceil(uprightPts.height * scale)))

    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let bitmapInfo = CGImageAlphaInfo.premultipliedLast.rawValue
    guard let fullCtx = CGContext(
        data: nil,
        width: fullW,
        height: fullH,
        bitsPerComponent: 8,
        bytesPerRow: fullW * 4,
        space: colorSpace,
        bitmapInfo: bitmapInfo
    ) else {
        throw CLIError(description: "Failed to allocate full-page CGContext (\(fullW)x\(fullH))")
    }

    fullCtx.setFillColor(CGColor(srgbRed: 1, green: 1, blue: 1, alpha: 1))
    fullCtx.fill(CGRect(x: 0, y: 0, width: fullW, height: fullH))

    fullCtx.saveGState()
    fullCtx.scaleBy(x: scale, y: scale)
    // Use PDFPage.transform(for: .cropBox) so 0/90/180/270 rotations land upright in (0..uprightPts).
    let xform = page.transform(for: box)
    fullCtx.concatenate(xform)
    page.draw(with: box, to: fullCtx)
    fullCtx.restoreGState()

    guard let fullImg = fullCtx.makeImage() else {
        throw CLIError(description: "Failed to rasterize PDF page \(pageNum)")
    }

    var finalImg = fullImg
    var outW = fullW
    var outH = fullH
    var appliedCrop: [Int]? = nil

    if let cropStr = flags["crop"] {
        let parts = cropStr.split(separator: ",").compactMap { Int($0.trimmingCharacters(in: .whitespaces)) }
        guard parts.count == 4 else {
            throw CLIError(description: "Invalid --crop format; expected x,y,w,h (top-left pixels)")
        }
        let cx = max(0, min(parts[0], fullW - 1))
        let cy = max(0, min(parts[1], fullH - 1))
        let cw = max(1, min(parts[2], fullW - cx))
        let ch = max(1, min(parts[3], fullH - cy))
        // CGImage.cropping(to:) uses top-left pixel origin directly.
        guard let cropped = fullImg.cropping(to: CGRect(x: cx, y: cy, width: cw, height: ch)) else {
            throw CLIError(description: "Failed to crop image to \(cx),\(cy),\(cw),\(ch)")
        }
        finalImg = cropped
        outW = cropped.width
        outH = cropped.height
        appliedCrop = [cx, cy, cw, ch]
    }

    if let gridStr = flags["grid"], let step = Int(gridStr), step >= 5 {
        guard let gCtx = CGContext(
            data: nil,
            width: outW,
            height: outH,
            bitsPerComponent: 8,
            bytesPerRow: outW * 4,
            space: colorSpace,
            bitmapInfo: bitmapInfo
        ) else {
            throw CLIError(description: "Failed to allocate grid CGContext")
        }
        gCtx.draw(finalImg, in: CGRect(x: 0, y: 0, width: outW, height: outH))
        drawGrid(on: gCtx, width: outW, height: outH, step: step)
        guard let gridded = gCtx.makeImage() else {
            throw CLIError(description: "Failed to composite grid overlay")
        }
        finalImg = gridded
    }

    try writePNG(finalImg, to: outPath)

    var meta: [String: Any] = [
        "pdf": pdfPath,
        "page": pageNum,
        "page_count": doc.pageCount,
        "dpi": dpi,
        "rotation": rotation,
        "full_width_px": fullW,
        "full_height_px": fullH,
        "width_px": outW,
        "height_px": outH,
        "out": outPath,
        "origin": "top_left_px"
    ]
    if let c = appliedCrop { meta["crop_xywh"] = c }
    if let g = flags["grid"], let step = Int(g), step >= 5 { meta["grid_step_px"] = step }
    let jsonData = try JSONSerialization.data(withJSONObject: meta, options: [.sortedKeys])
    print(String(data: jsonData, encoding: .utf8) ?? "{}")
}

func loadPNG(_ path: String) throws -> CGImage {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        throw CLIError(description: "Failed to load PNG: \(path)")
    }
    return img
}

func runOverlay(flags: [String: String]) throws {
    guard let imagePath = flags["image"],
          let specPath = flags["spec"],
          let outPath = flags["out"] else {
        throw CLIError(description: "Usage: overlay --image <raw_png> --spec <overlay_spec.json> --out <overlay_png>")
    }
    let img = try loadPNG(imagePath)
    let specData = try Data(contentsOf: URL(fileURLWithPath: specPath))
    guard let spec = try JSONSerialization.jsonObject(with: specData) as? [String: Any] else {
        throw CLIError(description: "overlay_spec.json must be a JSON object")
    }

    let w = img.width
    let h = img.height
    let fw = CGFloat(w)
    let fh = CGFloat(h)

    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let bitmapInfo = CGImageAlphaInfo.premultipliedLast.rawValue
    guard let ctx = CGContext(
        data: nil,
        width: w,
        height: h,
        bitsPerComponent: 8,
        bytesPerRow: w * 4,
        space: colorSpace,
        bitmapInfo: bitmapInfo
    ) else {
        throw CLIError(description: "Failed to allocate overlay CGContext")
    }
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: fw, height: fh))

    func toCG(_ px: Double, _ py: Double) -> CGPoint {
        return CGPoint(x: CGFloat(px), y: fh - CGFloat(py))
    }

    // Optional blue axis calibration frame and ticks
    let blue = CGColor(srgbRed: 0.0, green: 0.40, blue: 1.0, alpha: 0.92)
    if let axes = spec["axes"] as? [String: Any] {
        ctx.saveGState()
        ctx.setStrokeColor(blue)
        ctx.setLineWidth(1.5)
        if let lines = axes["axis_lines"] as? [[Double]] {
            for seg in lines where seg.count == 4 {
                ctx.move(to: toCG(seg[0], seg[1]))
                ctx.addLine(to: toCG(seg[2], seg[3]))
                ctx.strokePath()
            }
        }
        if let xTicks = axes["x_ticks"] as? [[String: Any]] {
            for tk in xTicks {
                guard let px = (tk["px"] as? NSNumber)?.doubleValue,
                      let py = (tk["py"] as? NSNumber)?.doubleValue else { continue }
                let pt = toCG(px, py)
                ctx.move(to: CGPoint(x: pt.x, y: pt.y - 6))
                ctx.addLine(to: CGPoint(x: pt.x, y: pt.y + 6))
                ctx.move(to: CGPoint(x: pt.x - 6, y: pt.y))
                ctx.addLine(to: CGPoint(x: pt.x + 6, y: pt.y))
                ctx.strokePath()
                if let lbl = tk["label"] as? String {
                    drawLabel(lbl, topLeftX: CGFloat(px) + 4, topLeftY: CGFloat(py) + 5, height: fh, fontSize: 9.0, textColor: NSColor(srgbRed: 0.0, green: 0.30, blue: 0.90, alpha: 1.0), bgColor: NSColor(srgbRed: 1, green: 1, blue: 1, alpha: 0.72), in: ctx)
                }
            }
        }
        if let yTicks = axes["y_ticks"] as? [[String: Any]] {
            for tk in yTicks {
                guard let px = (tk["px"] as? NSNumber)?.doubleValue,
                      let py = (tk["py"] as? NSNumber)?.doubleValue else { continue }
                let pt = toCG(px, py)
                ctx.move(to: CGPoint(x: pt.x - 6, y: pt.y))
                ctx.addLine(to: CGPoint(x: pt.x + 6, y: pt.y))
                ctx.move(to: CGPoint(x: pt.x, y: pt.y - 6))
                ctx.addLine(to: CGPoint(x: pt.x, y: pt.y + 6))
                ctx.strokePath()
                if let lbl = tk["label"] as? String {
                    drawLabel(lbl, topLeftX: max(1, CGFloat(px) - 34), topLeftY: CGFloat(py) - 6, height: fh, fontSize: 9.0, textColor: NSColor(srgbRed: 0.0, green: 0.30, blue: 0.90, alpha: 1.0), bgColor: NSColor(srgbRed: 1, green: 1, blue: 1, alpha: 0.72), in: ctx)
                }
            }
        }
        ctx.restoreGState()
    }

    // Plot back-projected empirical points in bright red (or custom series hex)
    let defaultRed = CGColor(srgbRed: 0.90, green: 0.10, blue: 0.10, alpha: 0.95)
    var drawnCount = 0
    if let pts = spec["points"] as? [[String: Any]] {
        for p in pts {
            guard let px = (p["px"] as? NSNumber)?.doubleValue,
                  let py = (p["py"] as? NSNumber)?.doubleValue else { continue }
            let col = parseColor(p["color"] as? String, fallback: defaultRed)
            let radius = CGFloat((p["radius"] as? NSNumber)?.doubleValue ?? 6.0)
            let pt = toCG(px, py)

            ctx.saveGState()
            ctx.setStrokeColor(col)

            // Optional vertical error whisker
            if let pyLo = (p["py_lo"] as? NSNumber)?.doubleValue,
               let pyHi = (p["py_hi"] as? NSNumber)?.doubleValue {
                let pLo = toCG(px, pyLo)
                let pHi = toCG(px, pyHi)
                ctx.setLineWidth(1.4)
                ctx.move(to: pLo)
                ctx.addLine(to: pHi)
                ctx.move(to: CGPoint(x: pLo.x - 4, y: pLo.y))
                ctx.addLine(to: CGPoint(x: pLo.x + 4, y: pLo.y))
                ctx.move(to: CGPoint(x: pHi.x - 4, y: pHi.y))
                ctx.addLine(to: CGPoint(x: pHi.x + 4, y: pHi.y))
                ctx.strokePath()
            }

            // Hollow circle so underlying printed symbol stays visible
            ctx.setLineWidth(1.8)
            ctx.strokeEllipse(in: CGRect(x: pt.x - radius, y: pt.y - radius, width: radius * 2, height: radius * 2))

            // Fine center crosshair
            ctx.setLineWidth(1.0)
            let ch = max(radius + 3.0, 9.0)
            ctx.move(to: CGPoint(x: pt.x - ch, y: pt.y))
            ctx.addLine(to: CGPoint(x: pt.x + ch, y: pt.y))
            ctx.move(to: CGPoint(x: pt.x, y: pt.y - ch))
            ctx.addLine(to: CGPoint(x: pt.x, y: pt.y + ch))
            ctx.strokePath()
            ctx.restoreGState()

            if let lbl = p["label"] as? String, !lbl.isEmpty {
                let nsCol = NSColor(cgColor: col) ?? NSColor.red
                drawLabel(lbl, topLeftX: CGFloat(px) + radius + 2, topLeftY: CGFloat(py) - radius - 4, height: fh, fontSize: 8.5, textColor: nsCol, bgColor: NSColor(srgbRed: 1, green: 1, blue: 1, alpha: 0.72), in: ctx)
            }
            drawnCount += 1
        }
    }

    guard let outImg = ctx.makeImage() else {
        throw CLIError(description: "Failed to finalize overlay image")
    }
    try writePNG(outImg, to: outPath)

    let meta: [String: Any] = [
        "image": imagePath,
        "spec": specPath,
        "out": outPath,
        "width_px": w,
        "height_px": h,
        "points_drawn": drawnCount
    ]
    let jsonData = try JSONSerialization.data(withJSONObject: meta, options: [.sortedKeys])
    print(String(data: jsonData, encoding: .utf8) ?? "{}")
}

do {
    let parsed = parseArgs(CommandLine.arguments)
    switch parsed.cmd {
    case "render":
        try runRender(flags: parsed.flags)
    case "overlay":
        try runOverlay(flags: parsed.flags)
    default:
        fputs("Usage:\n  render_figure_overlay render --pdf <path> --page <1-based> --out <png> [--dpi 300] [--crop x,y,w,h] [--grid step_px]\n  render_figure_overlay overlay --image <raw_png> --spec <overlay_spec.json> --out <overlay_png>\n", stderr)
        exit(2)
    }
} catch {
    fputs("ERROR: \(error)\n", stderr)
    exit(1)
}
