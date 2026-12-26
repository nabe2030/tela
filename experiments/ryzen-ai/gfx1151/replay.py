"""One seed-42 render. SPDX-License-Identifier: BUSL-1.1. See LICENSE."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

KIT = Path(__file__).resolve().parent
DIT = 'minimax_h3_fl2va_pruned_int8_convrot.safetensors'
TEXT = 'qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors'
LORA = 'minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors'
WEIGHTS = {
    DIT: 'diffusion_models', TEXT: 'text_encoders', LORA: 'loras',
    'minimax_h3_audio_vae_fp32.safetensors': 'vae',
    'minimax_h3_video_vae_int8_convrot.safetensors': 'vae',
}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_weights(root):
    expected = {n: h for h, n in (line.split() for line in
                (KIT.parent / 'weights.sha256').read_text().splitlines())}
    if expected.keys() != WEIGHTS.keys():
        raise SystemExit('Unexpected weights manifest')
    for name, folder in WEIGHTS.items():
        path = root / folder / name
        if digest(path) != expected[name]:
            raise SystemExit(f'Weight mismatch: {name}')
        print('Verified', name)


def command(root, out, auto):
    cmd = ['build-gfx1151/tela', 'render', '--models', str(root), '--offline',
           '--checkpoint', DIT, '--text-encoder', TEXT, '--encode-cache', 'off',
           '--lora', 'none', '--lora', LORA + ':1.0:fold', '--quant', 'dit=int8']
    if not auto:
        cmd += ['--cuda-graph', 'off']
    return cmd + [
        '--spark', 'off', '--quant', 'text=nvfp4a8', '--quant', 'vae-video-dec=int8',
        '--prompt', 'A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.',
        '--seed', '42', '--size', '864x480', '--frames', '56', '--audio', 'generate',
        '--sampler', 'euler', '--shift', '6/3', '--cfg', '1.0', '--knots',
        '1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0',
        '-o', str(out / 'video.mp4')]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('models', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--cache', required=True, type=Path)
    p.add_argument('--graph-auto', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    out = a.output.resolve()
    cmd = command(a.models.resolve(), out, a.graph_auto)
    if a.dry_run:
        print(json.dumps(cmd))
        return
    check_weights(a.models)
    out.mkdir(parents=True, exist_ok=False)
    cache = a.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    (out / 'command.json').write_text(json.dumps(cmd, indent=2))
    with (out / 'run.log').open('x') as log:
        start = time.monotonic()
        subprocess.run(cmd, check=True, env=dict(os.environ, TELA_CACHE=str(cache)),
                       stdout=log, stderr=subprocess.STDOUT, timeout=600)
        elapsed = time.monotonic() - start
    video = out / 'video.mp4'
    tracks = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', video]))['streams']
    v, = [t for t in tracks if t['codec_type'] == 'video']
    audio, = [t for t in tracks if t['codec_type'] == 'audio']
    if (v['width'], v['height'], v['nb_frames'], v['avg_frame_rate'],
            audio['channels'], audio['sample_rate']) != (864, 480, '56', '24/1', 2, '32000'):
        raise SystemExit('Unexpected output format')
    hashes = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-i', video,
        '-map', '0:v:0', '-map', '0:a:0', '-af', 'atrim=end_sample=74400',
        '-f', 'streamhash', '-hash', 'sha256', '-'], text=True)
    result = dict(wall_s=elapsed, sha256=digest(video), streamhash=hashes,
                  audio_s=audio.get('duration'), cache=str(cache))
    (out / 'result.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
