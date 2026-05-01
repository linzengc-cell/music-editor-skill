---
name: music-editor
description: 纯音乐编辑工具，支持音频剪辑、合并、格式转换、音调/速度调整、效果处理、批量处理和音频分析。当用户需要编辑、处理或分析纯音乐/音频文件时使用此技能。触发关键词：编辑音乐、剪辑音频、合并音乐、转换格式、调整速度、调整音调、淡入淡出、批量处理、音频分析、music edit、audio edit、trim、merge、convert audio 等。
---

# 纯音乐编辑器 (Music Editor)

纯音乐编辑技能，提供完整的音频处理工作流程，支持多种音频格式和编辑操作。

## 概述

此技能使用 Python 的 pydub 和 librosa 库进行音频处理，支持以下格式：
- **输入格式**: MP3, WAV, FLAC, M4A, OGG, AAC, WMA, AIFF
- **输出格式**: MP3, WAV, FLAC, M4A, OGG

### 核心功能
1. **音频剪辑** - 裁剪指定时间段，支持淡入淡出
2. **音频合并** - 顺序合并或叠加合并多个音频
3. **格式转换** - 在不同音频格式间转换，可调整比特率、采样率、声道
4. **速度/音调调整** - 独立或同时调整速度和音调
5. **效果处理** - 淡入淡出、音量调整、标准化、反转、声道转换、循环
6. **批量处理** - 对整个目录的音频文件应用相同操作
7. **音频分析** - 分析音频属性（时长、采样率、BPM、音高等）

## 使用方式

分析用户的自然语言请求，确定需要的操作类型，然后调用相应的脚本。

### 1. 音频剪辑 (trim_audio.py)

从音频中裁剪指定时间段。

**使用场景**:
- "把这首音乐剪成 30 秒预览版"
- "提取这首歌的 1分30秒 到 2分45秒 部分"
- "裁剪音频的第 10 秒到第 60 秒，加淡入淡出"

**参数**:
- `input_file`: 输入音频文件
- `output_file`: 输出音频文件
- `start_time`: 开始时间（毫秒或 "MM:SS" 或 "HH:MM:SS"）
- `end_time`: 结束时间（同上，或 None 表示到结尾）
- `fade_in`: 淡入时长（毫秒），可选
- `fade_out`: 淡出时长（毫秒），可选

**示例命令**:
```bash
python scripts/trim_audio.py input.mp3 output.mp3 30000 60000 1000 1000
python scripts/trim_audio.py input.wav output.wav 01:30 02:45
```

### 2. 音频合并 (merge_audio.py)

将多个音频文件合并为一个。

**使用场景**:
- "把这 3 段音乐合并成一首"
- "合并这些音轨，加 1 秒交叉淡入淡出"
- "把这些音轨叠加在一起"

**参数**:
- `output_file`: 输出音频文件（第一个参数）
- `input_files`: 输入音频文件列表
- `--crossfade <ms>`: 交叉淡入淡出时长（毫秒）
- `--method <method>`: 合并方法，`sequential`(顺序) 或 `overlay`(叠加)

**示例命令**:
```bash
python scripts/merge_audio.py output.mp3 part1.mp3 part2.mp3 part3.mp3
python scripts/merge_audio.py output.mp3 part1.mp3 part2.mp3 --crossfade 1000
python scripts/merge_audio.py output.mp3 track1.mp3 track2.mp3 --method overlay
```

### 3. 格式转换 (convert_format.py)

在不同音频格式之间转换，可调整音频参数。

**使用场景**:
- "把这个 WAV 转换成 MP3"
- "转换格式，比特率设为 320k"
- "转换成单声道 WAV，采样率 48000"

**参数**:
- `input_file`: 输入音频文件
- `output_file`: 输出音频文件
- `--bitrate <rate>`: 比特率（如 128k, 192k, 320k）
- `--sample-rate <rate>`: 采样率（如 44100, 48000）
- `--channels <num>`: 声道数（1=单声道, 2=立体声）

**示例命令**:
```bash
python scripts/convert_format.py input.wav output.mp3
python scripts/convert_format.py input.flac output.mp3 --bitrate 320k
python scripts/convert_format.py input.mp3 output.wav --sample-rate 48000 --channels 1
```

### 4. 速度和音调调整 (adjust_tempo_pitch.py)

调整音频的播放速度和/或音调。

**使用场景**:
- "把这首音乐加快 50%"
- "降低八度演奏"
- "调整速度为 1.5 倍，保持原调"

**参数**:
- `input_file`: 输入音频文件
- `output_file`: 输出音频文件
- `--tempo <factor>`: 速度因子（0.5=一半速度, 1.0=原速, 2.0=两倍速度）
- `--tempo-change <pct>`: 速度变化百分比（+20=加快20%, -30=减慢30%）
- `--pitch <factor>`: 音调因子（0.5=低八度, 1.0=原调, 2.0=高八度）
- `--pitch-change <st>`: 音调变化（半音数, +12=升高八度, -12=降低八度）

**注意**: `--tempo` 和 `--tempo-change` 互斥；`--pitch` 和 `--pitch-change` 互斥。

**示例命令**:
```bash
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --tempo 1.5
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --tempo-change 50
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --pitch 0.5
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --pitch-change -5
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --tempo 1.2 --pitch 1.0
```

### 5. 效果处理 (apply_effects.py)

应用各种音频效果。

**使用场景**:
- "给这段音频加淡入淡出"
- "增大音量 5 分贝"
- "标准化这段音频的音量"
- "把音频反转"
- "转换成单声道"
- "循环播放 3 次"

