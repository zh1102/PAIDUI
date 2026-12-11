import Foundation
import ImageIO
import Vision

guard CommandLine.arguments.count == 2,
      let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: CommandLine.arguments[1]) as CFURL, nil),
      let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
    fputs("无法读取图片\n", stderr)
    exit(2)
}

let request = VNDetectBarcodesRequest()
request.symbologies = [.qr]
do {
    try VNImageRequestHandler(cgImage: image).perform([request])
    let values = (request.results ?? []).compactMap { $0.payloadStringValue }
    if values.isEmpty {
        fputs("图片中未识别到二维码\n", stderr)
        exit(3)
    }
    print(values.joined(separator: "\n"))
} catch {
    fputs("二维码识别失败：\(error)\n", stderr)
    exit(4)
}
