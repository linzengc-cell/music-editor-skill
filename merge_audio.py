#!/usr/bin/env python3
"""
音频合并工具 - 将多个音频文件合并为一个
支持多种音频格式，可设置交叉淡入淡出效果
"""

import sys
import os
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError


def merge_audio(input_files, output_file, crossfade_ms=0, method='sequential'):
    """
    合并多个音频文件

    参数:
        input_files: 输入音频文件路径列表
        output_file: 输出音频文件路径
        crossfade_ms: 交叉淡入淡出时长（毫秒），默认 0
        method: 合并方法 'sequential'(顺序) 或 'overlay'(叠加)
    """
    try:
        if not input_files:
            print("❌ 错误: 没有指定输入文件")
            return False
        
        print(f"📥 正在加载 {len(input_files)} 个音频文件...")
        
        # 加载所有音频文件
        audio_segments = []
        for i, file_path in enumerate(input_files, 1):
            if not os.path.exists(file_path):
                print(f"⚠️  警告: 文件不存在 '{file_path}'，已跳过")
                continue
            try:
                audio = AudioSegment.from_file(file_path)
                audio_segments.append(audio)
                duration_sec = len(audio) / 1000
                print(f"   [{i}] {os.path.basename(file_path)} - 时长: {duration_sec:.2f}秒")
            except CouldntDecodeError:
                print(f"   [{i}] ❌ 无法解码 '{file_path}'，已跳过")
                continue
        
        if not audio_segments:
            print("❌ 错误: 没有成功加载任何音频文件")
            return False
        
        # 合并音频
        print(f"\n🔄 正在合并音频 (方法: {method})...")
        
        if method == 'overlay':
            # 叠加合并（所有音轨同时播放）
            max_length = max(len(seg) for seg in audio_segments)
            # 将所有片段延长到最大长度
            padded_segments = [seg + AudioSegment.silent(duration=max_length - len(seg)) 
                              for seg in audio_segments]
            merged = padded_segments[0]
            for seg in padded_segments[1:]:
                merged = merged.overlay(seg)
        else:
            # 顺序合并
            merged = audio_segments[0]
            for seg in audio_segments[1:]:
                if crossfade_ms > 0 and len(merged) > 0 and len(seg) > 0:
                    merged = merged.append(seg, crossfade=crossfade_ms)
                else:
                    merged = merged + seg
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # 导出音频
        output_format = get_format_from_filename(output_file)
        merged.export(output_file, format=output_format)
        
        total_duration = len(merged) / 1000
        print(f"\n✅ 音频合并成功!")
        print(f"   输出: {output_file}")
        print(f"   总时长: {total_duration:.2f} 秒")
        print(f"   合并的文件数: {len(audio_segments)}")
        if crossfade_ms > 0:
            print(f"   交叉淡入淡出: {crossfade_ms}ms")
        
        return True
        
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
        '.mp4': 'mp4',
    }
    return format_map.get(ext, 'mp3')


def main():
    if len(sys.argv) < 3:
        print("用法:")
        print("  python merge_audio.py <输出文件> <输入文件1> [输入文件2] ...")
        print()
        print("选项:")
        print("  --crossfade <ms>   设置交叉淡入淡出时长（毫秒）")
        print("  --method <method>   合并方法: sequential(顺序) 或 overlay(叠加)")
        print()
        print("示例:")
        print("  python merge_audio.py output.mp3 part1.mp3 part2.mp3 part3.mp3")
        print("  python merge_audio.py output.mp3 part1.mp3 part2.mp3 --crossfade 1000")
        print("  python merge_audio.py output.mp3 track1.mp3 track2.mp3 --method overlay")
        sys.exit(1)
    
    output_file = sys.argv[1]
    input_files = []
    crossfade_ms = 0
    method = 'sequential'
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--crossfade' and i + 1 < len(sys.argv):
            crossfade_ms = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--method' and i + 1 < len(sys.argv):
            method = sys.argv[i + 1]
            i += 2
        else:
            input_files.append(sys.argv[i])
            i += 1
    
    merge_audio(input_files, output_file, crossfade_ms, method)


if __name__ == "__main__":
    main()