**参数**:
- `input_file`: 输入音频文件
- `output_file`: 输出音频文件
- `--fade-in <ms>`: 淡入时长（毫秒）
- `--fade-out <ms>`: 淡出时长（毫秒）
- `--volume <dB>`: 音量调整（dB，如 +5 或 -5）
- `--normalize`: 标准化音量
- `--reverse`: 反转音频
- `--mono`: 转换为单声道
- `--stereo`: 转换为立体声
- `--loop <count>`: 循环次数

**示例命令**:
```bash
python scripts/apply_effects.py input.mp3 output.mp3 --fade-in 1000 --fade-out 1000
python scripts/apply_effects.py input.mp3 output.mp3 --volume +5
python scripts/apply_effects.py input.mp3 output.mp3 --normalize
python scripts/apply_effects.py input.mp3 output.mp3 --reverse --mono
python scripts/apply_effects.py input.mp3 output.mp3 --loop 3
```

### 6. 批量处理 (batch_process.py)

对指定目录下的所有音频文件应用相同的处理操作。

**使用场景**:
- "把这个目录下所有的音乐都转换成 MP3"
- "批量裁剪这些音频"
- "给这个文件夹里所有的音乐加淡入效果"

**参数**:
- `input_dir`: 输入目录（第一个参数）
- `output_dir`: 输出目录（第二个参数）
- `operation`: 操作类型（第三个参数）
  - `trim` - 裁剪
  - `convert` - 转换格式
  - `effects` - 应用效果
  - `normalize` - 标准化
- 各种操作特定的选项

**示例命令**:
```bash
python scripts/batch_process.py ./input ./output convert --format mp3 --bitrate 320k
python scripts/batch_process.py ./input ./output trim --start 0 --end 30000
python scripts/batch_process.py ./input ./output effects --fade-in 1000 --normalize
```

### 7. 音频分析 (audio_analysis.py)

分析音频文件的属性和特征。

**使用场景**:
- "分析这首音乐的属性"
- "这首歌的速度（BPM）是多少"
- "生成详细的音频分析报告"

**参数**:
- `input_file`: 输入音频文件
- `--output <file>`: 保存分析报告到文件
- `--detailed`: 生成详细分析（包括节拍、音高等）

**示例命令**:
```bash
python scripts/audio_analysis.py input.mp3
python scripts/audio_analysis.py input.mp3 --detailed
python scripts/audio_analysis.py input.mp3 --output report.txt --detailed
```

## 工作流程指南

### 理解用户请求

当用户提出音频编辑需求时，按以下步骤处理：

1. **识别操作类型** - 确定用户需要哪种操作（剪辑、合并、转换等）
2. **提取参数** - 从用户描述中提取文件路径、时间、数值等参数
3. **确认参数** - 如果关键参数缺失，询问用户
4. **执行脚本** - 使用 Bash 工具运行相应的 Python 脚本
5. **验证结果** - 检查输出文件是否成功生成

### 时间格式处理

用户可能用多种方式表达时间，需要统一转换为毫秒：
- **秒数**: "30秒" → 30000ms
- **MM:SS**: "1:30" → 90000ms
- **HH:MM:SS**: "0:01:30" → 90000ms
- **毫秒**: "30000" → 30000ms

脚本支持直接传递 "MM:SS" 格式，会自动解析。

### 文件路径处理

- 使用绝对路径避免路径问题
- 确保输出目录存在（脚本会自动创建）
- 检查输入文件是否存在

### 输出文件命名

建议根据用户请求自动生成输出文件名：
- 剪辑: `original_trimmed.mp3`
- 转换格式: 改变扩展名即可
- 应用效果: `original_effected.mp3`
- 询问用户偏好，或提供默认命名

## 依赖安装

此技能需要以下 Python 库：
```bash
pip install pydub librosa soundfile numpy
```

对于 MP3 格式的支持，建议安装 ffmpeg：
- Windows: 从官网下载并添加到 PATH
- 如果没有 ffmpeg，脚本会将 MP3 输出转为 WAV 格式

## 脚本位置

所有脚本位于技能的 `scripts/` 目录下：
- `trim_audio.py` - 音频剪辑
- `merge_audio.py` - 音频合并
- `convert_format.py` - 格式转换
- `adjust_tempo_pitch.py` - 速度/音调调整
- `apply_effects.py` - 效果处理
- `batch_process.py` - 批量处理
- `audio_analysis.py` - 音频分析

使用 `python scripts/<script_name>.py` 运行脚本。

## 注意事项

1. **大文件处理** - 处理长音频文件时可能需要较多内存和时间
2. **格式支持** - 某些格式可能需要额外的编解码器
3. **MP3 导出** - 需要 ffmpeg 支持，否则会自动转为 WAV 格式
4. **批量处理** - 处理大量文件时，建议先小批量测试
5. **音质损失** - 有损格式（如 MP3）多次转换会有音质损失，建议保留原始文件

## 示例对话流程

**用户**: "帮我把这个音乐剪成 30 秒的预览版"
**分析**: 需要剪辑音频，提取前 30 秒
**操作**: 运行 `trim_audio.py`，设置 start=0, end=30000
**输出**: `original_preview.mp3`

**用户**: "把这 3 首歌合并成一首串烧"
**分析**: 需要合并音频，顺序拼接
**操作**: 运行 `merge_audio.py`，传入 3 个输入文件
**输出**: `medley.mp3`

**用户**: "分析一下这首音乐的 BPM 和调性"
**分析**: 需要详细音频分析
**操作**: 运行 `audio_analysis.py`，使用 `--detailed` 选项
**输出**: 在控制台打印详细分析报告
