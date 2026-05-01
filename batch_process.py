#!/usr/bin/env python3
"""
批量音频处理工具
对指定目录下的所有音频文件应用相同的处理操作
"""

import sys
import os
import glob
from pathlib import Path


def batch_process(input_dir, output_dir, operation, **kwargs):
    """
    批量处理音频文件

    参数:
        input_dir: 输入目录
        output_dir: 输出目录
        operation: 操作类型 ('trim', 'convert', 'effects', 'normalize')
        **kwargs: 操作参数
    """
    try:
        # 支持的音频格式
        audio_extensions = ['.mp3', '.wav', '.flac', '.m4a', '.ogg', '.aac', '.wma', '.aiff']
        
        # 查找所有音频文件
        input_files = []
        for ext in audio_extensions:
            input_files.extend(glob.glob(os.path.join(input_dir, f'*{ext}')))
            input_files.extend(glob.glob(os.path.join(input_dir, f'*{ext.upper()}')))
        
        if not input_files:
            print(f"❌ 错误: 在 '{input_dir}' 中没有找到音频文件")
            return False
        
        print(f"📁 批量处理目录: {input_dir}")
        print(f"📁 输出到目录: {output_dir}")
        print(f"🔧 操作类型: {operation}")
        print(f"📊 找到 {len(input_files)} 个音频文件")
        print()
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 处理每个文件
        success_count = 0
        fail_count = 0
        
        for i, input_file in enumerate(input_files, 1):
            filename = os.path.basename(input_file)
            name, ext = os.path.splitext(filename)
            
            print(f"[{i}/{len(input_files)}] 处理: {filename}")
            
            # 根据操作类型确定输出文件扩展名
            if operation == 'convert' and 'format' in kwargs:
                new_ext = f".{kwargs['format']}"
            else:
                new_ext = ext
            
            output_file = os.path.join(output_dir, name + new_ext)
            
            # 根据操作类型调用相应的处理脚本
            try:
                if operation == 'trim':
                    success = batch_trim(input_file, output_file, kwargs)
                elif operation == 'convert':
                    success = batch_convert(input_file, output_file, kwargs)
                elif operation == 'effects':
                    success = batch_effects(input_file, output_file, kwargs)
                elif operation == 'normalize':
                    success = batch_normalize(input_file, output_file, kwargs)
                else:
                    print(f"   ❌ 未知操作: {operation}")
                    success = False
                
                if success:
                    success_count += 1
                    print(f"   ✅ 成功")
                else:
                    fail_count += 1
                    print(f"   ❌ 失败")
                    
            except Exception as e:
                fail_count += 1
                print(f"   ❌ 错误: {str(e)}")
            
            print()
        
        print(f"📊 批量处理完成!")
        print(f"   成功: {success_count} 个文件")
        print(f"   失败: {fail_count} 个文件")
        
        return success_count > 0
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def batch_trim(input_file, output_file, kwargs):
    """批量裁剪"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    trim_script = os.path.join(script_dir, 'trim_audio.py')
    
    start = kwargs.get('start', 0)
    end = kwargs.get('end', 'end')
    fade_in = kwargs.get('fade_in', 0)
    fade_out = kwargs.get('fade_out', 0)
    
    cmd = f'python "{trim_script}" "{input_file}" "{output_file}" {start} {end} {fade_in} {fade_out}'
    return run_script(cmd)


def batch_convert(input_file, output_file, kwargs):
    """批量转换格式"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    convert_script = os.path.join(script_dir, 'convert_format.py')
    
    cmd = f'python "{convert_script}" "{input_file}" "{output_file}"'
    
    if 'bitrate' in kwargs:
        cmd += f' --bitrate {kwargs["bitrate"]}'
    if 'sample_rate' in kwargs:
        cmd += f' --sample-rate {kwargs["sample_rate"]}'
    if 'channels' in kwargs:
        cmd += f' --channels {kwargs["channels"]}'
    
    return run_script(cmd)


def batch_effects(input_file, output_file, kwargs):
    """批量应用效果"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    effects_script = os.path.join(script_dir, 'apply_effects.py')
    
    cmd = f'python "{effects_script}" "{input_file}" "{output_file}"'
    
    if kwargs.get('fade_in', 0) > 0:
        cmd += f' --fade-in {kwargs["fade_in"]}'
    if kwargs.get('fade_out', 0) > 0:
        cmd += f' --fade-out {kwargs["fade_out"]}'
    if 'volume' in kwargs:
        cmd += f' --volume {kwargs["volume"]}'
    if kwargs.get('normalize', False):
        cmd += ' --normalize'
    if kwargs.get('reverse', False):
        cmd += ' --reverse'
    if kwargs.get('mono', False):
        cmd += ' --mono'
    if kwargs.get('loop', 1) > 1:
        cmd += f' --loop {kwargs["loop"]}'
    
    return run_script(cmd)


def batch_normalize(input_file, output_file, kwargs):
    """批量标准化（使用 effects 脚本的 normalize 选项）"""
    kwargs['normalize'] = True
    return batch_effects(input_file, output_file, kwargs)


def run_script(cmd):
    """运行外部脚本"""
    import subprocess
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"      错误输出: {result.stderr}")
        return False
    return True


def main():
    if len(sys.argv) < 4:
        print("用法:")
        print("  python batch_process.py <输入目录> <输出目录> <操作> [选项]")
        print()
        print("操作类型:")
        print("  trim       裁剪音频")
        print("  convert    转换格式")
        print("  effects    应用效果")
        print("  normalize  标准化音量")
        print()
        print("通用选项:")
        print("  --format <fmt>     输出格式 (mp3, wav, flac, ogg 等)")
        print("  --bitrate <rate>   比特率 (如 192k, 320k)")
        print()
        print("trim 选项:")
        print("  --start <ms>       开始位置（毫秒或 MM:SS）")
        print("  --end <ms>         结束位置（毫秒或 MM:SS 或 'end'）")
        print("  --fade-in <ms>     淡入时长")
        print("  --fade-out <ms>    淡出时长")
        print()
        print("effects 选项:")
        print("  --volume <dB>      音量调整")
        print("  --normalize         标准化")
        print("  --reverse           反转")
        print("  --mono              转单声道")
        print("  --loop <count>     循环次数")
        print()
        print("示例:")
        print("  python batch_process.py ./input ./output trim --start 0 --end 30000")
        print("  python batch_process.py ./input ./output convert --format mp3 --bitrate 320k")
        print("  python batch_process.py ./input ./output effects --fade-in 1000 --normalize")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    operation = sys.argv[3]
    kwargs = {}
    
    i = 4
    while i < len(sys.argv):
        if sys.argv[i] == '--format' and i + 1 < len(sys.argv):
            kwargs['format'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--bitrate' and i + 1 < len(sys.argv):
            kwargs['bitrate'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--start' and i + 1 < len(sys.argv):
            kwargs['start'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--end' and i + 1 < len(sys.argv):
            kwargs['end'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--fade-in' and i + 1 < len(sys.argv):
            kwargs['fade_in'] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--fade-out' and i + 1 < len(sys.argv):
            kwargs['fade_out'] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--volume' and i + 1 < len(sys.argv):
            kwargs['volume'] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--sample-rate' and i + 1 < len(sys.argv):
            kwargs['sample_rate'] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--channels' and i + 1 < len(sys.argv):
            kwargs['channels'] = int(sys.argv[i + 1])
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
        elif sys.argv[i] == '--loop' and i + 1 < len(sys.argv):
            kwargs['loop'] = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1
    
    batch_process(input_dir, output_dir, operation, **kwargs)


if __name__ == "__main__":
    main()
