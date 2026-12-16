// Read the layout emitted by drawing.py. Core Text outlines every label so
// readers see the same math, Chinese text and captions without installing fonts.
#import <Cocoa/Cocoa.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#include <string>
#include <vector>

using std::string;
using std::vector;
static CGContextRef canvas;
static string svg;

static string fmt(double value) {
    char buf[64];
    snprintf(buf, sizeof(buf), "%.2f", value);
    string s(buf);
    while (s.back() == '0') s.pop_back();
    if (s.back() == '.') s.pop_back();
    return s;
}

static double num(id value) { return [value doubleValue]; }
static string point(CGPoint p) { return fmt(p.x) + " " + fmt(p.y); }
static string xml(NSString *s) {
    s = [s stringByReplacingOccurrencesOfString:@"&" withString:@"&amp;"];
    s = [s stringByReplacingOccurrencesOfString:@"<" withString:@"&lt;"];
    s = [s stringByReplacingOccurrencesOfString:@"\"" withString:@"&quot;"];
    return s.UTF8String;
}

static void appendSegment(void *output, const CGPathElement *e) {
    auto &s = *static_cast<string *>(output);
    auto p = e->points;
    switch (e->type) {
        case kCGPathElementMoveToPoint: s += "M" + point(p[0]); break;
        case kCGPathElementAddLineToPoint: s += "L" + point(p[0]); break;
        case kCGPathElementAddQuadCurveToPoint:
            s += "Q" + point(p[0]) + " " + point(p[1]); break;
        case kCGPathElementAddCurveToPoint:
            s += "C" + point(p[0]) + " " + point(p[1]) + " " + point(p[2]); break;
        case kCGPathElementCloseSubpath: s += "Z"; break;
    }
}

static CGColorRef color(const string &s) {
    int rgb = std::stoi(s.substr(1), nullptr, 16);
    return CGColorCreateSRGB(((rgb >> 16) & 255) / 255., ((rgb >> 8) & 255) / 255.,
                             (rgb & 255) / 255., 1.);
}

// Takes ownership of the path. Optional PNG output uses the exact same paths.
static void draw(CGPathRef p, string fill, string stroke = "none", double width = 0) {
    svg += "<path fill=\"" + fill + "\"";
    if (canvas && fill != "none") {
        auto c = color(fill);
        CGContextSetFillColorWithColor(canvas, c);
        CGColorRelease(c);
        CGContextAddPath(canvas, p);
        CGContextFillPath(canvas);
    }
    if (stroke != "none") {
        svg += " stroke=\"" + stroke + "\" stroke-width=\"" + fmt(width) + "\"";
        if (canvas) {
            auto c = color(stroke);
            CGContextSetStrokeColorWithColor(canvas, c);
            CGColorRelease(c);
            CGContextSetLineWidth(canvas, width);
            CGContextAddPath(canvas, p);
            CGContextStrokePath(canvas);
        }
    }
    svg += " d=\"";
    CGPathApply(p, &svg, appendSegment);
    svg += "\"/>\n";
    CGPathRelease(p);
}

static void text(NSArray *a) {
    double x = num(a[1]), y = num(a[2]), anchor = num(a[3]), pen = 0;
    vector<std::pair<CGPathRef, string>> parts;
    string label;
    for (NSArray *span in a[4]) {
        label += xml(span[0]);
        auto font = CTFontCreateWithName((__bridge CFStringRef)span[1], num(span[2]), nullptr);
        auto attrs = @{NSFontAttributeName:(__bridge id)font, NSKernAttributeName:span[5]};
        auto str = [[NSAttributedString alloc] initWithString:span[0] attributes:attrs];
        auto line = CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)str);
        for (id item in (__bridge NSArray *)CTLineGetGlyphRuns(line)) {
            auto run = (__bridge CTRunRef)item;
            auto face = (CTFontRef)CFDictionaryGetValue(CTRunGetAttributes(run), kCTFontAttributeName);
            NSString *actual = CFBridgingRelease(CTFontCopyPostScriptName(face));
            if (![actual isEqualToString:span[1]]) {
                NSLog(@"Font substitution for %@: expected %@, got %@", span[0], span[1], actual);
                exit(1);
            }
            auto count = CTRunGetGlyphCount(run);
            vector<CGGlyph> glyphs(count);
            vector<CGPoint> positions(count);
            CTRunGetGlyphs(run, CFRangeMake(0, 0), glyphs.data());
            CTRunGetPositions(run, CFRangeMake(0, 0), positions.data());
            auto part = CGPathCreateMutable();
            for (int j = 0; j < count; ++j) {
                auto p = CTFontCreatePathForGlyph(face, glyphs[j], nullptr);
                if (!p) continue; // Spaces have advance but no outlines.
                auto t = CGAffineTransformMake(1, 0, 0, -1, pen + positions[j].x,
                                               y + num(span[4]) - positions[j].y);
                CGPathAddPath(part, &t, p);
                CGPathRelease(p);
            }
            parts.emplace_back(part, xml(span[3]));
        }
        pen += CTLineGetTypographicBounds(line, nullptr, nullptr, nullptr) + num(span[6]);
        CFRelease(line);
        CFRelease(font);
    }
    svg += "<g aria-label=\"" + label + "\">";
    auto shift = CGAffineTransformMakeTranslation(x - pen * anchor, 0);
    for (auto &part : parts) {
        draw(CGPathCreateCopyByTransformingPath(part.first, &shift), part.second);
        CGPathRelease(part.first);
    }
    svg += "</g>\n";
}

