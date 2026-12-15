// Détourage par le moteur Vision de macOS (le même que « Supprimer l'arrière-plan »).
// usage : cutout <source> <destination.png>
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count == 3 else { FileHandle.standardError.write("usage: cutout <in> <out.png>\n".data(using: .utf8)!); exit(2) }
let src = URL(fileURLWithPath: args[1])
let dst = URL(fileURLWithPath: args[2])

guard let image = CIImage(contentsOf: src) else { print("ERREUR: image illisible"); exit(1) }

let request = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(ciImage: image, options: [:])
do { try handler.perform([request]) } catch { print("ERREUR Vision: \(error)"); exit(1) }

guard let result = request.results?.first else { print("ERREUR: aucun sujet détecté"); exit(1) }
print("sujets détectés : \(result.allInstances.count)")

// on garde toutes les instances : le sujet peut être découpé en plusieurs morceaux
let buffer = try result.generateMaskedImage(ofInstances: result.allInstances,
                                            from: handler,
                                            croppedToInstancesExtent: false)
let out = CIImage(cvPixelBuffer: buffer)
let ctx = CIContext()
guard let cg = ctx.createCGImage(out, from: out.extent) else { print("ERREUR: rendu impossible"); exit(1) }
let rep = NSBitmapImageRep(cgImage: cg)
rep.size = NSSize(width: cg.width, height: cg.height)
guard let png = rep.representation(using: .png, properties: [:]) else { print("ERREUR: encodage PNG"); exit(1) }
try png.write(to: dst)
print("écrit : \(cg.width)x\(cg.height)")
