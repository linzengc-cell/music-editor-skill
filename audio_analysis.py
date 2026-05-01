#!/usr/bin/env python3
"""
音频分析工具
分析音频文件的属性：时长、采样率、声道、音量、节拍等
"""

import sys
import os
import numpy as np
import librosa
import librosa.display
from pydub import AudioSegment


def analyze_audio(input_file, output_report=None, detailed=False):
    """
    分析音频文件

    参数:
        input_file: 输入音频文件路径
        output_report: 输出报告文件路径（可选）
        detailed: 是否生成详细分析（包括节拍、频谱等）
    """
    try:
        print(f"📥 正在分析音频文件: {input_file}")
        print()
        
        # 使用 pydub 获取基本信息
        audio = AudioSegment.from_file(input_file)
        
        # 基本属性
        duration_ms = len(audio)
        duration_sec = duration_ms / 1000
        channels = audio.channels
        sample_width = audio.sample_width
        frame_rate = audio.frame_rate
        frame_count = audio.frame_count()
        max_amplitude = audio.max
        rms = audio.RMS()
        
        # 计算音量（dB）
        if rms > 0:
            rms_db = 20 * np.log10(rms / 32768.0)  # 16-bit 参考
        else:
            rms_db = -np.inf
        
        # 文件大小
        file_size = os.path.getsize(input_file)
        
        # 打印基本报告
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append(f"音频分析报告: {os.path.basename(input_file)}")
        report_lines.append("=" * 60)
        report_lines.append("")
        report_lines.append("📊 基本属性:")
        report_lines.append(f"  文件大小: {format_file_size(file_size)}")
        report_lines.append(f"  时长: {format_time(duration_ms)} ({duration_sec:.3f} 秒)")
        report_lines.append(f"  声道数: {channels} ({'单声道' if channels == 1 else '立体声'})")
        report_lines.append(f"  采样率: {frame_rate} Hz")
        report_lines.append(f"  采样位宽: {sample_width * 8} bit")
        report_lines.append(f"  采样点数: {frame_count:,}")
        report_lines.append(f"  最大振幅: {max_amplitude} ({20*np.log10(max_amplitude/32768.0):.1f} dB)")
        report_lines.append(f"  RMS 音量: {rms:.1f} ({rms_db:.1f} dB)")
        report_lines.append("")
        
        print("\n".join(report_lines))
        
        # 详细分析
        if detailed:
            print("🔍 正在加载音频进行详细分析...")
            
            # 使用 librosa 进行更详细的分析
            y, sr = librosa.load(input_file, sr=None)
            
            detailed_lines = []
            detailed_lines.append("🎵 音频特征分析:")
            
            # 节拍检测
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            detailed_lines.append(f"  预估速度 (BPM): {tempo:.1f}")
            
            # 音高检测
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            max_pitch_idx = np.argmax(np.max(magnitudes, axis=1))
            if max_pitch_idx > 0:
                max_pitch = librosa.hz_to_midi(librosa.midi_to_hz(max_pitch_idx))
                detailed_lines.append(f"  主要音高: {librosa.hz_to_note(librosa.midi_to_hz(max_pitch_idx))}")
            
            # 频谱质心
            spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            detailed_lines.append(f"  频谱质心 (平均): {np.mean(spectral_centroids):.1f} Hz")
            
            # 过零率（噪声指标）
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            detailed_lines.append(f"  过零率 (平均): {np.mean(zcr):.4f}")
            
            # 频谱带宽
            bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
            detailed_lines.append(f"  频谱带宽 (平均): {np.mean(bandwidth):.1f} Hz")
            
            detailed_lines.append("")
            print("\n".join(detailed_lines))
            report_lines.extend(detailed_lines)
        
        report_lines.append("=" * 60)
        
        # 保存报告
        if output_report:
            os.makedirs(os.path.dirname(os.path.abspath(output_report)), exist_ok=True)
            with open(output_report, 'w', encoding='utf-8') as f:
                f.write("\n".join(report_lines))
            print(f"\n✅ 分析报告已保存到: {output_report}")
        
        print(f"\n✅ 分析完成!")
        return True
        
    except FileNotFoundError:
        print(f"❌ 错误: 找不到输入文件 '{input_file}'")
        return False
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def format_time(ms):
    """格式化毫秒为 MM:SS.mmm"""
    seconds = ms / 1000
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes:02d}:{secs:06.3f}"


def format_file_size(size_bytes):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python audio_analysis.py <输入文件> [选项]")
        print()
        print("选项:")
        print("  --output <file>     保存分析报告到文件")
        print("  --detailed          生成详细分析（节拍、音高等）")
        print()
        print("示例:")
        print("  python audio_analysis.py input.mp3")
        print("  python audio_analysis.py input.mp3 --detailed")
        print("  python audio_analysis.py input.mp3 --output report.txt --detailed")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_report = None
    detailed = False
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_report = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--detailed':
            detailed = True
            i += 1
        else:
            i += 1
    
    analyze_audio(input_file, output_report, detailed)


if __name__ == "__main__":
    main()
