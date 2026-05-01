#!/usr/bin/env python3
"""
音频剪辑工具 - 裁剪/提取音频的指定部分
支持多种音频格式: MP3, WAV, FLAC, M4A, OGG, AAC 等
"""

import sys
import os
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError


def trim_audio(input_file, output_file, start_time, end_time, fade_in=0, fade_out=0):
    """
    裁剪音频文件

    参数:
        input_file: 输入音频文件路径
        output_file: 输出音频文件路径
        start_time: 开始时间（毫秒）或格式 "MM:SS" 或 "HH:MM:SS"
        end_time: 结束时间（毫秒）或格式 "MM:SS" 或 "HH:MM:SS"
        fade_in: 淡入时长（毫秒），默认 0
        fade_out: 淡出时长（毫秒），默认 0
    """
    try:
        # 加载音频文件
        audio = AudioSegment.from_file(input_file)
        
        # 解析时间格式
        start_ms = parse_time_to_ms(start_time)
        end_ms = parse_time_to_ms(end_time) if end_time else len(audio)
        
        # 验证时间范围
        if start_ms < 0:
            start_ms = 0
        if end_ms > len(audio):
            end_ms = len(audio)
        if start_ms >= end_ms:
            raise ValueError(f"开始时间 ({start_ms}ms) 必须小于结束时间 ({end_ms}ms)")
        
        # 裁剪音频
        trimmed = audio[start_ms:end_ms]
        
        # 应用淡入淡出效果
        if fade_in > 0:
            trimmed = trimmed.fade_in(fade_in)
        if fade_out > 0:
            trimmed = trimmed.fade_out(fade_out)
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # 导出音频
        output_format = get_format_from_filename(output_file)
        trimmed.export(output_file, format=output_format)
        
        duration_sec = (end_ms - start_ms) / 1000
        print(f"✅ 音频裁剪成功!")
        print(f"   输入: {input_file}")
        print(f"   输出: {output_file}")
        print(f"   时间段: {format_ms(start_ms)} - {format_ms(end_ms)}")
        print(f"   时长: {duration_sec:.2f} 秒")
        
        return True
        
    except CouldntDecodeError:
        print(f"❌ 错误: 无法解码音频文件 '{input_file}'")
        print("   请确保文件是支持的音频格式 (MP3, WAV, FLAC, M4A, OGG 等)")
        return False
    except FileNotFoundError:
        print(f"❌ 错误: 找不到输入文件 '{input_file}'")
        return False
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False


def parse_time_to_ms(time_val):
    """将时间字符串或数字转换为毫秒"""
    if time_val is None:
        return None
    
    # 如果是数字，直接返回
    if isinstance(time_val, (int, float)):
        return int(time_val)
    
    # 如果是字符串，解析时间格式
    time_str = str(time_val).strip()
    
    # 格式: "MM:SS" 或 "HH:MM:SS" 或 "SS.sss"
    parts = time_str.split(':')
    
    if len(parts) == 1:
        # 秒数，可能带小数
        return int(float(parts[0]) * 1000)
    elif len(parts) == 2:
        # MM:SS
        minutes = int(parts[0])
        seconds = float(parts[1])
        return int((minutes * 60 + seconds) * 1000)
    elif len(parts) == 3:
        # HH:MM:SS
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return int((hours * 3600 + minutes * 60 + seconds) * 1000)
    else:
        raise ValueError(f"无法解析时间格式: {time_str}")


def format_ms(ms):
    """将毫秒转换为 MM:SS 格式"""
    seconds = ms / 1000
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes:02d}:{secs:05.2f}"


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
        '.mp4': 'mp4',
    }
    return format_map.get(ext, 'mp3')


def main():
    if len(sys.argv) < 4:
        print("用法:")
        print("  python trim_audio.py <输入文件> <输出文件> <开始时间> [结束时间] [淡入ms] [淡出ms]")
        print()
        print("时间格式:")
        print("  毫秒(数字) 或 'MM:SS' 或 'HH:MM:SS'")
        print()
        print("示例:")
        print("  python trim_audio.py input.mp3 output.mp3 30 90")
        print("  python trim_audio.py input.mp3 output.mp3 01:30 02:45")
        print("  python trim_audio.py input.mp3 output.mp3 0 60 500 500")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    start_time = sys.argv[3]
    end_time = sys.argv[4] if len(sys.argv) > 4 else None
    fade_in = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    fade_out = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    
    trim_audio(input_file, output_file, start_time, end_time, fade_in, fade_out)


if __name__ == "__main__":
    main()
