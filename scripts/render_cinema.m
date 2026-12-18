#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#include <math.h>

static const int WIDTH = 1200;
static const int HEIGHT = 376;
static const int FPS = 24;
static const int TOTAL_FRAMES = 384; // 16.0s @ 24fps (32 beats @ 120 BPM)

static double easeOutExpo(double x) {
    if (x <= 0.0) return 0.0;
    if (x >= 1.0) return 1.0;
    return 1.0 - pow(2.0, -9.0 * x);
}

static double smoothCubic(double x) {
    if (x <= 0.0) return 0.0;
    if (x >= 1.0) return 1.0;
    return 1.0 - pow(1.0 - x, 3.4);
}

static CGColorRef rgba(CGColorSpaceRef cs, double r, double g, double b, double a) {
    CGFloat comps[4] = {r, g, b, a};
    return CGColorCreate(cs, comps);
}

static void drawText(CGContextRef ctx, NSString *str, NSString *fontName, CGFloat size,
                     CGColorRef color, CGFloat x, CGFloat yTop, CGFloat tracking, BOOL alignRight, BOOL alignCenter) {
    CTFontRef font = CTFontCreateWithName((__bridge CFStringRef)fontName, size, NULL);
    NSNumber *kern = @(tracking);
    NSDictionary *attrs = @{
        (__bridge NSString *)kCTFontAttributeName: (__bridge id)font,
        (__bridge NSString *)kCTForegroundColorAttributeName: (__bridge id)color,
        (__bridge NSString *)kCTKernAttributeName: kern,
    };
    NSAttributedString *attrStr = [[NSAttributedString alloc] initWithString:str attributes:attrs];
    CTLineRef line = CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)attrStr);
    CGFloat ascent = 0, descent = 0, leading = 0;
    double w = CTLineGetTypographicBounds(line, &ascent, &descent, &leading);

    CGFloat drawX = x;
    if (alignRight) drawX = x - w;
    else if (alignCenter) drawX = x - w * 0.5;

    // CoreGraphics origin is bottom-left
    CGFloat drawY = HEIGHT - yTop;
    CGContextSaveGState(ctx);
    CGContextSetTextMatrix(ctx, CGAffineTransformIdentity);
    CGContextSetTextPosition(ctx, drawX, drawY);
    CTLineDraw(line, ctx);
    CGContextRestoreGState(ctx);

    CFRelease(line);
    CFRelease(font);
}

static void drawLine(CGContextRef ctx, CGFloat x1, CGFloat y1Top, CGFloat x2, CGFloat y2Top, CGColorRef col, CGFloat lw) {
    CGContextSaveGState(ctx);
    CGContextSetStrokeColorWithColor(ctx, col);
    CGContextSetLineWidth(ctx, lw);
    CGContextMoveToPoint(ctx, x1, HEIGHT - y1Top);
    CGContextAddLineToPoint(ctx, x2, HEIGHT - y2Top);
    CGContextStrokePath(ctx);
    CGContextRestoreGState(ctx);
}

