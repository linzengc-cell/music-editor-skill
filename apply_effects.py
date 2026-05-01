#!/usr/bin/env python3
"""
音频效果处理工具
支持淡入淡出、音量调整、反转、声道操作、混响等效果
"""

import sys
import os
from pydub import AudioSegment
from pydub.effects import normalize, compress_dynamic_range
from pydub.exceptions import CouldntDecodeError


def apply_effects(input_file, output_file, **kwargs):
    """
    应用各种音频效果

    参数:
        input_file: 输入音频文件路径
        output_file: 输出音频文件路径
        **kwargs: 效果参数
            fade_in: 淡入时长（毫秒）
            fade_out: 淡出时长（毫秒）
            volume_change: 音量变化（dB，正数增大，负数减小）
            normalize: 是否标准化 (True/False)
            reverse: 是否反转 (True/False)
            mono: 是否转换为单声道 (True/False)
            stereo: 是否转换为立体声 (True/False)
            loop: 循环次数 (整数，1表示不循环，2表示重复一次)
    """
    try:
        print(f"📥 正在加载音频文件: {input_file}")
        
        # 加载音频文件
        audio = AudioSegment.from_file(input_file)
        
        original_duration = len(audio) / 1000
        print(f"   原始时长: {original_duration:.2f} 秒")
        print(f"   原始声道: {audio.channels}")
        
        # 应用效果
        effects_applied = []
        
        # 淡入
        if 'fade_in' in kwargs and kwargs['fade_in'] > 0:
            fade_in_ms = kwargs['fade_in']
            audio = audio.fade_in(fade_in_ms)
            effects_applied.append(f"淡入 {fade_in_ms}ms")
            print(f"   应用淡入: {fade_in_ms}ms")
        
        # 淡出
        if 'fade_out' in kwargs and kwargs['fade_out'] > 0:
            fade_out_ms = kwargs['fade_out']
            audio = audio.fade_out(fade_out_ms)
            effects_applied.append(f"淡出 {fade_out_ms}ms")
            print(f"   应用淡出: {fade_out_ms}ms")
        
        # 音量调整
        if 'volume_change' in kwargs and kwargs['volume_change'] != 0:
            volume_db = kwargs['volume_change']
            audio = audio + volume_db
            effects_applied.append(f"音量 {volume_db:+.1f}dB")
            print(f"   调整音量: {volume_db:+.1f}dB")
        
        # 标准化
        if kwargs.get('normalize', False):
            audio = normalize(audio)
            effects_applied.append("标准化")
            print(f"   应用标准化")
        
        # 反转
        if kwargs.get('reverse', False):
            audio = audio.reverse()
            effects_applied.append("反转")
            print(f"   应用反转")
        
        # 声道转换
        if kwargs.get('mono', False) and audio.channels != 1:
            audio = audio.set_channels(1)
            effects_applied.append("转单声道")
            print(f"   转换为单声道")
        elif kwargs.get('stereo', False) and audio.channels != 2:
            audio = audio.set_channels(2)
            effects_applied.append("转立体声")
            print(f"   转换为立体声")
        
        # 循环
        if 'loop' in kwargs and kwargs['loop'] > 1:
            loop_count = kwargs['loop']
            audio = audio * loop_count
            effects_applied.append(f"循环 {loop_count} 次")
            print(f"   循环 {loop_count} 次")
        
        if not effects_applied:
            print(f"   ⚠️  没有应用任何效果")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # 导出音频
        output_format = get_format_from_filename(output_file)
        audio.export(output_file, format=output_format)
        
        new_duration = len(audio) / 1000
        
        print(f"\n✅ 效果处理成功!")
        print(f"   输入: {input_file}")
        print(f"   输出: {output_file}")
        print(f"   输出时长: {new_duration:.2f} 秒")
        print(f"   应用的效果: {', '.join(effects_applied)}")
        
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
    }
    return format_map.get(ext, 'mp3')


def main():
    if len(sys.argv) < 3:
        print("用法:")
        print("  python apply_effects.py <输入文件> <输出文件> [选项]")
        print()
        print("效果选项:")
        print("  --fade-in <ms>      淡入时长（毫秒）")
        print("  --fade-out <ms>      淡出时长（毫秒）")
        print("  --volume <dB>        音量调整（dB，如 +5 或 -5）")
        print("  --normalize          标准化音量")
        print("  --reverse            反转音频")
        print("  --mono               转换为单声道")
        print("  --stereo             转换为立体声")
        print("  --loop <count>       循环次数")
        print()
        print("示例:")
        print("  python apply_effects.py input.mp3 output.mp3 --fade-in 1000 --fade-out 1000")
        print("  python apply_effects.py input.mp3 output.mp3 --volume +5")
        print("  python apply_effects.py input.mp3 output.mp3 --normalize --reverse")
        print("  python apply_effects.py input.mp3 output.mp3 --loop 3")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    kwargs = {}
    
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--fade-in' and i + 1 < len(sys.argv):
            kwargs['fade_in'] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--fade-out' and i + 1 < len(sys.argv):
            kwargs['fade_out'] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--volume' and i + 1 < len(sys.argv):
            kwargs['volume_change'] = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--normalize':
            kwargs['normalize'] = True
            i += 1
        elif sys.argv[i] == '--reverse':
            kwargs['reverse'] = True
            i += 1
        elif sys.argv[i] == '--mono':
            kwargs['mono'] = True
            i += 1
        elif sys.argv[i] == '--stereo':
            kwargs['stereo'] = True
            i += 1
        elif sys.argv[i] == '--loop' and i + 1 < len(sys.argv):
            kwargs['loop'] = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    apply_effects(input_file, output_file, **kwargs)


if __name__ == "__main__":
    main()