static void command(NSArray *a) {
    string kind = xml(a[0]);
    if (kind == "g") {
        svg += "<g id=\"" + xml(a[1]) + "\"";
        if (canvas) CGContextSaveGState(canvas);
        if (a[2] != [NSNull null]) {
            double x = num(a[2][0]), y = num(a[2][1]);
            svg += " transform=\"translate(" + fmt(x) + " " + fmt(y) + ")\"";
            if (canvas) CGContextTranslateCTM(canvas, x, y);
        }
        svg += ">\n";
    } else if (kind == "end") {
        if (canvas) CGContextRestoreGState(canvas);
        svg += "</g>\n";
    } else if (kind == "p") {
        auto p = CGPathCreateMutable();
        for (NSArray *b in a[1]) {
            string op = xml(b[0]);
            if (op == "M") CGPathMoveToPoint(p, nullptr, num(b[1]), num(b[2]));
            else if (op == "L") CGPathAddLineToPoint(p, nullptr, num(b[1]), num(b[2]));
            else if (op == "Q") CGPathAddQuadCurveToPoint(p, nullptr, num(b[1]), num(b[2]), num(b[3]), num(b[4]));
            else if (op == "Z") CGPathCloseSubpath(p);
            else exit(1);
        }
        draw(p, xml(a[2]), xml(a[3]), num(a[4]));
    } else if (kind == "o" || kind == "r") {
        auto r = CGRectMake(num(a[1]), num(a[2]), num(a[3]), num(a[4]));
        auto p = kind == "r" ? CGPathCreateWithRoundedRect(r, num(a[5]), num(a[5]), nullptr)
                             : CGPathCreateWithEllipseInRect(r, nullptr);
        draw(p, xml(a[6]), xml(a[7]), num(a[8]));
    } else if (kind == "t") {
        text(a);
    } else {
        exit(1);
    }
}

int main(int argc, char **argv) {
    @autoreleasepool {
        if (argc < 3 || argc > 4) return 1;
        for (NSString *file in @[@"KaTeX_Main-Bold.ttf", @"KaTeX_Main-Regular.ttf"]) {
            auto url = [NSURL fileURLWithPath:[@(argv[1]) stringByAppendingPathComponent:file]];
            CTFontManagerRegisterFontsForURL((__bridge CFURLRef)url, kCTFontManagerScopeProcess, nullptr);
        }
        NSData *json = [NSFileHandle.fileHandleWithStandardInput readDataToEndOfFile];
        NSDictionary *doc = [NSJSONSerialization JSONObjectWithData:json options:0 error:nullptr];
        if (!doc) return 1;
        double w = num(doc[@"width"]), h = num(doc[@"height"]);
        if (argc == 4) {
            auto space = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
            canvas = CGBitmapContextCreate(nullptr, w*2, h*2, 8, 0, space, kCGImageAlphaPremultipliedLast);
            CGColorSpaceRelease(space);
            if (!canvas) return 1;
            CGContextTranslateCTM(canvas, 0, h*2);
            CGContextScaleCTM(canvas, 2, -2);
            CGContextSetLineCap(canvas, kCGLineCapRound);
            CGContextSetLineJoin(canvas, kCGLineJoinRound);
        }
        svg = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 " + fmt(w) + " " + fmt(h) +
              "\" width=\"" + fmt(w) + "\" height=\"" + fmt(h) + "\" stroke-linecap=\"round\""
              " stroke-linejoin=\"round\" role=\"img\" aria-labelledby=\"title desc\">\n"
              "<title id=\"title\">" + xml(doc[@"title"]) + "</title><desc id=\"desc\">" +
              xml(doc[@"description"]) + "</desc>\n";
        for (NSArray *a in doc[@"commands"]) command(a);
        svg += "</svg>\n";
        if (![@(svg.c_str()) writeToFile:@(argv[2]) atomically:YES encoding:NSUTF8StringEncoding error:nullptr]) return 1;
        if (canvas) {
            auto url = [NSURL fileURLWithPath:@(argv[3])];
            auto dest = CGImageDestinationCreateWithURL((__bridge CFURLRef)url, CFSTR("public.png"), 1, nullptr);
            if (!dest) return 1;
            auto image = CGBitmapContextCreateImage(canvas);
            auto dpi = @{(__bridge NSString *)kCGImagePropertyDPIWidth:@300,
                         (__bridge NSString *)kCGImagePropertyDPIHeight:@300};
            CGImageDestinationAddImage(dest, image, (__bridge CFDictionaryRef)dpi);
            bool ok = CGImageDestinationFinalize(dest);
            CGImageRelease(image);
            CGContextRelease(canvas);
            CFRelease(dest);
            if (!ok) return 1;
        }
    }
    return 0;
}
