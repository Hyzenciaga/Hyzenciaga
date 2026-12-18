#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#import <dispatch/dispatch.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

static const int W = 1080;
static const int H = 420;
static const int N_FRAMES = 144; // 8.0s seamless loop @ 18fps

static inline double clampd(double x, double lo, double hi) {
    return x < lo ? lo : (x > hi ? hi : x);
}

static inline double smoothstep(double e0, double e1, double x) {
    double t = clampd((x - e0) / (e1 - e0), 0.0, 1.0);
    return t * t * (3.0 - 2.0 * t);
}

// Polynomial smooth-min for physical liquid glass surface tension (metaball coalescence)
static inline double smin(double a, double b, double k) {
    double h = clampd(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
    return b * (1.0 - h) + a * h - k * h * (1.0 - h);
}

static double sdRoundedBox(double px, double py, double bx, double by, double r) {
    double qx = fabs(px) - bx + r;
    double qy = fabs(py) - by + r;
    double outD = hypot(fmax(qx, 0.0), fmax(qy, 0.0));
    double inD = fmin(fmax(qx, qy), 0.0);
    return outD + inD - r;
}

// Liquid Glass SDF: central poised optical capsule + 2 orbiting coalescing liquid droplets
static double liquidGlassSDF(double x, double y, double phase) {
    double cx = W * 0.5;
    double cy = H * 0.5;
    double tilt = 0.024 * sin(phase);
    double dx = x - cx;
    double dy = y - cy;
    double rx = dx * cos(tilt) - dy * sin(tilt);
    double ry = dx * sin(tilt) + dy * cos(tilt);

    double breathW = 178.0 + 5.0 * sin(phase * 2.0);
    double breathH = 60.0 + 2.5 * cos(phase * 2.0);
    double dMain = sdRoundedBox(rx, ry, breathW, breathH, breathH);

    // Droplet 1: coalesces & detaches smoothly along upper-right / lower-right meniscus
    double d1x = 176.0 * cos(phase) + 22.0 * sin(phase * 2.0);
    double d1y = -56.0 * sin(phase * 2.0);
    double dDrop1 = hypot(rx - d1x, ry - d1y) - 27.0;

    // Droplet 2: counter-orbiting mercury-crystal bead on left meniscus
    double d2x = -182.0 * cos(phase + 1.05);
    double d2y = 50.0 * sin(phase + 1.05);
    double dDrop2 = hypot(rx - d2x, ry - d2y) - 20.0;

    double d = smin(dMain, dDrop1, 30.0);
    d = smin(d, dDrop2, 24.0);
    return d;
}

// Evaluate 3D Anatomical Pelagic Mako Shark at screen coordinate (px, py)
// dir = +1.0 (left-to-right foreground), -1.0 (right-to-left distant depth shark)
static int evalShark3D(double px, double py, double phase,
                       double sharkCX, double sharkCY, double scaleL, double dir,
                       double *outLum, char *outEdgeChar) {
    double pitch = 0.04 * dir * cos(phase * 2.0);

    double lx = ((px - sharkCX) / scaleL) * dir;
    double ly = -(py - sharkCY) / scaleL; // +ly is UP (dorsal)

    double rx = lx * cos(pitch) + ly * sin(pitch);
    double ry = -lx * sin(pitch) + ly * cos(pitch);

    if (rx < -1.10 || rx > 1.05 || ry < -0.54 || ry > 0.58) return 0;

    // Biomechanical traveling tail wave along body axis s = rx in [-1..1] (+1 is snout, -1 is tail tip)
    double tailEnv = pow(clampd((0.82 - rx) / 1.82, 0.0, 1.0), 2.1);
    double waveArg = 5.0 * rx - phase * 4.0;
    double latZ = 0.25 * tailEnv * sin(waveArg);
    double dLatZ_ds = 0.25 * tailEnv * 5.0 * cos(waveArg);

    double s = rx + 0.038 * latZ * dLatZ_ds;
    ry -= 0.028 * latZ;

    double bestZ = -999.0;
    double nx = 0.0, ny = 0.0, nz = 1.0;
    int hitPart = 0; // 1=body, 2=dorsal, 3=pectoral, 4=caudal, 5=pelvic

    // 1. FUSIFORM TORPEDO TRUNK (s in [-0.66, +0.98])
    if (s >= -0.66 && s <= 0.98) {
        double sn = (s + 0.66) / 1.64; // 0 at tail wrist, 1 at snout tip
        double yTop = 0.210 * pow(sin(M_PI * pow(sn, 0.76)), 0.90) + 0.024 * (1.0 - sn);
        double yBot = -0.165 * pow(sin(M_PI * pow(sn, 0.84)), 1.05) - 0.020 * (1.0 - sn);
        if (sn > 0.80) {
            double j = (sn - 0.80) / 0.20;
            yBot += 0.038 * sin(M_PI * j);
        }
        double yMid = 0.5 * (yTop + yBot);
        double halfH = 0.5 * (yTop - yBot);
        if (halfH > 0.004 && ry >= yBot && ry <= yTop) {
            double yn = (ry - yMid) / halfH;
            double zThick = halfH * 0.92 * sqrt(fmax(0.0, 1.0 - yn * yn));
            if (zThick > bestZ) {
                bestZ = zThick;
                hitPart = 1;
                nx = -0.26 * (s - 0.20) - 0.38 * dLatZ_ds;
                ny = yn * 0.92;
                nz = sqrt(fmax(0.06, 1.0 - yn * yn)) * 0.88;
            }
        }
    }

    // 2. SWEPT FALCATE DORSAL FIN (s in [-0.14, +0.25])
    if (s >= -0.16 && s <= 0.25 && ry > 0.08 && ry < 0.52) {
        double h = clampd((ry - 0.14) / 0.35, 0.0, 1.0);
        double leadS = 0.24 - 0.28 * pow(h, 1.15);
        double trailS = -0.05 - 0.09 * pow(h, 1.60) + 0.035 * sin(M_PI * h);
        if (s <= leadS && s >= trailS && h < 0.99) {
            double chord = fmax(0.018, leadS - trailS);
            double cn = (leadS - s) / chord;
            bestZ = fmax(bestZ, 0.05);
            hitPart = 2;
            nx = 0.55 * (0.42 - cn) - 0.32 * dLatZ_ds;
            ny = 0.32;
            nz = 0.78;
        }
    }

    // 3. SWEPT PECTORAL FIN (s in [-0.04, +0.42])
    if (s >= -0.05 && s <= 0.42 && ry < -0.04 && ry > -0.47) {
        double h = clampd((-0.06 - ry) / 0.38, 0.0, 1.0);
        double leadS = 0.39 - 0.31 * pow(h, 1.08);
        double trailS = 0.13 - 0.17 * pow(h, 1.28);
        if (s <= leadS && s >= trailS && h < 0.99) {
            double chord = fmax(0.018, leadS - trailS);
            double cn = (leadS - s) / chord;
            bestZ = 0.08;
            hitPart = 3;
            nx = 0.48 * (0.45 - cn);
            ny = -0.32;
            nz = 0.78;
        }
    }

    // 4. PELVIC MICRO-FIN
    if (s >= -0.45 && s <= -0.26 && ry < -0.04 && ry > -0.21) {
        double h = clampd((-0.06 - ry) / 0.13, 0.0, 1.0);
        double leadS = -0.27 - 0.11 * h;
        double trailS = -0.38 - 0.06 * h;
        if (s <= leadS && s >= trailS && h < 0.98) {
            hitPart = 5;
            nx = 0.2; ny = -0.45; nz = 0.78;
        }
    }

    // 5. FULL CRESCENT CAUDAL (TAIL) FIN (wider chord so ASCII grid always captures crisp lunate tail!)
    if (s >= -1.06 && s <= -0.56) {
        if (ry >= -0.02 && ry < 0.47) {
            double h = clampd((ry + 0.02) / 0.46, 0.0, 1.0);
            double leadS = -0.58 - 0.38 * pow(h, 1.06);
            double trailS = -0.75 - 0.24 * pow(h, 1.28);
            if (s <= leadS && s >= trailS && h < 0.99) {
                double cn = (leadS - s) / fmax(0.02, leadS - trailS);
                hitPart = 4;
                nx = 0.50 * (0.5 - cn) - 0.45 * dLatZ_ds;
                ny = 0.38;
                nz = 0.76;
            }
        }
        if (!hitPart && ry < 0.02 && ry > -0.34) {
            double h = clampd((0.02 - ry) / 0.33, 0.0, 1.0);
            double leadS = -0.58 - 0.26 * pow(h, 1.08);
            double trailS = -0.75 - 0.15 * pow(h, 1.32);
            if (s <= leadS && s >= trailS && h < 0.99) {
                double cn = (leadS - s) / fmax(0.02, leadS - trailS);
                hitPart = 4;
                nx = 0.50 * (0.5 - cn) - 0.45 * dLatZ_ds;
                ny = -0.22;
                nz = 0.76;
            }
        }
    }

    if (!hitPart) return 0;

    double nLen = sqrt(nx * nx + ny * ny + nz * nz) + 1e-6;
    nx /= nLen; ny /= nLen; nz /= nLen;

    double diff = fmax(0.0, nx * 0.30 + ny * 0.66 + nz * 0.68);
    double rim = pow(1.0 - clampd(nz, 0.0, 1.0), 2.1) * 0.46;
    double tailBoost = (hitPart == 4 || hitPart == 2) ? 0.18 : 0.0;
    double lum = 0.20 + 0.68 * diff + rim + tailBoost;

    char edgeCh = 0;
    // 5 Gill slits
    if (hitPart == 1 && s >= 0.34 && s <= 0.49 && ry >= -0.06 && ry <= 0.055) {
        double gPhase = (s - 0.34 + ry * 0.16) / 0.032;
        if (fabs(gPhase - floor(gPhase) - 0.5) < 0.20) {
            lum *= 0.42;
            edgeCh = (dir > 0) ? '/' : '\\';
        }
    }
    // Predator eye
    if (hitPart == 1 && hypot(s - 0.74, (ry - 0.036) * 1.25) < 0.026) {
        lum = 1.0;
        edgeCh = '@';
    }

    *outLum = clampd(lum, 0.10, 1.0);
    *outEdgeChar = edgeCh;
    return 1;
}

static void sampleBilinear(const uint8_t *buf, double fx, double fy, double *r, double *g, double *b) {
    fx = clampd(fx, 0.0, W - 1.001);
    fy = clampd(fy, 0.0, H - 1.001);
    int x0 = (int)fx, y0 = (int)fy;
    int x1 = x0 + 1, y1 = y0 + 1;
    double tx = fx - x0, ty = fy - y0;

    const uint8_t *p00 = buf + (y0 * W + x0) * 4;
    const uint8_t *p10 = buf + (y0 * W + x1) * 4;
    const uint8_t *p01 = buf + (y1 * W + x0) * 4;
    const uint8_t *p11 = buf + (y1 * W + x1) * 4;

    double w00 = (1.0 - tx) * (1.0 - ty);
    double w10 = tx * (1.0 - ty);
    double w01 = (1.0 - tx) * ty;
    double w11 = tx * ty;

    *r = p00[0] * w00 + p10[0] * w10 + p01[0] * w01 + p11[0] * w11;
    *g = p00[1] * w00 + p10[1] * w10 + p01[1] * w01 + p11[1] * w11;
    *b = p00[2] * w00 + p10[2] * w10 + p01[2] * w01 + p11[2] * w11;
}

// Micro-frosted 5-tap optical lens sample (eliminates harsh 1px neon aliasing on steep glass bevels!)
static void sampleFrosted(const uint8_t *buf, double fx, double fy, double blurRadius,
                          double *r, double *g, double *b) {
    if (blurRadius < 0.25) {
        sampleBilinear(buf, fx, fy, r, g, b);
        return;
    }
    double r0, g0, b0, r1, g1, b1, r2, g2, b2, r3, g3, b3, r4, g4, b4;
    sampleBilinear(buf, fx, fy, &r0, &g0, &b0);
    sampleBilinear(buf, fx + blurRadius, fy, &r1, &g1, &b1);
    sampleBilinear(buf, fx - blurRadius, fy, &r2, &g2, &b2);
    sampleBilinear(buf, fx, fy + blurRadius, &r3, &g3, &b3);
    sampleBilinear(buf, fx, fy - blurRadius, &r4, &g4, &b4);
    *r = r0 * 0.40 + (r1 + r2 + r3 + r4) * 0.15;
    *g = g0 * 0.40 + (g1 + g2 + g3 + g4) * 0.15;
    *b = b0 * 0.40 + (b1 + b2 + b3 + b4) * 0.15;
}

static void renderTheme(BOOL isDark, NSString *outDir) {
    [[NSFileManager defaultManager] createDirectoryAtPath:outDir withIntermediateDirectories:YES attributes:nil error:nil];

    // Exact GitHub canvas background colors for zero-border floating negative space!
    const double bgR = isDark ? 13.0 / 255.0 : 1.0;
    const double bgG = isDark ? 17.0 / 255.0 : 1.0;
    const double bgB = isDark ? 23.0 / 255.0 : 1.0;

    static const char *RAMP = " .:-=+*#%@";
    const int RAMP_LEN = 10;

    dispatch_apply(N_FRAMES, dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^(size_t fIdx) {
        @autoreleasepool {
            double phase = (2.0 * M_PI * (double)fIdx) / (double)N_FRAMES;
            double uLoop = phase / (2.0 * M_PI);

            CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
            uint8_t *sceneBuf = (uint8_t *)calloc(W * H * 4, 1);
            CGContextRef ctx = CGBitmapContextCreate(sceneBuf, W, H, 8, W * 4, cs,
                                                     kCGImageAlphaPremultipliedLast | kCGBitmapByteOrder32Big);
            CGContextSetAllowsAntialiasing(ctx, true);
            CGContextSetShouldAntialias(ctx, true);

            // 1. Vast open negative space matching GitHub's native canvas
            CGContextSetRGBFillColor(ctx, bgR, bgG, bgB, 1.0);
            CGContextFillRect(ctx, CGRectMake(0, 0, W, H));

            // 2. Render Crisp Non-Overlapping Monospace ASCII Ocean + 3D Sharks
            CTFontRef monoFont = CTFontCreateWithName(CFSTR("SFMono-Regular"), 9.2, NULL);
            const double cellW = 7.4;  // Generous cell width -> ZERO horizontal '@' overlap!
            const double cellH = 9.4;  // Tight vertical rhythm -> cohesive sculpted silhouette!
            int cols = (int)(W / cellW);
            int rows = (int)(H / cellH);

            // Primary foreground pelagic shark (420px long, glides left -> right directly behind Liquid Glass)
            double mainCX = -230.0 + uLoop * (W + 460.0);
            double mainCY = H * 0.50 + 16.0 * sin(phase * 2.0);

            // Distant deep-water silhouette shark (180px long, half-phase offset, glides right -> left in upper/lower depth)
            double uSub = fmod(uLoop + 0.50, 1.0);
            double subCX = (W + 140.0) - uSub * (W + 280.0);
            double subCY = H * 0.27 + 10.0 * cos(phase * 2.0);

            // 7 tiny schooling ASCII fish ("<><") drifting peacefully
            double fishX[7], fishY[7];
            for (int k = 0; k < 7; k++) {
                double fu = fmod(1.0 - uLoop + k * 0.09 + 0.22, 1.0);
                fishX[k] = -80.0 + fu * (W + 160.0);
                fishY[k] = H * 0.72 + (k % 3 - 1) * 18.0 + 9.0 * sin(phase * 2.0 + k * 1.1);
            }

            for (int r = 3; r < rows - 3; r++) {
                double py = (r + 0.5) * cellH;
                for (int c = 4; c < cols - 4; c++) {
                    double px = (c + 0.5) * cellW;

                    double lum = 0.0;
                    char edgeCh = 0;
                    char drawCh = 0;
                    double alpha = 0.0;

                    if (evalShark3D(px, py, phase, mainCX, mainCY, 208.0, 1.0, &lum, &edgeCh)) {
                        int idx = (int)round(lum * (RAMP_LEN - 1));
                        idx = idx < 1 ? 1 : (idx >= RAMP_LEN ? RAMP_LEN - 1 : idx);
                        drawCh = edgeCh ? edgeCh : RAMP[idx];
                        alpha = isDark ? (0.34 + 0.66 * lum) : (0.36 + 0.64 * lum);
                    } else if (evalShark3D(px, py, phase + 1.4, subCX, subCY, 88.0, -1.0, &lum, &edgeCh)) {
                        int idx = (int)round(lum * (RAMP_LEN - 2));
                        idx = idx < 1 ? 1 : (idx >= RAMP_LEN - 1 ? RAMP_LEN - 2 : idx);
                        drawCh = RAMP[idx];
                        alpha = (isDark ? 0.22 : 0.19) * lum;
                    } else {
                        for (int k = 0; k < 7; k++) {
                            double dx = px - fishX[k];
                            double dy = py - fishY[k];
                            if (fabs(dy) < 4.5 && fabs(dx) < 11.5) {
                                drawCh = (dx < -3.5) ? '<' : ((dx < 3.5) ? '>' : '<');
                                alpha = isDark ? 0.28 : 0.24;
                                break;
                            }
                        }
                        if (!drawCh && ((r * 37 + c * 19) % 131 == 0)) {
                            double distC = hypot((px - W * 0.5) / (W * 0.42), (py - H * 0.5) / (H * 0.38));
                            if (distC < 0.9) {
                                double tw = 0.5 + 0.5 * sin(phase * 2.0 + r + c * 0.4);
                                if (tw > 0.62) {
                                    drawCh = '.';
                                    alpha = (isDark ? 0.14 : 0.12) * (1.0 - distC * 0.7);
                                }
                            }
                        }
                    }

                    if (drawCh && alpha > 0.02) {
                        char sBuf[2] = {drawCh, 0};
                        NSString *gs = [NSString stringWithUTF8String:sBuf];
                        CGFloat gc[4] = {
                            isDark ? 0.90 : 0.08,
                            isDark ? 0.93 : 0.10,
                            isDark ? 0.98 : 0.14,
                            alpha
                        };
                        CGColorRef gCol = CGColorCreate(cs, gc);
                        NSDictionary *ga = @{
                            (__bridge NSString *)kCTFontAttributeName: (__bridge id)monoFont,
                            (__bridge NSString *)kCTForegroundColorAttributeName: (__bridge id)gCol,
                        };
                        NSAttributedString *as = [[NSAttributedString alloc] initWithString:gs attributes:ga];
                        CTLineRef ln = CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)as);
                        CGContextSetTextPosition(ctx, px - 2.8, H - py - 3.2);
                        CTLineDraw(ln, ctx);
                        CFRelease(ln);
                        CGColorRelease(gCol);
                    }
                }
            }
            CFRelease(monoFont);

            // 3. OPTICAL PASS: APPLE-GRADE CRYSTAL LIQUID GLASS + REFINED LEICA DISPERSION
            uint8_t *outBuf = (uint8_t *)malloc(W * H * 4);
            memcpy(outBuf, sceneBuf, W * H * 4);

            const double bevelW = 26.0; // Refined curved rim -> clear magnifying plateau inside!
            for (int y = 24; y < H - 24; y++) {
                for (int x = 100; x < W - 100; x++) {
                    double d = liquidGlassSDF((double)x, (double)y, phase);

                    // Soft ambient glass shadow on bottom-right exterior (0 <= d < 20)
                    if (d >= 0.0 && d < 20.0) {
                        double dUL = liquidGlassSDF(x - 4.0, y - 6.0, phase);
                        double dirFactor = clampd((d - dUL) / 7.2, 0.0, 1.0);
                        double sh = (1.0 - d / 20.0);
                        sh = sh * sh * dirFactor * (isDark ? 0.24 : 0.055);
                        if (sh > 0.001) {
                            uint8_t *dst = outBuf + (y * W + x) * 4;
                            dst[0] = (uint8_t)clampd(dst[0] * (1.0 - sh), 0.0, 255.0);
                            dst[1] = (uint8_t)clampd(dst[1] * (1.0 - sh), 0.0, 255.0);
                            dst[2] = (uint8_t)clampd(dst[2] * (1.0 - sh), 0.0, 255.0);
                        }
                        continue;
                    }
                    if (d >= 0.0) continue;

                    double cov = smoothstep(0.0, 1.4, -d);

                    double eps = 1.2;
                    double gx = (liquidGlassSDF(x + eps, y, phase) - liquidGlassSDF(x - eps, y, phase)) / (2.0 * eps);
                    double gy = (liquidGlassSDF(x, y + eps, phase) - liquidGlassSDF(x, y - eps, phase)) / (2.0 * eps);
                    double gLen = hypot(gx, gy) + 1e-6;
                    gx /= gLen; gy /= gLen;

                    double u = clampd(-d / bevelW, 0.0, 1.0);
                    double oneMinusU = 1.0 - u;
                    double z = sqrt(fmax(0.002, 1.0 - oneMinusU * oneMinusU));
                    double slope = (oneMinusU * oneMinusU) / (z + 0.12);

                    double nx = gx * slope * 0.90;
                    double ny = gy * slope * 0.90;
                    double nz = 1.0;
                    double nInv = 1.0 / sqrt(nx * nx + ny * ny + nz * nz);
                    nx *= nInv; ny *= nInv; nz *= nInv;

                    // Gentle liquid wave + optical dome magnification (1.16x crisp magnification inside!)
                    double ripX = 1.8 * sin(x * 0.030 + phase * 2.0) * cos(y * 0.038 - phase);
                    double ripY = 1.8 * cos(x * 0.026 - phase) * sin(y * 0.034 + phase * 2.0);
                    double magX = (x - W * 0.5) * (-0.13 * z);
                    double magY = (y - H * 0.5) * (-0.13 * z);

                    double dispStrength = 28.0;
                    double baseDX = -nx * dispStrength + magX + ripX;
                    double baseDY = -ny * dispStrength + magY + ripY;

                    // Subtle Leica crystal chromatic dispersion (±8% R/G/B split + frosted rim diffusion!)
                    double frost = (1.0 - u) * 1.45;
                    double rR, dm1, dm2, dm3, gG, dm4, dm5, dm6, bB;
                    sampleFrosted(sceneBuf, x + baseDX * 0.92, y + baseDY * 0.92, frost, &rR, &dm1, &dm2);
                    sampleFrosted(sceneBuf, x + baseDX * 1.00, y + baseDY * 1.00, frost, &dm3, &gG, &dm4);
                    sampleFrosted(sceneBuf, x + baseDX * 1.08, y + baseDY * 1.08, frost, &dm5, &dm6, &bB);

                    // Translucent Liquid Glass material body tint (visible even over pure #FFFFFF!)
                    if (isDark) {
                        rR = rR * 1.04 + 11.0;
                        gG = gG * 1.06 + 15.0;
                        bB = bB * 1.10 + 23.0;
                    } else {
                        // Cool optical crystal tint on white gallery paper
                        rR = rR * 0.955 + 235.0 * 0.032 - 3.0;
                        gG = gG * 0.962 + 242.0 * 0.032 - 1.5;
                        bB = bB * 0.978 + 252.0 * 0.032 + 2.0;
                    }

                    double fresnel = pow(1.0 - clampd(nz, 0.0, 1.0), 2.8);
                    double h1Dot = fmax(0.0, nx * (-0.54) + ny * (-0.64) + nz * 0.55);
                    double spec1 = pow(h1Dot, 30.0) * (isDark ? 115.0 : 96.0);
                    double h2Dot = fmax(0.0, nx * 0.56 + ny * 0.58 + nz * 0.59);
                    double spec2 = pow(h2Dot, 20.0) * (isDark ? 55.0 : 48.0);

                    double angle = atan2(ny, nx);
                    double prismR = 0.5 + 0.5 * cos(angle + phase);
                    double prismG = 0.5 + 0.5 * cos(angle + phase + 2.1);
                    double prismB = 0.5 + 0.5 * cos(angle + phase + 4.2);

                    double finR, finG, finB;
                    if (isDark) {
                        double rim = fresnel * 54.0;
                        finR = rR + spec1 + spec2 * 0.8 + rim * (0.68 + 0.45 * prismR);
                        finG = gG + spec1 + spec2 * 0.95 + rim * (0.72 + 0.45 * prismG);
                        finB = bB + spec1 + spec2 * 1.15 + rim * (0.82 + 0.45 * prismB);
                    } else {
                        // On white background: crisp silver-slate Fresnel rim + pure white top specular + delicate prism
                        double silverContour = fresnel * 38.0;
                        finR = rR - silverContour * (0.88 - 0.30 * prismR) + spec1 + spec2 * 0.5;
                        finG = gG - silverContour * (0.84 - 0.30 * prismG) + spec1 + spec2 * 0.6;
                        finB = bB - silverContour * (0.72 - 0.35 * prismB) + spec1 + spec2 * 0.8;
                    }

                    uint8_t *orig = sceneBuf + (y * W + x) * 4;
                    uint8_t *dst = outBuf + (y * W + x) * 4;
                    dst[0] = (uint8_t)clampd(orig[0] * (1.0 - cov) + finR * cov, 0.0, 255.0);
                    dst[1] = (uint8_t)clampd(orig[1] * (1.0 - cov) + finG * cov, 0.0, 255.0);
                    dst[2] = (uint8_t)clampd(orig[2] * (1.0 - cov) + finB * cov, 0.0, 255.0);
                    dst[3] = 255;
                }
            }

            // 4. Engrave crisp, poised "hyzenciaga" right on the focal plane of the Liquid Glass!
            CGContextRef outCtx = CGBitmapContextCreate(outBuf, W, H, 8, W * 4, cs,
                                                        kCGImageAlphaPremultipliedLast | kCGBitmapByteOrder32Big);
            CGContextSetAllowsAntialiasing(ctx, true);
            CGContextSetShouldAntialias(outCtx, true);

            CTFontRef titleFont = CTFontCreateWithName(CFSTR("IowanOldStyle-Italic"), 29.0, NULL);
            CGFloat tc[4] = {
                isDark ? 0.95 : 0.08,
                isDark ? 0.96 : 0.09,
                isDark ? 0.99 : 0.12,
                isDark ? 0.86 : 0.82
            };
            CGColorRef tCol = CGColorCreate(cs, tc);
            NSDictionary *tAttrs = @{
                (__bridge NSString *)kCTFontAttributeName: (__bridge id)titleFont,
                (__bridge NSString *)kCTForegroundColorAttributeName: (__bridge id)tCol,
                (__bridge NSString *)kCTKernAttributeName: @(6.5),
            };
            NSAttributedString *tStr = [[NSAttributedString alloc] initWithString:@"hyzenciaga" attributes:tAttrs];
            CTLineRef tLine = CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)tStr);
            double tW = CTLineGetTypographicBounds(tLine, NULL, NULL, NULL);
            CGContextSetTextPosition(outCtx, (W - tW) * 0.5 + 3.0, H * 0.5 - 9.0);
            CTLineDraw(tLine, outCtx);
            CFRelease(tLine);
            CGColorRelease(tCol);
            CFRelease(titleFont);

            CGImageRef img = CGBitmapContextCreateImage(outCtx);
            NSString *path = [NSString stringWithFormat:@"%@/frame_%04zu.png", outDir, fIdx];
            CGImageDestinationRef dest = CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:path],
                                                                         CFSTR("public.png"), 1, NULL);
            CGImageDestinationAddImage(dest, img, NULL);
            CGImageDestinationFinalize(dest);

            CFRelease(dest);
            CGImageRelease(img);
            CGContextRelease(outCtx);
            CGContextRelease(ctx);
            CGColorSpaceRelease(cs);
            free(outBuf);
            free(sceneBuf);
        }
    });
}

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        renderTheme(YES, @"/tmp/shark_dark");
        renderTheme(NO, @"/tmp/shark_light");
        printf("Rendered v2 Liquid Glass x ASCII Shark (288 frames).\n");
    }
    return 0;
}