static void drawCrosshair(CGContextRef ctx, CGFloat x, CGFloat yTop, CGColorRef col) {
    drawLine(ctx, x - 4.5, yTop, x + 4.5, yTop, col, 0.85);
    drawLine(ctx, x, yTop - 4.5, x, yTop + 4.5, col, 0.85);
}

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        NSString *outDir = @"/tmp/hyz_frames";
        [[NSFileManager defaultManager] createDirectoryAtPath:outDir withIntermediateDirectories:YES attributes:nil error:nil];

        CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();

        // Precompute deterministic random particles for Scene 1 (Faraday filings)
        const int N_FILINGS = 760;
        double fx[N_FILINGS], fy[N_FILINGS], randAng[N_FILINGS];
        unsigned int seed = 20261218;
        for (int i = 0; i < N_FILINGS; i++) {
            seed = seed * 1664525u + 1013904223u;
            double u1 = (seed & 0xFFFFFF) / (double)0x1000000;
            seed = seed * 1664525u + 1013904223u;
            double u2 = (seed & 0xFFFFFF) / (double)0x1000000;
            seed = seed * 1664525u + 1013904223u;
            double u3 = (seed & 0xFFFFFF) / (double)0x1000000;
            fx[i] = 690.0 + u1 * 450.0;
            fy[i] = 64.0 + u2 * 250.0;
            randAng[i] = u3 * M_PI * 2.0;
        }

        for (int f = 0; f < TOTAL_FRAMES; f++) {
            double t = (double)f / (double)FPS;
            int scene = f / 96; // 0..3 (each 4.0s = 96 frames)
            double st = (f % 96) / 96.0; // 0..1 within scene
            double beatPhase = fmod(t, 0.5) / 0.5; // 120 BPM pulse
            double beatPulse = exp(-beatPhase * 5.0);

            BOOL isLight = (scene == 1); // Scene 2 cuts sharply to Anthropic Warm Parchment!

            CGContextRef ctx = CGBitmapContextCreate(NULL, WIDTH, HEIGHT, 8, WIDTH * 4, cs,
                                                     kCGImageAlphaPremultipliedLast);
            CGContextSetAllowsAntialiasing(ctx, true);
            CGContextSetShouldAntialias(ctx, true);

            CGColorRef bgCol    = isLight ? rgba(cs, 0.980, 0.973, 0.953, 1.0) : rgba(cs, 0.051, 0.051, 0.047, 1.0);
            CGColorRef inkCol   = isLight ? rgba(cs, 0.078, 0.078, 0.075, 1.0) : rgba(cs, 0.949, 0.937, 0.914, 1.0);
            CGColorRef secCol   = isLight ? rgba(cs, 0.325, 0.306, 0.278, 1.0) : rgba(cs, 0.663, 0.643, 0.608, 1.0);
            CGColorRef muteCol  = isLight ? rgba(cs, 0.530, 0.506, 0.463, 1.0) : rgba(cs, 0.431, 0.416, 0.384, 1.0);
            CGColorRef ruleCol  = isLight ? rgba(cs, 0.855, 0.831, 0.784, 1.0) : rgba(cs, 0.180, 0.173, 0.157, 1.0);
            CGColorRef accCol   = isLight ? rgba(cs, 0.769, 0.353, 0.220, 1.0) : rgba(cs, 0.851, 0.467, 0.341, 1.0);
            CGColorRef brassCol = isLight ? rgba(cs, 0.549, 0.427, 0.275, 1.0) : rgba(cs, 0.784, 0.663, 0.494, 1.0);
            CGColorRef sageCol  = isLight ? rgba(cs, 0.290, 0.471, 0.392, 1.0) : rgba(cs, 0.498, 0.659, 0.588, 1.0);

            // Fill canvas
            CGContextSetFillColorWithColor(ctx, bgCol);
            CGContextFillRect(ctx, CGRectMake(0, 0, WIDTH, HEIGHT));

            // Frame registration hairlines & timecode
            drawLine(ctx, 40, 44, WIDTH - 40, 44, ruleCol, 0.85);
            drawLine(ctx, 40, HEIGHT - 38, WIDTH - 40, HEIGHT - 38, ruleCol, 0.85);
            drawCrosshair(ctx, 52, 44, muteCol);
            drawCrosshair(ctx, WIDTH - 52, 44, muteCol);
            drawCrosshair(ctx, 52, HEIGHT - 38, muteCol);
            drawCrosshair(ctx, WIDTH - 52, HEIGHT - 38, muteCol);

            int secWhole = (int)t;
            int frameRem = f % FPS;
            NSString *tc = [NSString stringWithFormat:@"TC 00:00:%02d:%02d  //  120.0 BPM  //  24FPS DIRECTOR'S REEL", secWhole, frameRem];
            drawText(ctx, @"ARCHIVE OF INFERENCE · HYZENCIAGA", @"SFMono-Regular", 10.0, muteCol, 52, 29, 1.6, NO, NO);
            drawText(ctx, tc, @"SFMono-Regular", 10.0, secCol, WIDTH - 52, 29, 1.3, YES, NO);

            // 120 BPM Beat indicator dot
            CGColorRef pulseCol = isLight ? rgba(cs, 0.769, 0.353, 0.220, 0.35 + 0.65 * beatPulse)
                                          : rgba(cs, 0.851, 0.467, 0.341, 0.35 + 0.65 * beatPulse);
            CGContextSetFillColorWithColor(ctx, pulseCol);
            CGFloat pr = 3.0 + 1.8 * beatPulse;
            CGContextFillEllipseInRect(ctx, CGRectMake(346 - pr, HEIGHT - 25 - pr, pr * 2, pr * 2));
            CGColorRelease(pulseCol);

            double enter = smoothCubic(st / 0.24);
            CGFloat ySlide = (1.0 - enter) * 14.0;

            if (scene == 0) {
                // SCENE 1: FARADAY IRON-FILING INFERENCE FIELD (Kimi K3 Homage)
                drawLine(ctx, 660, 44, 660, HEIGHT - 38, ruleCol, 0.85);
                drawText(ctx, @"SCENE 01 / 04  —  THE ARCHIVE OF INFERENCE", @"SFMono-Regular", 10.5, accCol, 52, 86 + ySlide, 1.8, NO, NO);
                drawText(ctx, @"Intelligence is not noise.", @"IowanOldStyle-Roman", 46.0, inkCol, 52, 146 + ySlide, -0.4, NO, NO);
                drawText(ctx, @"It is quiet order.", @"IowanOldStyle-Italic", 48.0, accCol, 52, 202 + ySlide, -0.3, NO, NO);
                drawText(ctx, @"一念万象 · 抽象推理力场的秩序化显影", @"Songti SC", 15.0, secCol, 52, 252 + ySlide, 1.2, NO, NO);
                drawText(ctx, @"MODELING LATENT TOPOLOGY  ·  ∇ × B = μ₀J", @"SFMono-Regular", 10.0, muteCol, 52, 304, 1.4, NO, NO);

                // Iron filings aligning from entropy into magnetic dipole field lines
                double align = easeOutExpo(fmin(1.0, st * 1.35));
                double cx = 915.0, cy = 188.0;
                double poleSep = 74.0;
                double rot = -0.28 + 0.14 * sin(t * 0.8);
                double p1x = cx - poleSep * cos(rot), p1y = cy - poleSep * sin(rot);
                double p2x = cx + poleSep * cos(rot), p2y = cy + poleSep * sin(rot);

                for (int i = 0; i < N_FILINGS; i++) {
                    double dx1 = fx[i] - p1x, dy1 = fy[i] - p1y;
                    double dx2 = fx[i] - p2x, dy2 = fy[i] - p2y;
                    double r1 = hypot(dx1, dy1) + 12.0;
                    double r2 = hypot(dx2, dy2) + 12.0;
                    double bx = dx1 / (r1 * r1 * r1) - dx2 / (r2 * r2 * r2);
                    double by = dy1 / (r1 * r1 * r1) - dy2 / (r2 * r2 * r2);
                    double targetAng = atan2(by, bx);
                    // Shortest angle interpolation
                    double diff = atan2(sin(targetAng - randAng[i]), cos(targetAng - randAng[i]));
                    double curAng = randAng[i] + diff * align;

                    double distCenter = hypot(fx[i] - cx, fy[i] - cy);
                    if (distCenter > 195.0) continue;
                    double alpha = (1.0 - distCenter / 205.0) * (0.32 + 0.58 * align);
                    BOOL isAccent = (i % 9 == 0);
                    CGColorRef needleCol = isAccent
                        ? rgba(cs, 0.851, 0.467, 0.341, alpha * 1.1)
                        : rgba(cs, 0.949, 0.937, 0.914, alpha * 0.78);
                    double len = isAccent ? 6.2 : 4.6;
                    drawLine(ctx,
                             fx[i] - cos(curAng) * len, fy[i] - sin(curAng) * len,
                             fx[i] + cos(curAng) * len, fy[i] + sin(curAng) * len,
                             needleCol, isAccent ? 1.25 : 0.9);
                    CGColorRelease(needleCol);
                }
            } else if (scene == 1) {
                // SCENE 2: ANTHROPIC WARM PARCHMENT — SEMANTIC EVALUATION HARNESS
                drawLine(ctx, 650, 44, 650, HEIGHT - 38, ruleCol, 0.85);
                drawText(ctx, @"SCENE 02 / 04  —  SEMANTIC EVALUATION HARNESS", @"SFMono-Regular", 10.5, accCol, 52, 86 + ySlide, 1.8, NO, NO);
                drawText(ctx, @"Defining what “good”", @"IowanOldStyle-Roman", 46.0, inkCol, 52, 146 + ySlide, -0.4, NO, NO);
                drawText(ctx, @"means for frontier AI.", @"IowanOldStyle-Italic", 47.0, accCol, 52, 202 + ySlide, -0.3, NO, NO);
                drawText(ctx, @"以评估者的视角审视系统，以建设者的秩序收敛幻觉", @"Songti SC", 15.0, secCol, 52, 252 + ySlide, 1.0, NO, NO);
                drawText(ctx, @"LLM RUBRICS  ·  RAG FIDELITY  ·  MULTIMODAL ALIGNMENT", @"SFMono-Regular", 10.0, muteCol, 52, 304, 1.4, NO, NO);

                // Animated Psychometric / Pareto Gaussian & Calibration Grid on right
                double gx0 = 692.0, gw = 446.0, gyBase = 278.0;
                for (int g = 0; g <= 4; g++) {
                    double gy = 98.0 + g * 45.0;
                    drawLine(ctx, gx0, gy, gx0 + gw, gy, ruleCol, 0.7);
                }
                double sweep = smoothCubic(fmin(1.0, st * 1.25));
                // Baseline noisy curve vs calibrated evaluation curve
                CGContextSaveGState(ctx);
                CGContextSetStrokeColorWithColor(ctx, muteCol);
                CGContextSetLineWidth(ctx, 1.1);
                CGFloat dash[2] = {4, 4};
                CGContextSetLineDash(ctx, 0, dash, 2);
                CGContextBeginPath(ctx);
                for (int k = 0; k <= 120; k++) {
                    double u = k / 120.0;
                    double px = gx0 + u * gw;
                    double py = gyBase - (110.0 * exp(-pow((u - 0.36) / 0.22, 2.0)) + 16.0 * sin(u * 22.0));
                    if (k == 0) CGContextMoveToPoint(ctx, px, HEIGHT - py);
                    else CGContextAddLineToPoint(ctx, px, HEIGHT - py);
                }
                CGContextStrokePath(ctx);
                CGContextRestoreGState(ctx);

                // Calibrated Pareto curve morphing smoothly
                CGContextSaveGState(ctx);
                CGContextSetStrokeColorWithColor(ctx, accCol);
                CGContextSetLineWidth(ctx, 2.2);
                CGContextBeginPath(ctx);
                int maxK = (int)(120 * sweep);
                double peakX = gx0, peakY = gyBase;
                for (int k = 0; k <= maxK; k++) {
                    double u = k / 120.0;
                    double px = gx0 + u * gw;
                    double bell = 148.0 * exp(-pow((u - 0.62) / 0.14, 2.0));
                    double py = gyBase - bell;
                    if (u >= 0.615 && u <= 0.625) { peakX = px; peakY = py; }
                    if (k == 0) CGContextMoveToPoint(ctx, px, HEIGHT - py);
                    else CGContextAddLineToPoint(ctx, px, HEIGHT - py);
                }
                CGContextStrokePath(ctx);
                CGContextRestoreGState(ctx);

                if (sweep > 0.64) {
                    drawLine(ctx, peakX, 86, peakX, gyBase, brassCol, 0.85);
                    CGContextSetFillColorWithColor(ctx, accCol);
                    CGContextFillEllipseInRect(ctx, CGRectMake(peakX - 4.5, HEIGHT - peakY - 4.5, 9, 9));
                    NSString *score = [NSString stringWithFormat:@"J(π*) = %.3f  ·  ALIGNED", 0.942 + 0.042 * sweep];
                    drawText(ctx, score, @"SFMono-Regular", 10.5, accCol, peakX + 12, peakY + 4, 1.1, NO, NO);
                }
                drawText(ctx, @"FIG 2.1 // SEMANTIC FIDELITY POSTERIOR", @"SFMono-Regular", 9.5, muteCol, gx0, 304, 1.4, NO, NO);

            } else if (scene == 2) {
                // SCENE 3: 3D TOROIDAL TOPOLOGY & INDUSTRIAL / SONIC CRAFT
                drawLine(ctx, 650, 44, 650, HEIGHT - 38, ruleCol, 0.85);
                drawText(ctx, @"SCENE 03 / 04  —  TACTILE ORDER & NEW MEDIA", @"SFMono-Regular", 10.5, brassCol, 52, 86 + ySlide, 1.8, NO, NO);
                drawText(ctx, @"Swiss rigor. Pure form.", @"IowanOldStyle-Roman", 46.0, inkCol, 52, 146 + ySlide, -0.4, NO, NO);
                drawText(ctx, @"Tokyo minimal pulse.", @"IowanOldStyle-Italic", 47.0, brassCol, 52, 202 + ySlide, -0.3, NO, NO);
                drawText(ctx, @"工业设计、3D 数字制造与电子混音的跨媒介共振", @"Songti SC", 15.0, secCol, 52, 252 + ySlide, 1.0, NO, NO);
                drawText(ctx, @"TOKEN DANCE  ·  CLAUDEDANCE  ·  SUPER GRILL  ·  BAMBU 3D", @"SFMono-Regular", 10.0, muteCol, 52, 304, 1.3, NO, NO);

                // 3D Rotating Toroidal Particle Cloud
                double cx = 918.0, cy = 188.0;
                double rotA = t * 0.65;
                double rotB = 0.82 + 0.18 * sin(t * 0.5);
                int NU = 36, NV = 18;
                for (int iu = 0; iu < NU; iu++) {
                    double u = (2.0 * M_PI * iu) / NU;
                    for (int iv = 0; iv < NV; iv++) {
                        double v = (2.0 * M_PI * iv) / NV + t * 0.9;
                        double R = 92.0, r = 38.0 + 4.0 * beatPulse;
                        double x3 = (R + r * cos(v)) * cos(u);
                        double y3 = (R + r * cos(v)) * sin(u);
                        double z3 = r * sin(v);
                        // Rotate Z then X
                        double xz = x3 * cos(rotA) - y3 * sin(rotA);
                        double yz = x3 * sin(rotA) + y3 * cos(rotA);
                        double yx = yz * cos(rotB) - z3 * sin(rotB);
                        double zx = yz * sin(rotB) + z3 * cos(rotB);

                        double depth = (zx + 140.0) / 280.0; // ~0..1
                        double px = cx + xz;
                        double py = cy + yx * 0.86;
                        double rad = 1.1 + 1.9 * fmax(0.1, depth);
                        double alpha = 0.18 + 0.75 * fmax(0.0, depth);

                        CGColorRef pCol = (iv == 0)
                            ? rgba(cs, 0.851, 0.467, 0.341, alpha)
                            : rgba(cs, 0.949, 0.937, 0.914, alpha * 0.72);
                        CGContextSetFillColorWithColor(ctx, pCol);
                        CGContextFillEllipseInRect(ctx, CGRectMake(px - rad, HEIGHT - py - rad, rad * 2, rad * 2));
                        CGColorRelease(pCol);
                    }
                }
            } else {
                // SCENE 4: FINALE TITLE CARD — STEVE XU // I CONTAIN MULTITUDES
                // Subtle pulsing concentric acoustic rings in center
                double cx = WIDTH * 0.5, cy = HEIGHT * 0.5;
                for (int ring = 1; ring <= 4; ring++) {
                    double rr = 72.0 * ring + 10.0 * beatPulse;
                    CGColorRef rCol = rgba(cs, 0.851, 0.467, 0.341, 0.11 / ring);
                    CGContextSetStrokeColorWithColor(ctx, rCol);
                    CGContextSetLineWidth(ctx, 0.9);
                    CGContextStrokeEllipseInRect(ctx, CGRectMake(cx - rr, HEIGHT - cy - rr, rr * 2, rr * 2));
                    CGColorRelease(rCol);
                }

                drawText(ctx, @"STEVE XU  ·  徐海翔  ·  @HYZENCIAGA", @"SFMono-Regular", 11.5, accCol, cx, 108 + ySlide * 0.6, 2.6, NO, YES);
                drawText(ctx, @"“I contain multitudes.”", @"IowanOldStyle-Italic", 56.0, inkCol, cx, 184 + ySlide, -0.4, NO, YES);
                drawText(ctx, @"AI EVALUATION ENGINEER  ×  INDUSTRIAL DESIGNER  ×  NEW MEDIA MAKER", @"SFMono-Regular", 10.5, secCol, cx, 238 + ySlide * 0.5, 1.8, NO, YES);
                drawText(ctx, @"TOKYO, JAPAN  ·  35.6762°N, 139.6503°E  ·  HEXAHAIX.DEV", @"SFMono-Regular", 9.8, muteCol, cx, 268, 1.5, NO, YES);

                // Vermilion Seal Stamp in bottom-right corner
                CGContextSetStrokeColorWithColor(ctx, accCol);
                CGContextSetLineWidth(ctx, 1.2);
                CGContextStrokeRect(ctx, CGRectMake(WIDTH - 96, 56, 34, 34));
                drawText(ctx, @"海翔", @"Songti SC", 13.0, accCol, WIDTH - 79, HEIGHT - 68, 0.5, NO, YES);
            }

            // Bottom progress scrubber bar
            double prog = (double)(f + 1) / (double)TOTAL_FRAMES;
            drawLine(ctx, 52, HEIGHT - 20, 52 + (WIDTH - 104) * prog, HEIGHT - 20, accCol, 1.6);

            // Export PNG frame
            CGImageRef img = CGBitmapContextCreateImage(ctx);
            NSString *framePath = [NSString stringWithFormat:@"%@/frame_%04d.png", outDir, f];
            NSURL *url = [NSURL fileURLWithPath:framePath];
            CGImageDestinationRef dest = CGImageDestinationCreateWithURL((__bridge CFURLRef)url, CFSTR("public.png"), 1, NULL);
            CGImageDestinationAddImage(dest, img, NULL);
            CGImageDestinationFinalize(dest);

            CFRelease(dest);
            CGImageRelease(img);
            CGColorRelease(bgCol);
            CGColorRelease(inkCol);
            CGColorRelease(secCol);
            CGColorRelease(muteCol);
            CGColorRelease(ruleCol);
            CGColorRelease(accCol);
            CGColorRelease(brassCol);
            CGColorRelease(sageCol);
            CGContextRelease(ctx);
        }

        CGColorSpaceRelease(cs);
        printf("Rendered %d Retina cinema frames to /tmp/hyz_frames\n", TOTAL_FRAMES);
    }
    return 0;
}
