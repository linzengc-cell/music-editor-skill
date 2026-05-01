#!/usr/bin/env python3
"""
音频速度和音调调整工具
支持独立或同时调整速度和音调
需要安装: pip install librosa soundfile numpy
"""

import sys
import os
import librosa
import soundfile as sf
import numpy as np
import tempfile
import subprocess


def adjust_tempo(input_file, output_file, tempo_factor=None, pitch_factor=None, 
                 tempo_change=None, pitch_change=None):
    """
    调整音频的速度和音调

    参数:
        input_file: 输入音频文件路径
        output_file: 输出音频文件路径
        tempo_factor: 速度因子 (1.0=原速, 0.5=一半速度, 2.0=两倍速度)
        pitch_factor: 音调因子 (1.0=原调, 0.5=低八度, 2.0=高八度)
        tempo_change: 速度变化百分比 (+20表示加快20%, -30表示减慢30%)
        pitch_change: 音调变化 (半音数, +12=升高八度, -12=降低八度)
    """
    try:
        print(f"📥 正在加载音频文件: {input_file}")
        
        # 加载音频
        y, sr = librosa.load(input_file, sr=None)
        original_duration = len(y) / sr
        
        print(f"   原始信息:")
        print(f"     时长: {original_duration:.2f} 秒")
        print(f"     采样率: {sr} Hz")
        
        # 计算速度因子
        if tempo_change is not None:
            tempo_factor = 1.0 + tempo_change / 100.0
        
        # 计算音调因子
        if pitch_change is not None:
            pitch_factor = 2.0 ** (pitch_change / 12.0)
        
        # 应用速度调整（使用 librosa 的 time stretching）
        if tempo_factor is not None and tempo_factor != 1.0:
            print(f"   调整速度: {tempo_factor:.2f}x ({(tempo_factor-1)*100:+.1f}%)")
            y = librosa.effects.time_stretch(y, rate=tempo_factor)
        
        # 应用音调调整（使用 librosa 的 pitch shifting）
        if pitch_factor is not None and pitch_factor != 1.0:
            n_steps = 12.0 * np.log2(pitch_factor)
            print(f"   调整音调: {n_steps:.1f} 半音 ({pitch_factor:.2f}x)")
            y = librosa.effects.pitch_shift(y, sr=sr, n_steps=n_steps)
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # 保存音频
        output_format = get_format_from_filename(output_file)
        
        if output_format == 'mp3':
            # MP3 需要特殊处理（soundfile 不直接支持）
            temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_wav.close()
            sf.write(temp_wav.name, y, sr)
            
            # 使用 ffmpeg 转换为 MP3（如果可用）
            try:
                subprocess.run([
                    'ffmpeg', '-i', temp_wav.name, '-b:a', '192k', 
                    output_file, '-y'
                ], capture_output=True, check=True)
                print(f"   使用 ffmpeg 转换为 MP3")
            except (subprocess.CalledProcessError, FileNotFoundError):
                # 如果没有 ffmpeg，保存为 WAV
                output_file = output_file.replace('.mp3', '.wav')
                print(f"   ⚠️  ffmpeg 不可用，保存为 WAV 格式: {output_file}")
                sf.write(output_file, y, sr)
            
            os.unlink(temp_wav.name)
        else:
            # 直接保存
            sf.write(output_file, y, sr)
        
        new_duration = len(y) / sr
        
        print(f"\n✅ 调整成功!")
        print(f"   输入: {input_file}")
        print(f"   输出: {output_file}")
        print(f"   输出时长: {new_duration:.2f} 秒")
        if tempo_factor:
            print(f"   速度因子: {tempo_factor:.2f}x")
        if pitch_factor:
            print(f"   音调因子: {pitch_factor:.2f}x")
        
        return True
        
    except FileNotFoundError:
        print(f"❌ 错误: 找不到输入文件 '{input_file}'")
        return False
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def get_format_from_filename(filename):
    """从文件名获取音频格式"""
    ext = os.path.splitext(filename)[1].lower()
    format_map = {
        '.mp3': 'mp3',
        '.wav': 'wav',
        '.flac': 'flac',
        '.m4a': 'm4a',
        '.ogg': 'ogg',
    }
    return format_map.get(ext, 'wav')


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python adjust_tempo_pitch.py <输入文件> <输出文件> [选项]")
        print()
        print("速度调整选项 (互斥):")
        print("  --tempo <factor>     速度因子 (0.5=一半, 1.0=原速, 2.0=两倍)")
        print("  --tempo-change <pct>  速度变化百分比 (+20=加快20%, -30=减慢30%)")
        print()
        print("音调调整选项 (互斥):")
        print("  --pitch <factor>     音调因子 (0.5=低八度, 1.0=原调, 2.0=高八度)")
        print("  --pitch-change <st>  音调变化 (半音数, +12=高八度, -12=低八度)")
        print()
        print("示例:")
        print("  python adjust_tempo_pitch.py input.mp3 output.mp3 --tempo 1.5")
        print("  python adjust_tempo_pitch.py input.mp3 output.mp3 --tempo-change 50")
        print("  python adjust_tempo_pitch.py input.mp3 output.mp3 --pitch 1.5")
        print("  python adjust_tempo_pitch.py input.mp3 output.mp3 --pitch-change 5")
        print("  python adjust_tempo_pitch.py input.mp3 output.mp3 --tempo 1.2 --pitch 1.0")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    tempo_factor = None
    pitch_factor = None
    tempo_change = None
    pitch_change = None
    
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--tempo' and i + 1 < len(sys.argv):
            tempo_factor = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--tempo-change' and i + 1 < len(sys.argv):
            tempo_change = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--pitch' and i + 1 < len(sys.argv):
            pitch_factor = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--pitch-change' and i + 1 < len(sys.argv):
            pitch_change = float(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    adjust_tempo(input_file, output_file, tempo_factor, pitch_factor, 
                 tempo_change, pitch_change)


if __name__ == "__main__":
    main()
