# Music Editor Skill

纯音乐编辑工具 Skill，为 WorkBuddy / Claude 提供完整的音频编辑能力。

## 📝 简介

这是一个用于编辑纯音乐的 WorkBuddy Skill，支持多种音频格式的剪辑、合并、格式转换、音调/速度调整、效果处理、批量处理和音频分析。

## ✨ 功能特性

### 1. 🎯 音频剪辑 (trim_audio.py)
- 裁剪指定时间段
- 支持淡入淡出效果
- 灵活的时间格式（毫秒、"MM:SS"、"HH:MM:SS"）

### 2. 🔗 音频合并 (merge_audio.py)
- 顺序合并多个音频文件
- 叠加合并（多轨同时播放）
- 支持交叉淡入淡出

### 3. 🔄 格式转换 (convert_format.py)
- 支持多种格式：MP3, WAV, FLAC, M4A, OGG, AAC, WMA, AIFF
- 可调整比特率、采样率、声道数

### 4. ⚡ 速度和音调调整 (adjust_tempo_pitch.py)
- 独立调整速度（不变调）
- 独立调整音调（不变速）
- 同时调整速度和音调

### 5. 🎨 效果处理 (apply_effects.py)
- 淡入淡出
- 音量调整
- 标准化
- 反转、声道转换、循环

### 6. 📦 批量处理 (batch_process.py)
- 对整个目录的音频文件应用相同操作
- 支持所有编辑功能

### 7. 📊 音频分析 (audio_analysis.py)
- 基本属性分析（时长、采样率、声道等）
- 详细分析（BPM、音高、频谱等）

## 🚀 安装

### 1. 安装依赖

```bash
pip install pydub librosa soundfile numpy
```

### 2. 安装 FFmpeg（可选，用于 MP3 导出）

**Windows:**
```bash
# 使用 chocolatey
choco install ffmpeg

# 或下载官网版本并添加到 PATH
# https://ffmpeg.org/download.html
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg  # Ubuntu/Debian
sudo yum install ffmpeg       # CentOS/RHEL
```

### 3. 安装 Skill

将 `music-editor` 目录复制到你的 WorkBuddy skills 目录：
```bash
cp -r music-editor ~/.workbuddy/skills/
```

## 📚 使用方法

### 自然语言使用（通过 WorkBuddy）

安装 skill 后，可以直接用自然语言描述需求：

```
"帮我把这首音乐剪成 30 秒的预览版"
"把这 3 段音乐合并成一首"
"分析一下这首音乐的 BPM 和调性"
"把这个目录下所有的 WAV 转换成 MP3"
```

### 命令行使用

#### 音频剪辑

```bash
python scripts/trim_audio.py input.mp3 output.mp3 30000 60000 1000 1000
# 裁剪 30-60 秒，加 1 秒淡入淡出

python scripts/trim_audio.py input.mp3 output.mp3 01:30 02:45
# 使用 MM:SS 格式
```

#### 音频合并

```bash
python scripts/merge_audio.py output.mp3 part1.mp3 part2.mp3 part3.mp3
# 顺序合并

python scripts/merge_audio.py output.mp3 part1.mp3 part2.mp3 --crossfade 1000
# 加 1 秒交叉淡入淡出

python scripts/merge_audio.py output.mp3 track1.mp3 track2.mp3 --method overlay
# 叠加合并
```

#### 格式转换

```bash
python scripts/convert_format.py input.wav output.mp3
# 基本转换

python scripts/convert_format.py input.flac output.mp3 --bitrate 320k
# 设置比特率

python scripts/convert_format.py input.mp3 output.wav --sample-rate 48000 --channels 1
# 转换采样率和声道
```

#### 速度和音调调整

```bash
python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --tempo 1.5
# 速度加快 50%

python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --tempo-change 50
# 同上，使用百分比

python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --pitch 0.5
# 降低八度

python scripts/adjust_tempo_pitch.py input.mp3 output.mp3 --pitch-change -5
# 降低 5 个半音
```

#### 效果处理

```bash
python scripts/apply_effects.py input.mp3 output.mp3 --fade-in 1000 --fade-out 1000
# 加淡入淡出

python scripts/apply_effects.py input.mp3 output.mp3 --volume +5
# 增大音量 5dB

python scripts/apply_effects.py input.mp3 output.mp3 --normalize
# 标准化音量

python scripts/apply_effects.py input.mp3 output.mp3 --reverse --mono
# 反转并转单声道

python scripts/apply_effects.py input.mp3 output.mp3 --loop 3
# 循环 3 次
```

#### 批量处理

```bash
python scripts/batch_process.py ./input ./output convert --format mp3 --bitrate 320k
# 批量转换格式

python scripts/batch_process.py ./input ./output trim --start 0 --end 30000
# 批量裁剪

python scripts/batch_process.py ./input ./output effects --fade-in 1000 --normalize
# 批量应用效果
```

#### 音频分析

```bash
python scripts/audio_analysis.py input.mp3
# 基本分析

python scripts/audio_analysis.py input.mp3 --detailed
# 详细分析

python scripts/audio_analysis.py input.mp3 --output report.txt --detailed
# 保存报告
```

## 📁 文件结构

```
music-editor/
├── SKILL.md                           # Skill 文档（WorkBuddy 使用）
├── .gitignore                         # Git 忽略文件
├── README.md                          # 本文件
└── scripts/                          # 音频处理脚本
    ├── trim_audio.py                  # 音频剪辑
    ├── merge_audio.py                 # 音频合并
    ├── convert_format.py              # 格式转换
    ├── adjust_tempo_pitch.py         # 速度/音调调整
    ├── apply_effects.py               # 效果处理
    ├── batch_process.py              # 批量处理
    └── audio_analysis.py             # 音频分析
```

## 🔧 技术栈

- **pydub** - 音频文件读取、编辑和导出
- **librosa** - 高级音频分析、速度/音调调整
- **soundfile** - 音频文件 I/O
- **numpy** - 数值计算

## ⚠️ 注意事项

1. **大文件处理** - 处理长音频文件时可能需要较多内存和时间
2. **格式支持** - 某些格式可能需要额外的编解码器
3. **MP3 导出** - 需要 ffmpeg 支持，否则会自动转为 WAV 格式
4. **批量处理** - 处理大量文件时，建议先小批量测试
5. **音质损失** - 有损格式（如 MP3）多次转换会有音质损失，建议保留原始文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👤 作者

- **linzengc-cell**
- GitHub: [@linzengc-cell](https://github.com/linzengc-cell)

## 🙏 致谢

- [pydub](https://github.com/jiaaro/pydub)
- [librosa](https://librosa.org/)
- [WorkBuddy](https://www.workbuddy.ai/)

---

**如果这个项目对你有帮助，请给它一个 ⭐️**
