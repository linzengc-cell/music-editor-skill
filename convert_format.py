#!/usr/bin/env python3
"""
音频格式转换工具 - 在不同音频格式之间转换
支持 MP3, WAV, FLAC, M4A, OGG, AAC, WMA, AIFF 等格式
"""

import sys
import os
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError


def convert_format(input_file, output_file, bitrate=None, sample_rate=None, channels=None):
    """
    转换音频格式

    参数:
        input_file: 输入音频文件路径
        output_file: 输出音频文件路径
        bitrate: 比特率 (如 '192k', '320k')，默认 None (保持原样)
        sample_rate: 采样率 (如 44100, 48000)，默认 None (保持原样)
        channels: 声道数 (1=单声道, 2=立体声)，默认 None (保持原样)
    """
    try:
        print(f"📥 正在加载音频文件: {input_file}")
        
        # 加载音频文件
        audio = AudioSegment.from_file(input_file)
        
        original_duration = len(audio) / 1000
        original_channels = audio.channels
        original_sample_rate = audio.frame_rate
        
        print(f"   原始信息:")
        print(f"     时长: {original_duration:.2f} 秒")
        print(f"     声道: {original_channels}")
        print(f"     采样率: {original_sample_rate} Hz")
        
        # 应用采样率转换
        if sample_rate and sample_rate != audio.frame_rate:
            print(f"   转换采样率: {audio.frame_rate} -> {sample_rate}")
            audio = audio.set_frame_rate(sample_rate)
        
        # 应用声道转换
        if channels is not None:
            if channels == 1 and audio.channels != 1:
                print(f"   转换声道: {audio.channels} -> 单声道")
                audio = audio.set_channels(1)
            elif channels == 2 and audio.channels != 2:
                print(f"   转换声道: {audio.channels} -> 立体声")
                audio = audio.set_channels(2)
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # 获取输出格式
        output_format = get_format_from_filename(output_file)
        
        # 准备导出参数
        export_params = {}
        if bitrate:
            export_params['bitrate'] = bitrate
        
        # 导出音频
        print(f"\n💾 正在导出为 {output_format.upper()} 格式...")
        audio.export(output_file, format=output_format, **export_params)
        
        new_duration = len(audio) / 1000
        
        print(f"\n✅ 格式转换成功!")
        print(f"   输入: {input_file}")
        print(f"   输出: {output_file}")
        print(f"   输出格式: {output_format.upper()}")
        print(f"   输出时长: {new_duration:.2f} 秒")
        if bitrate:
            print(f"   比特率: {bitrate}")
        if sample_rate:
            print(f"   采样率: {audio.frame_rate} Hz")
        if channels is not None:
            print(f"   声道: {'单声道' if audio.channels == 1 else '立体声'}")
        
        return True
        
    except CouldntDecodeError:
        print(f"❌ 错误: 无法解码音频文件 '{input_file}'")
        return False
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
        '.m4a': 'mp4',
        '.ogg': 'ogg',
        '.aac': 'aac',
        '.wma': 'asf',
        '.aiff': 'aiff',
        '.aif': 'aiff',
        '.mp4': 'mp4',
    }
    return format_map.get(ext, 'mp3')


def main():
    if len(sys.argv) < 3:
        print("用法:")
        print("  python convert_format.py <输入文件> <输出文件> [选项]")
        print()
        print("选项:")
        print("  --bitrate <rate>    设置比特率 (如 128k, 192k, 320k)")
        print("  --sample-rate <rate> 设置采样率 (如 44100, 48000)")
        print("  --channels <num>    设置声道数 (1=单声道, 2=立体声)")
        print()
        print("示例:")
        print("  python convert_format.py input.wav output.mp3")
        print("  python convert_format.py input.flac output.mp3 --bitrate 320k")
        print("  python convert_format.py input.mp3 output.wav --sample-rate 48000")
        print("  python convert_format.py input.mp3 output_mono.mp3 --channels 1")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    bitrate = None
    sample_rate = None
    channels = None
    
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--bitrate' and i + 1 < len(sys.argv):
            bitrate = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--sample-rate' and i + 1 < len(sys.argv):
            sample_rate = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--channels' and i + 1 < len(sys.argv):
            channels = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    convert_format(input_file, output_file, bitrate, sample_rate, channels)


if __name__ == "__main__":
    main()
