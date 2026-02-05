# Video Notes Generator v2

视频笔记生成器 - 自动从视频网址生成详细的结构化笔记

## ✨ 新功能 (v2)

- ✅ **错误重试机制** - 网络不稳定时自动重试（最多3次）
- ✅ **批量处理** - 支持一次处理多个视频
- ✅ **进度显示** - 实时显示处理进度
- ✅ **完善错误处理** - 友好的错误提示和日志记录
- ✅ **配置文件优化** - 灵活的配置管理

## 安装

```bash
pip install yt-dlp anthropic tenacity tqdm
```

## 使用方法

### 1. 单个视频
```bash
python3 video_notes.py "https://www.bilibili.com/video/BV1xx411c7XD"
```

### 2. 批量处理（多个链接）
```bash
python3 video_notes.py url1 url2 url3
```

### 3. 批量处理（从文件）
```bash
# 创建 videos.txt，每行一个链接
python3 video_notes.py --batch videos.txt
```

### 4. 使用 Whisper（无字幕视频）
```bash
python3 video_notes.py "视频链接" --whisper
```

### 5. 指定输出文件名
```bash
python3 video_notes.py "视频链接" -o my_notes.md
```

## 配置文件

编辑 `config.json`:

```json
{
  "output_dir": "./notes",
  "use_whisper": false,
  "retry": {
    "max_attempts": 3,
    "download_timeout": 60,
    "api_timeout": 30
  }
}
```

## 功能特性

### 错误重试
- yt-dlp 下载失败自动重试
- Claude API 调用失败自动重试
- 指数退避策略，避免频繁重试

### 批量处理
- 支持命令行传入多个链接
- 支持从文件读取链接列表
- 每个视频独立处理，互不影响
- 显示总体进度和单个视频进度

### 进度显示
```
总进度: 2/5 videos
  视频 2: 67% |████████░░░░| 
```

### 错误处理
- 详细的错误日志（logs/video_notes.log）
- 友好的错误提示
- 解决建议

## 输出格式

生成的笔记包含：
- 📋 基本信息（标题、UP主、时长）
- 📝 视频简介
- 📊 详细内容分析
- 🔗 相关链接

## 日志

日志文件位置: `logs/video_notes.log`

## 版本历史

### v2.0 (2026-02-05)
- ✅ 添加错误重试机制
- ✅ 支持批量处理
- ✅ 添加进度显示
- ✅ 完善错误处理
- ✅ 优化配置文件

### v1.0
- 基础功能：单视频笔记生成
- 支持 yt-dlp 字幕提取
- 支持 Whisper 语音转文字
- Claude AI 内容分析

## 故障排除

### 问题：下载失败
- 检查网络连接
- 检查视频链接是否有效
- 查看日志文件获取详细错误

### 问题：API 调用失败
- 检查 ANTHROPIC_API_KEY 环境变量
- 检查 API 配额
- 查看日志文件

### 问题：Whisper 失败
- 确保安装了 openai-whisper
- 检查音频提取是否成功

## 许可证

MIT License
