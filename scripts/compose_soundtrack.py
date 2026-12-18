#!/usr/bin/env python3
"""
Compose an original 16.0-second (8 bars @ 120.0 BPM) stereo electronic score:
"Archive of Inference (Tokyo Night Shift)" — Fm9 -> Abmaj9 -> Dbmaj9(#11) -> C7(b9,b13)
Inspired by Ryuichi Sakamoto, Alva Noto micro-percussion & Tokyo minimal listening bars.
Outputs 44.1kHz 16-bit stereo WAV to /tmp/tokyo_night_shift.wav
"""

from __future__ import annotations
import math
import random
import struct
import wave

SR = 44100
DURATION = 16.0  # 8 bars at 120 BPM (0.5s per beat, 2.0s per bar)
N_SAMPLES = int(SR * DURATION)
TWO_PI = 2.0 * math.pi


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def soft_clip(x: float) -> float:
    return math.tanh(x * 1.15) * 0.88


def main() -> None:
    rng = random.Random(20261218)
    left = [0.0] * N_SAMPLES
    right = [0.0] * N_SAMPLES

    # 1. Warm FM Fender Rhodes Chords (2 bars = 4.0s each)
    # Fm9 -> Abmaj9 -> Dbmaj9(#11) -> C7(b9,b13)
    chords = [
        (0.0, 4.0, [53, 60, 63, 67, 70, 72]),      # F3 C4 Eb4 G4 Bb4 C5 (Fm9/11)
        (4.0, 8.0, [56, 63, 67, 70, 74]),          # Ab3 Eb4 G4 Bb4 D5/Eb
        (8.0, 12.0, [53, 61, 65, 68, 72, 75]),     # DbMaj9(#11) voicing
        (12.0, 16.0, [52, 58, 61, 64, 68, 72]),    # C7alt warm resolution
    ]

    for t0, t1, notes in chords:
        s0 = int(t0 * SR)
        s1 = min(N_SAMPLES, int((t1 + 0.35) * SR))
        freqs = [midi_to_hz(n) for n in notes]
        for i in range(s0, s1):
            dt = (i - s0) / SR
            # Smooth attack + warm exponential Rhodes tine decay
            att = min(1.0, dt / 0.035)
            rel = 1.0 if (i / SR) < t1 else max(0.0, 1.0 - ((i / SR) - t1) / 0.35)
            env = att * math.exp(-dt * 0.42) * rel
            tine_env = att * math.exp(-dt * 3.8) * rel

            sig = 0.0
            for idx, f in enumerate(freqs):
                detune = 1.0 + (idx - 2.5) * 0.0007
                mod = 0.65 * tine_env * math.sin(TWO_PI * (f * 2.0) * dt)
                mod2 = 0.14 * tine_env * math.sin(TWO_PI * (f * 7.0) * dt)
                sig += math.sin(TWO_PI * f * detune * dt + mod + mod2)
            sig *= (0.072 * env)

            # Stereo Rhodes autopan (1.5 Hz gentle tremolo)
            pan = 0.5 + 0.28 * math.sin(TWO_PI * 1.25 * (i / SR))
            left[i] += sig * (0.65 + 0.35 * pan)
            right[i] += sig * (1.0 - 0.35 * pan)

    # 2. Deep Sub-Bass Pulse (sidechained slightly to the 120 BPM kick)
    bass_prog = [
        (0.0, 4.0, 41),   # F2
        (4.0, 8.0, 44),   # Ab2
        (8.0, 12.0, 37),  # Db2
        (12.0, 16.0, 36), # C2
    ]
    for t0, t1, note in bass_prog:
        f = midi_to_hz(note)
        s0, s1 = int(t0 * SR), int(t1 * SR)
        phase = 0.0
        for i in range(s0, s1):
            t_sec = i / SR
            beat_pos = (t_sec % 0.5) / 0.5  # 0..1 every beat
            # Sidechain duck on beat downbeat
            duck = 0.30 + 0.70 * min(1.0, beat_pos / 0.38)
            fade_end = min(1.0, (t1 - t_sec) / 0.06) * min(1.0, (t_sec - t0) / 0.04)
            phase += TWO_PI * f / SR
            sub = (0.78 * math.sin(phase) + 0.22 * math.sin(2.0 * phase)) * 0.19 * duck * fade_end
            left[i] += sub
            right[i] += sub

    # 3. 120 BPM Minimal Micro-House Kick & Alva-Noto Precision Clicks
    for beat in range(32):
        bt = beat * 0.5
        s0 = int(bt * SR)
        # Warm soft kick on every quarter note (muted on beat 15 & 31 for breath before scene cut!)
        if beat not in (15, 31):
            k_len = int(0.24 * SR)
            phase = 0.0
            for k in range(min(k_len, N_SAMPLES - s0)):
                kt = k / SR
                # Pitch sweep 128 Hz -> 46 Hz
                kf = 46.0 + 86.0 * math.exp(-kt * 36.0)
                phase += TWO_PI * kf / SR
                kenv = math.exp(-kt * 13.5) * min(1.0, kt / 0.003)
                ksig = math.sin(phase) * 0.30 * kenv
                left[s0 + k] += ksig
                right[s0 + k] += ksig

        # Crisp off-beat brushed hat (on the "&" of each beat: +0.25s)
        ht = bt + 0.25
        hs0 = int(ht * SR)
        h_len = int(0.065 * SR)
        for h in range(min(h_len, N_SAMPLES - hs0)):
            ht_rel = h / SR
            henv = math.exp(-ht_rel * 62.0)
            noise = (rng.random() * 2.0 - 1.0) * 0.055 * henv
            left[hs0 + h] += noise * 0.85
            right[hs0 + h] += noise * 1.15

        # Alva-Noto micro-telemetry pulse on scene transitions & syncopated 16ths
        if beat % 4 in (1, 3):
            ct = bt + 0.375  # swung 16th
            cs0 = int(ct * SR)
            c_len = int(0.022 * SR)
            for c in range(min(c_len, N_SAMPLES - cs0)):
                ct_rel = c / SR
                cenv = math.exp(-ct_rel * 160.0)
                click = math.sin(TWO_PI * 2400.0 * ct_rel) * 0.045 * cenv
                left[cs0 + c] += click * (1.1 if beat % 2 == 0 else 0.6)
                right[cs0 + c] += click * (0.6 if beat % 2 == 0 else 1.1)

    # 4. Crystalline Inference Arpeggio (F minor pentatonic droplets with dotted-8th stereo echo)
    arp_notes = [72, 75, 77, 79, 84, 79, 77, 75, 72, 70, 72, 75, 79, 82, 84, 79]
    step_dur = 0.25  # 8th notes
    arp_L = [0.0] * N_SAMPLES
    arp_R = [0.0] * N_SAMPLES
    for step_idx in range(64):
        note = arp_notes[step_idx % len(arp_notes)]
        if step_idx % 8 in (3, 6):
            continue  # leave negative space ("留白")
        f = midi_to_hz(note)
        st0 = int(step_idx * step_dur * SR)
        n_len = int(0.42 * SR)
        pan_l = 0.75 if (step_idx % 2 == 0) else 0.35
        pan_r = 1.1 - pan_l
        for k in range(min(n_len, N_SAMPLES - st0)):
            kt = k / SR
            env = min(1.0, kt / 0.008) * math.exp(-kt * 8.5)
            bell = (
                math.sin(TWO_PI * f * kt)
                + 0.25 * math.sin(TWO_PI * f * 2.0 * kt) * math.exp(-kt * 16.0)
            ) * 0.068 * env
            arp_L[st0 + k] += bell * pan_l
            arp_R[st0 + k] += bell * pan_r

    # Dotted-eighth ping-pong tape delay (375ms)
    delay_samples = int(0.375 * SR)
    for i in range(delay_samples, N_SAMPLES):
        arp_L[i] += arp_R[i - delay_samples] * 0.42
        arp_R[i] += arp_L[i - delay_samples] * 0.38

    # 5. Subtle 33.3 RPM Vinyl Crackle & Warm Master Bus
    pcm = bytearray()
    lp_l, lp_r = 0.0, 0.0
    for i in range(N_SAMPLES):
        # Gentle vinyl air + occasional micro-dust pop
        air = (rng.random() * 2.0 - 1.0) * 0.0035
        if rng.random() < 0.00025:
            air += (rng.random() * 2.0 - 1.0) * 0.032

        # Seamless loop micro-fade (first & last 20ms)
        edge = 1.0
        if i < 880:
            edge = i / 880.0
        elif i > N_SAMPLES - 880:
            edge = (N_SAMPLES - i) / 880.0

        raw_l = (left[i] + arp_L[i] + air) * edge
        raw_r = (right[i] + arp_R[i] + air) * edge

        # Warm analog one-pole smoothing
        lp_l = 0.82 * raw_l + 0.18 * lp_l
        lp_r = 0.82 * raw_r + 0.18 * lp_r

        sl = int(max(-32767, min(32767, soft_clip(lp_l) * 32767)))
        sr_val = int(max(-32767, min(32767, soft_clip(lp_r) * 32767)))
        pcm.extend(struct.pack("<hh", sl, sr_val))

    out_path = "/tmp/tokyo_night_shift.wav"
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))
    print(f"Synthesized stereo score: {out_path} ({DURATION}s, {len(pcm)} bytes)")


if __name__ == "__main__":
    main()
