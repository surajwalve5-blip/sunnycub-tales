"""Pure-NumPy gentle copyright-free music-box / kalimba lullaby & sparkle SFX synthesizer."""
import wave
import numpy as np

SR = 44100


def note_freq(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def music_box_note(midi: int, dur: float, amp: float = 0.22) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = note_freq(midi)
    # Warm chime envelope
    env = np.exp(-t * 3.8) * (1.0 - np.exp(-t * 180.0))
    sig = (
        np.sin(2 * np.pi * f * t)
        + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 6.5)
        + 0.12 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 9.0)
    )
    return (sig * env * amp).astype(np.float32)


def warm_pad(midis, dur: float, amp: float = 0.05) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t, dtype=np.float32)
    for m in midis:
        f = note_freq(m)
        sig += np.sin(2 * np.pi * f * t)
    sig /= max(1, len(midis))
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.45
    return (sig * env * amp).astype(np.float32)


def synthesize_background_music(total_seconds: float, out_wav: str):
    """Cheerful, gentle kids storybook melody in C major (100% original & royalty-free)."""
    n_samples = int(SR * (total_seconds + 1.0))
    mix = np.zeros(n_samples, dtype=np.float32)

    # Playful 8-bar pentatonic C-major progression
    beat = 0.48
    melody = [
        # Bar 1-2 (C)
        (0, 72), (1, 76), (2, 79), (3, 76), (4, 81), (5, 79), (6, 76), (7, 74),
        # Bar 3-4 (Am / F)
        (8, 72), (9, 74), (10, 76), (11, 79), (12, 77), (13, 76), (14, 74), (15, 72),
        # Bar 5-6 (G / C)
        (16, 79), (17, 76), (18, 74), (19, 79), (20, 81), (21, 84), (22, 79), (23, 76),
        # Bar 7-8 (F -> G -> C)
        (24, 77), (25, 76), (26, 74), (27, 72), (28, 74), (29, 79), (30, 72),
    ]
    chords = [
        (0, [48, 55, 60, 64]),
        (8, [45, 52, 57, 60]),
        (16, [43, 50, 55, 59]),
        (24, [41, 48, 53, 57]),
    ]
    loop_len = 32 * beat
    num_loops = int(total_seconds / loop_len) + 2

    for lp in range(num_loops):
        base_t = lp * loop_len
        for b, midi in melody:
            start = int((base_t + b * beat) * SR)
            if start >= n_samples:
                continue
            tone = music_box_note(midi, 1.35, amp=0.14)
            end = min(n_samples, start + len(tone))
            mix[start:end] += tone[:end - start]
        for b, midis in chords:
            start = int((base_t + b * beat) * SR)
            if start >= n_samples:
                continue
            pad = warm_pad(midis, 8 * beat, amp=0.045)
            end = min(n_samples, start + len(pad))
            mix[start:end] += pad[:end - start]

    # Gentle fade in and fade out
    fade_in = min(n_samples, int(SR * 1.2))
    fade_out = min(n_samples, int(SR * 2.0))
    mix[:fade_in] *= np.linspace(0, 1, fade_in)
    target_end = min(n_samples, int(SR * total_seconds))
    mix = mix[:target_end]
    if fade_out < len(mix):
        mix[-fade_out:] *= np.linspace(1, 0, fade_out)

    # Soft normalize
    peak = np.max(np.abs(mix)) + 1e-6
    mix = mix / peak * 0.28
    pcm = (np.clip(mix, -1.0, 1.0) * 32767).astype(np.int16)

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return out_wav


def save_sparkle_chime(out_wav: str):
    """Ascending happy sparkle chime for scene transitions / intro."""
    dur = 1.2
    mix = np.zeros(int(SR * dur), dtype=np.float32)
    notes = [(0.00, 72), (0.09, 76), (0.18, 79), (0.27, 84), (0.36, 88)]
    for t0, m in notes:
        s = int(t0 * SR)
        tone = music_box_note(m, 0.85, amp=0.22)
        e = min(len(mix), s + len(tone))
        mix[s:e] += tone[:e - s]
    pcm = (np.clip(mix, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return out_wav
