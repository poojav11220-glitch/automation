#!/usr/bin/env python3
import os
import subprocess
import json
import time
from pathlib import Path

class AVBatchProcessor:
    def __init__(self, input_dir, output_dir):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = []

    def create_quality_ladder(self, input_file):
        """Create adaptive bitrate ladder"""
        quality_profiles = [
            {'name': '240p', 'resolution': '426x240', 'bitrate': '400k'},
            {'name': '360p', 'resolution': '640x360', 'bitrate': '800k'},
            {'name': '480p', 'resolution': '854x480', 'bitrate': '1200k'},
            {'name': '720p', 'resolution': '1280x720', 'bitrate': '2500k'},
            {'name': '1080p', 'resolution': '1920x1080', 'bitrate': '5000k'},
        ]

        results = []
        for profile in quality_profiles:
            output_file = self.output_dir / f"{input_file.stem}_{profile['name']}.mp4"
            cmd = [
                'ffmpeg', '-i', str(input_file),
                '-vf', f"scale={profile['resolution']}",
                '-c:v', 'libx264', '-preset', 'fast',
                '-b:v', profile['bitrate'],
                '-c:a', 'aac', '-b:a', '128k',
                '-y', str(output_file)
            ]
            start_time = time.time()
            subprocess.run(cmd, check=True, capture_output=True)
            processing_time = time.time() - start_time
            results.append({
                'profile': profile['name'],
                'file_path': str(output_file),
                'processing_time': processing_time,
                'file_size': output_file.stat().st_size,
                'success': True
            })
        return results

    def calculate_quality_metrics(self, reference_file, test_file):
        """Calculate PSNR metrics"""
        metrics = {}

        psnr_cmd = [
            'ffmpeg', '-i', str(reference_file), '-i', str(test_file),
            '-lavfi', 'psnr', '-f', 'null', '-'
        ]
        result = subprocess.run(psnr_cmd, capture_output=True, text=True)

        for line in result.stderr.split('\n'):
            if "average:" in line:
                psnr_value = line.split("average:")[1].split()[0]
                metrics['psnr'] = float(psnr_value)
                break

        return metrics


