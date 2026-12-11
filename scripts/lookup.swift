// Look up words in an installed dictionary, the same way Look Up does.
// Usage: swift scripts/lookup.swift UkrainianWiktionary котиками натхненням
//        swift scripts/lookup.swift UkrainianThesaurus йти
// Uses the private DCSDictionaryCreate, so it works even if the dictionary
// is not enabled in Dictionary.app Settings.
import Foundation
import CoreServices

typealias CreateFn = @convention(c) (CFURL) -> Unmanaged<AnyObject>?
let args = Array(CommandLine.arguments.dropFirst())
guard args.count >= 2 else {
    print("usage: swift scripts/lookup.swift <UkrainianWiktionary|UkrainianThesaurus> <word>...")
    exit(1)
}
let create = unsafeBitCast(dlsym(dlopen(nil, RTLD_NOW), "DCSDictionaryCreate")!, to: CreateFn.self)
let path = NSHomeDirectory() + "/Library/Dictionaries/\(args[0]).dictionary"
guard let dict = create(URL(fileURLWithPath: path) as CFURL)?.takeRetainedValue() else {
    print("cannot open \(path)")
    exit(1)
}
for w in args.dropFirst() {
    let range = CFRange(location: 0, length: (w as NSString).length)
    let res = DCSCopyTextDefinition(unsafeBitCast(dict, to: DCSDictionary.self), w as CFString, range)?
        .takeRetainedValue() as String?
    print("[\(w)] →", String((res ?? "NOT FOUND").prefix(200)))
}
